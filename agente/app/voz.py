"""Integração de Atendimento por Voz / Ligação com IA (Retell, Vapi, ElevenLabs ou padrão).

Recebe o resumo e a transcrição ao fim de cada ligação telefônica no endpoint
POST /webhook/voz, registra no mesmo banco SQLite do WhatsApp, atualiza a ficha
do painel e anota o resumo para que o agente de WhatsApp já conheça a ligação
caso o cliente chame por mensagem em seguida.
"""

from __future__ import annotations

import hashlib
import hmac
import logging
import re
from dataclasses import dataclass, field
from typing import Any, Literal

from .avisos import Avisos
from .ficha import Ficha, Resposta, Sinal
from .memoria import Memoria
from .whatsapp import mascarar

log = logging.getLogger(__name__)

AcaoVoz = Literal["continuar", "humano", "concluido"]
_PRIORIDADES = {"alta", "media", "baixa"}


@dataclass(frozen=True)
class LigacaoRecebida:
    id: str
    telefone: str
    provedor: str = "padrao"
    direcao: str = "receptiva"
    nome: str = ""
    assunto: str = ""
    prioridade: str = ""
    resumo: str = ""
    transcricao: str = ""
    duracao_segundos: int = 0
    acao: AcaoVoz = "concluido"
    motivo_humano: str = ""
    gravacao_url: str = ""
    respostas: tuple[tuple[str, str], ...] = field(default_factory=tuple)


def normalizar_telefone(valor: str | None) -> str:
    return re.sub(r"\D", "", valor or "")


def token_voz_valido(cabecalho: str | None, esperado: str) -> bool:
    return bool(esperado and cabecalho and hmac.compare_digest(cabecalho, esperado))


def _prioridade_valida(valor: Any) -> str:
    texto = str(valor or "").strip().lower()
    if texto in ("quente", "urgente", "high"):
        return "alta"
    if texto in ("média", "medium"):
        return "media"
    if texto in ("low",):
        return "baixa"
    return texto if texto in _PRIORIDADES else ""


def _acao_valida(valor: Any, motivo_humano: str) -> AcaoVoz:
    texto = str(valor or "").strip().lower()
    if texto in ("continuar", "humano", "concluido"):
        return texto  # type: ignore[return-value]
    return "humano" if motivo_humano else "concluido"


def _id_estavel(telefone: str, resumo: str, transcricao: str) -> str:
    bruto = f"{telefone}|{resumo[:120]}|{transcricao[:120]}".encode("utf-8")
    return hashlib.sha256(bruto).hexdigest()[:16]


def _extrair_retell(payload: dict[str, Any]) -> LigacaoRecebida | None:
    evento = payload.get("event")
    if evento not in ("call_analyzed", "call_ended"):
        return None
    call = payload.get("call") or {}
    direcao = "ativa" if call.get("direction") == "outbound" else "receptiva"
    tel = normalizar_telefone(call.get("to_number") if direcao == "ativa" else call.get("from_number"))
    analise = call.get("call_analysis") or {}
    custom = analise.get("custom_analysis_data") or {}
    resumo = str(analise.get("call_summary") or "").strip()
    transcricao = str(call.get("transcript") or "").strip()
    motivo = str(custom.get("motivo_humano") or "").strip()
    duracao = int(call.get("duration_ms", 0) or 0) // 1000
    call_id = str(call.get("call_id") or _id_estavel(tel, resumo, transcricao))
    extras = tuple(
        (str(k), str(v))
        for k, v in custom.items()
        if k not in ("nome", "assunto", "prioridade", "acao", "motivo_humano") and v not in (None, "")
    )
    return LigacaoRecebida(
        id=call_id,
        telefone=tel,
        provedor="retell",
        direcao=direcao,
        nome=str(custom.get("nome") or "").strip(),
        assunto=str(custom.get("assunto") or "").strip(),
        prioridade=_prioridade_valida(custom.get("prioridade")),
        resumo=resumo,
        transcricao=transcricao,
        duracao_segundos=duracao,
        acao=_acao_valida(custom.get("acao"), motivo),
        motivo_humano=motivo,
        gravacao_url=str(call.get("recording_url") or ""),
        respostas=extras,
    )


def _extrair_vapi(payload: dict[str, Any]) -> LigacaoRecebida | None:
    msg = payload.get("message") or {}
    if msg.get("type") != "end-of-call-report":
        return None
    call = msg.get("call") or {}
    customer = msg.get("customer") or call.get("customer") or {}
    tel = normalizar_telefone(customer.get("number"))
    analise = msg.get("analysis") or {}
    dados = analise.get("structuredData") or {}
    resumo = str(analise.get("summary") or msg.get("summary") or "").strip()
    transcricao = str(msg.get("transcript") or "").strip()
    motivo = str(dados.get("motivo_humano") or "").strip()
    duracao = int(float(msg.get("durationSeconds") or 0))
    call_id = str(call.get("id") or _id_estavel(tel, resumo, transcricao))
    extras = tuple(
        (str(k), str(v))
        for k, v in dados.items()
        if k not in ("nome", "assunto", "prioridade", "acao", "motivo_humano") and v not in (None, "")
    )
    return LigacaoRecebida(
        id=call_id,
        telefone=tel,
        provedor="vapi",
        direcao="ativa" if call.get("type") == "outboundPhoneCall" else "receptiva",
        nome=str(dados.get("nome") or customer.get("name") or "").strip(),
        assunto=str(dados.get("assunto") or "").strip(),
        prioridade=_prioridade_valida(dados.get("prioridade")),
        resumo=resumo,
        transcricao=transcricao,
        duracao_segundos=duracao,
        acao=_acao_valida(dados.get("acao"), motivo),
        motivo_humano=motivo,
        gravacao_url=str(msg.get("recordingUrl") or ""),
        respostas=extras,
    )


def _extrair_elevenlabs(payload: dict[str, Any]) -> LigacaoRecebida | None:
    if payload.get("type") != "post_call_transcription":
        return None
    data = payload.get("data") or {}
    meta = data.get("metadata") or {}
    phone = meta.get("phone_call") or {}
    tel = normalizar_telefone(phone.get("external_number") or data.get("user_id"))
    analise = data.get("analysis") or {}
    resumo = str(analise.get("transcript_summary") or "").strip()
    turnos = data.get("transcript") or []
    linhas = []
    for t in turnos:
        papel = "Agente" if t.get("role") == "agent" else "Cliente"
        fala = str(t.get("message") or "").strip()
        if fala:
            linhas.append(f"{papel}: {fala}")
    transcricao = "\n".join(linhas)
    coleta = analise.get("data_collection_results") or {}

    def _valor(chave: str) -> str:
        item = coleta.get(chave)
        if isinstance(item, dict):
            return str(item.get("value") or "").strip()
        return str(item or "").strip()

    motivo = _valor("motivo_humano")
    call_id = str(data.get("conversation_id") or _id_estavel(tel, resumo, transcricao))
    extras = tuple(
        (str(k), _valor(k))
        for k in coleta
        if k not in ("nome", "assunto", "prioridade", "acao", "motivo_humano") and _valor(k)
    )
    return LigacaoRecebida(
        id=call_id,
        telefone=tel,
        provedor="elevenlabs",
        direcao="ativa" if phone.get("direction") == "outbound" else "receptiva",
        nome=_valor("nome"),
        assunto=_valor("assunto"),
        prioridade=_prioridade_valida(_valor("prioridade")),
        resumo=resumo,
        transcricao=transcricao,
        duracao_segundos=int(meta.get("call_duration_secs") or 0),
        acao=_acao_valida(_valor("acao"), motivo),
        motivo_humano=motivo,
        respostas=extras,
    )


def extrair_evento_voz(payload: dict[str, Any]) -> LigacaoRecebida | None:
    """Normaliza webhooks de Retell AI, Vapi, ElevenLabs Agents ou formato padrão."""
    if not isinstance(payload, dict):
        return None
    if "event" in payload and "call" in payload:
        return _extrair_retell(payload)
    if isinstance(payload.get("message"), dict) and "type" in payload["message"]:
        return _extrair_vapi(payload)
    if payload.get("type") == "post_call_transcription" and isinstance(payload.get("data"), dict):
        return _extrair_elevenlabs(payload)

    tel = normalizar_telefone(payload.get("telefone"))
    if not tel:
        return None
    resumo = str(payload.get("resumo") or "").strip()
    transcricao = str(payload.get("transcricao") or "").strip()
    motivo = str(payload.get("motivo_humano") or "").strip()
    respostas_brutas = payload.get("respostas") or []
    extras: list[tuple[str, str]] = []
    if isinstance(respostas_brutas, dict):
        extras = [(str(k), str(v)) for k, v in respostas_brutas.items() if v not in (None, "")]
    elif isinstance(respostas_brutas, list):
        for item in respostas_brutas:
            if isinstance(item, dict) and item.get("pergunta") and item.get("resposta"):
                extras.append((str(item["pergunta"]), str(item["resposta"])))
    return LigacaoRecebida(
        id=str(payload.get("id_ligacao") or _id_estavel(tel, resumo, transcricao)),
        telefone=tel,
        provedor=str(payload.get("provedor") or "padrao"),
        direcao=str(payload.get("direcao") or "receptiva"),
        nome=str(payload.get("nome") or "").strip(),
        assunto=str(payload.get("assunto") or "").strip(),
        prioridade=_prioridade_valida(payload.get("prioridade")),
        resumo=resumo,
        transcricao=transcricao,
        duracao_segundos=int(payload.get("duracao_segundos") or 0),
        acao=_acao_valida(payload.get("acao"), motivo),
        motivo_humano=motivo,
        gravacao_url=str(payload.get("gravacao_url") or ""),
        respostas=tuple(extras),
    )


def _formatar_duracao(segundos: int) -> str:
    if segundos <= 0:
        return ""
    m, s = divmod(segundos, 60)
    return f"{m}m{s:02d}s" if m else f"{s}s"


async def registrar_ligacao(memoria: Memoria, avisos: Avisos, ligacao: LigacaoRecebida) -> bool:
    """Persiste a ligação no banco unificado, atualiza a ficha e notifica a equipe."""
    if not ligacao.telefone:
        return False
    if not memoria.marcar_processada(f"voz:{ligacao.id}"):
        return False

    tel = ligacao.telefone
    memoria.marcar_canal(tel, "voz", nome_perfil=ligacao.nome)

    dur = _formatar_duracao(ligacao.duracao_segundos)
    cabecalho = f"Ligação telefônica ({ligacao.direcao}" + (f", {dur}" if dur else "") + f" · {ligacao.provedor})"
    partes = [cabecalho]
    if ligacao.resumo:
        partes.append(f"Resumo: {ligacao.resumo}")
    if ligacao.transcricao:
        partes.append(f"Transcrição:\n{ligacao.transcricao}")
    memoria.registrar(tel, "voz", "\n".join(partes), nome_perfil=ligacao.nome)

    # Atualiza a ficha preservando o que já existir (ex.: conversa anterior no WhatsApp).
    atual = memoria.ficha(tel) or Ficha.vazia()
    respostas = list(atual.respostas)
    existentes = {(r.pergunta, r.resposta) for r in respostas}
    for p, r in ligacao.respostas:
        if (p, r) not in existentes:
            respostas.append(Resposta(pergunta=p, resposta=r))
            existentes.add((p, r))

    sinais = list(atual.sinais)
    if ligacao.motivo_humano:
        sinais.append(Sinal(texto=f"[Voz] {ligacao.motivo_humano}", nivel=ligacao.prioridade or "media"))  # type: ignore[arg-type]
    elif ligacao.prioridade == "alta":
        sinais.append(Sinal(texto=f"[Voz] Ligação qualificada com prioridade alta ({dur or 'voz IA'}).", nivel="alta"))

    resumo_final = ligacao.resumo or atual.resumo_para_advogado
    if ligacao.resumo and atual.resumo_para_advogado and ligacao.resumo not in atual.resumo_para_advogado:
        resumo_final = f"{atual.resumo_para_advogado} | [Ligação]: {ligacao.resumo}"

    nova_ficha = atual.model_copy(update={
        "nome": ligacao.nome or atual.nome,
        "assunto": ligacao.assunto or atual.assunto or "ligacao_voz",
        "prioridade": ligacao.prioridade or atual.prioridade,
        "respostas": respostas,
        "sinais": sinais,
        "resumo_para_advogado": resumo_final,
    })
    memoria.salvar_ficha(tel, nova_ficha)

    # Se o cliente depois chamar no WhatsApp, o agente já conhece o que foi falado por telefone.
    nota = f"Ligação por voz ({ligacao.direcao}): {ligacao.resumo or ligacao.transcricao[:300]}"
    memoria.anotar_para_agente(tel, nota)

    log.info("Ligação registrada de %s: provedor=%s acao=%s", mascarar(tel), ligacao.provedor, ligacao.acao)

    if ligacao.acao == "humano":
        memoria.definir_status(tel, "humano", ligacao.motivo_humano or "Atendimento telefônico solicitou equipe")
        await avisos.notificar(tel, "humano", nova_ficha, ligacao.motivo_humano or "Ligação por voz")
    elif ligacao.acao == "concluido":
        if memoria.status(tel) != "humano":
            memoria.definir_status(tel, "concluido")
        await avisos.notificar(tel, "concluido", nova_ficha)
    return True
