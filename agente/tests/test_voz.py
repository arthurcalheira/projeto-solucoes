import asyncio
import sqlite3
import tempfile
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from app.agente import AgenteTriagem
from app.atendimento import Atendimento
from app.config import Horario
from app.documentos import Arquivo
from app.memoria import Memoria
from app.voz import extrair_evento_voz, registrar_ligacao
from app.whatsapp import MensagemRecebida
from tests.falsos import AvisosFalsos, CanalFalso, ClienteFalso, resposta_api, turno


def test_extrai_evento_voz_retell_vapi_elevenlabs_e_padrao():
    # Retell: ignora call_started e extrai call_analyzed
    assert extrair_evento_voz({"event": "call_started", "call": {"from_number": "+5571999990001"}}) is None
    retell = extrair_evento_voz({
        "event": "call_analyzed",
        "call": {
            "call_id": "ret-1",
            "direction": "inbound",
            "from_number": "+55 (71) 99999-0001",
            "duration_ms": 95000,
            "transcript": "Cliente: Quero agendar implante na Pituba.",
            "call_analysis": {
                "call_summary": "Paciente pediu avaliação de implante na Pituba.",
                "custom_analysis_data": {"nome": "Roberto", "assunto": "implante", "prioridade": "quente", "turno": "Manhã"},
            },
        },
    })
    assert retell and retell.telefone == "5571999990001" and retell.prioridade == "alta" and retell.duracao_segundos == 95
    assert ("turno", "Manhã") in retell.respostas

    # Vapi
    vapi = extrair_evento_voz({
        "message": {
            "type": "end-of-call-report",
            "call": {"id": "vap-1", "type": "outboundPhoneCall"},
            "customer": {"number": "+5571988880002", "name": "Marcelo"},
            "durationSeconds": 64.2,
            "summary": "Lead interessado em solar residencial em Lauro de Freitas.",
            "transcript": "Agente: Olá Marcelo...",
            "analysis": {"structuredData": {"assunto": "solar_residencial", "prioridade": "alta"}},
        }
    })
    assert vapi and vapi.provedor == "vapi" and vapi.direcao == "ativa" and vapi.nome == "Marcelo"

    # ElevenLabs
    eleven = extrair_evento_voz({
        "type": "post_call_transcription",
        "data": {
            "conversation_id": "el-1",
            "metadata": {"call_duration_secs": 42, "phone_call": {"external_number": "+5571977770003", "direction": "inbound"}},
            "transcript": [{"role": "agent", "message": "Olá!"}, {"role": "user", "message": "Preciso falar com alguém"}],
            "analysis": {
                "transcript_summary": "Cliente pediu retorno humano.",
                "data_collection_results": {"motivo_humano": {"value": "Pediu atendente"}, "nome": {"value": "Ana"}},
            },
        },
    })
    assert eleven and eleven.provedor == "elevenlabs" and eleven.acao == "humano" and eleven.nome == "Ana"


@pytest.fixture
def app_voz(tmp_path, monkeypatch):
    monkeypatch.setenv("ANTHROPIC_API_KEY", "teste")
    monkeypatch.setenv("WHATSAPP_VERIFY_TOKEN", "verifica")
    monkeypatch.setenv("WHATSAPP_APP_SECRET", "segredo")
    monkeypatch.setenv("PAINEL_TOKEN", "painel")
    monkeypatch.setenv("VOZ_WEBHOOK_TOKEN", "segredo-voz")
    monkeypatch.setenv("EMPRESA_CONFIG", "perfis/odontologia-estetica.example.json")
    monkeypatch.setenv("BANCO", str(tmp_path / "voz.db"))
    monkeypatch.setenv("PASTA_DOCUMENTOS", str(tmp_path / "docs"))
    from app.main import app

    with TestClient(app) as c:
        yield c


def test_webhook_voz_autentica_deduplica_e_aparece_no_painel(app_voz):
    payload = {
        "id_ligacao": "call-001",
        "telefone": "+55 (71) 99222-3344",
        "nome": "Roberto Almeida",
        "assunto": "implante",
        "prioridade": "alta",
        "duracao_segundos": 110,
        "resumo": "Pediu avaliação de protocolo dentário na Pituba.",
        "transcricao": "Cliente: Quero fazer implante.",
        "respostas": [{"pergunta": "Unidade", "resposta": "Pituba"}],
    }
    assert app_voz.post("/webhook/voz", json=payload).status_code == 401
    assert app_voz.post("/webhook/voz", json=payload, headers={"X-Voz-Token": "errado"}).status_code == 401

    r1 = app_voz.post("/webhook/voz", json=payload, headers={"X-Voz-Token": "segredo-voz"})
    assert r1.status_code == 200 and r1.json() == {"ok": True, "registrada": True}

    # Reenvio com mesmo id_ligacao é ignorado
    r2 = app_voz.post("/webhook/voz", json=payload, headers={"X-Voz-Token": "segredo-voz"})
    assert r2.status_code == 200 and r2.json() == {"ok": True, "registrada": False}

    # Aparece no painel com selo Voz IA e rótulos da clínica
    app_voz.post("/painel/entrar", content="senha=painel", headers={"Content-Type": "application/x-www-form-urlencoded"})
    lista = app_voz.get("/painel")
    assert "Roberto Almeida" in lista.text and "Voz IA" in lista.text and "Implante / Protocolo" in lista.text
    detalhe = app_voz.get("/painel/caso/5571992223344")
    assert "Pediu avaliação de protocolo dentário na Pituba." in detalhe.text
    assert "Ligação (Voz IA)" in detalhe.text


def test_omnichannel_voz_e_whatsapp_compartilham_contexto():
    tel = "5571981112233"
    memoria = Memoria(":memory:")
    avisos = AvisosFalsos()
    ligacao = extrair_evento_voz({
        "id_ligacao": "c-omni",
        "telefone": tel,
        "nome": "Marcelo",
        "assunto": "solar_residencial",
        "resumo": "Ligou pedindo orçamento solar em Vilas do Atlântico; vai mandar conta Coelba no WhatsApp.",
        "acao": "continuar",
    })
    assert ligacao is not None
    assert asyncio.run(registrar_ligacao(memoria, avisos, ligacao)) is True
    assert memoria.caso(tel)["canal"] == "voz"

    # Agora o cliente chama no WhatsApp: o canal vira whatsapp+voz e o Claude recebe o resumo da ligação
    cliente = ClienteFalso([resposta_api(turno(mensagens=["Oi Marcelo! Pode mandar a foto da conta da Coelba."]))])
    canal = CanalFalso()
    agente = AgenteTriagem(cliente, "claude-haiku-5-5", "high", "PROMPT")
    arquivo = Arquivo(Path(tempfile.mkdtemp()), memoria)
    horario = Horario((0, 1, 2, 3, 4), "08:00", "18:00", "America/Sao_Paulo")
    atendimento = Atendimento(agente, memoria, canal, avisos, horario, arquivo, agrupar_segundos=0.02)

    async def fluxo():
        await atendimento.receber(MensagemRecebida(id="wa-1", telefone=tel, tipo="text", texto="Oi, acabei de ligar aí"))
        await atendimento.aguardar()

    asyncio.run(fluxo())
    assert memoria.caso(tel)["canal"] == "whatsapp+voz"
    contexto = cliente.chamadas[0]["messages"][-1]["content"]
    assert "Vilas do Atlântico" in contexto


def test_migracao_sqlite_antigo_e_wal(tmp_path):
    banco = tmp_path / "antigo.db"
    conn = sqlite3.connect(str(banco))
    conn.execute(
        "CREATE TABLE conversas (telefone TEXT PRIMARY KEY, nome_perfil TEXT NOT NULL DEFAULT '', "
        "status TEXT NOT NULL DEFAULT 'bot', motivo_humano TEXT NOT NULL DEFAULT '', ficha TEXT, "
        "notas_para_agente TEXT NOT NULL DEFAULT '', ultima_do_cliente TEXT, criado_em TEXT NOT NULL, atualizado_em TEXT NOT NULL)"
    )
    conn.execute("INSERT INTO conversas (telefone, criado_em, atualizado_em) VALUES ('55710000', '2026-01-01', '2026-01-01')")
    conn.commit()
    conn.close()

    mem = Memoria(banco)
    assert mem.caso("55710000")["canal"] == "whatsapp"
    modo = mem._db.execute("PRAGMA journal_mode").fetchone()[0]
    assert modo.lower() == "wal"
