import asyncio
import tempfile
from pathlib import Path

import httpx

from app.agente import AgenteTriagem
from app.atendimento import Atendimento
from app.config import Horario
from app.documentos import Arquivo
from app.memoria import Memoria
from app.transcricao import TranscritorAudio, limpar_mime
from app.whatsapp import MensagemRecebida
from tests.falsos import AvisosFalsos, CanalFalso, ClienteFalso, resposta_api, turno

HORARIO = Horario((0, 1, 2, 3, 4), "08:00", "18:00", "America/Sao_Paulo")
TEL = "5571988887777"


def test_limpar_mime_remove_codecs():
    assert limpar_mime("audio/ogg; codecs=opus") == "audio/ogg"
    assert limpar_mime("AUDIO/MPEG") == "audio/mpeg"


def test_transcritor_desligado_sem_chave():
    t = TranscritorAudio(api_key="")
    assert not t.ativo
    assert asyncio.run(t.transcrever(b"bytes-audio", "audio/ogg")) is None


def test_transcritor_envia_multipart_e_trata_erro():
    capturado = {}

    def responder_ok(request: httpx.Request) -> httpx.Response:
        capturado["auth"] = request.headers.get("authorization")
        capturado["url"] = str(request.url)
        return httpx.Response(200, json={"text": "Quero instalar energia solar em Lauro de Freitas"})

    async def rodar_ok():
        async with httpx.AsyncClient(transport=httpx.MockTransport(responder_ok)) as http:
            t = TranscritorAudio("chave-teste", "https://api.exemplo/transcriptions", "whisper-turbo", http=http)
            return await t.transcrever(b"OggS-audio", "audio/ogg; codecs=opus")

    texto = asyncio.run(rodar_ok())
    assert texto == "Quero instalar energia solar em Lauro de Freitas"
    assert capturado["auth"] == "Bearer chave-teste"
    assert capturado["url"] == "https://api.exemplo/transcriptions"

    async def rodar_erro():
        transport = httpx.MockTransport(lambda _: httpx.Response(503, text="indisponível"))
        async with httpx.AsyncClient(transport=transport) as http:
            t = TranscritorAudio("chave-teste", "https://api.exemplo/transcriptions", "whisper-turbo", http=http)
            return await t.transcrever(b"OggS-audio", "audio/ogg")

    assert asyncio.run(rodar_erro()) is None


def test_atendimento_transcreve_audio_com_codecs_e_envia_ao_claude():
    cliente = ClienteFalso([resposta_api(turno(mensagens=["Entendi, vou te ajudar!"]))])
    memoria = Memoria(":memory:")
    canal = CanalFalso({"aud1": (b"OggS-dados", "audio/ogg; codecs=opus")})
    avisos = AvisosFalsos()
    agente = AgenteTriagem(cliente, "claude-haiku-5-5", "high", "PROMPT")
    arquivo = Arquivo(Path(tempfile.mkdtemp()), memoria)

    async def transcritor_falso(conteudo: bytes, mime: str) -> str:
        assert conteudo == b"OggS-dados" and mime == "audio/ogg"
        return "Boa noite, quero orçamento de implante"

    atendimento = Atendimento(
        agente, memoria, canal, avisos, HORARIO, arquivo, agrupar_segundos=0.02, transcritor=transcritor_falso
    )

    async def fluxo():
        await atendimento.receber(MensagemRecebida(id="a1", telefone=TEL, tipo="audio", midia_id="aud1"))
        await atendimento.aguardar()

    asyncio.run(fluxo())
    entrada = cliente.chamadas[0]["messages"][0]["content"]
    assert entrada == [{"type": "text", "text": "[Áudio transcrito] Boa noite, quero orçamento de implante"}]
    assert canal.enviadas == [(TEL, "Entendi, vou te ajudar!")]
