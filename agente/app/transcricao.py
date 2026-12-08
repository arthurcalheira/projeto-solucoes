"""Transcrição de áudios do WhatsApp via API compatível com OpenAI Whisper / Groq.

Se TRANSCRICAO_API_KEY não estiver configurada, devolve None e o agente pede
com gentileza para o cliente escrever — mantendo degradação segura.
"""

from __future__ import annotations

import logging

import httpx

log = logging.getLogger(__name__)

_EXTENSOES_AUDIO = {
    "audio/ogg": ".ogg",
    "audio/opus": ".ogg",
    "audio/mpeg": ".mp3",
    "audio/mp3": ".mp3",
    "audio/mp4": ".m4a",
    "audio/m4a": ".m4a",
    "audio/x-m4a": ".m4a",
    "audio/wav": ".wav",
    "audio/x-wav": ".wav",
    "audio/webm": ".webm",
    "audio/amr": ".amr",
}


def limpar_mime(mime: str) -> str:
    """Remove parâmetros extras como '; codecs=opus' enviados pela Meta."""
    return (mime or "audio/ogg").split(";", 1)[0].strip().lower()


class TranscritorAudio:
    def __init__(
        self,
        api_key: str,
        url: str = "https://api.groq.com/openai/v1/audio/transcriptions",
        modelo: str = "whisper-large-v3-turbo",
        http: httpx.AsyncClient | None = None,
    ) -> None:
        self._api_key = api_key
        self._url = url
        self._modelo = modelo
        self._http = http
        self._http_proprio = http is None

    @property
    def ativo(self) -> bool:
        return bool(self._api_key and self._url)

    async def transcrever(self, conteudo: bytes, mime: str) -> str | None:
        if not self.ativo or not conteudo:
            return None
        mime_base = limpar_mime(mime)
        ext = _EXTENSOES_AUDIO.get(mime_base, ".ogg")
        cliente = self._http or httpx.AsyncClient(timeout=30.0)
        try:
            resposta = await cliente.post(
                self._url,
                headers={"Authorization": f"Bearer {self._api_key}"},
                data={"model": self._modelo, "language": "pt", "response_format": "json"},
                files={"file": (f"audio{ext}", conteudo, mime_base)},
            )
            resposta.raise_for_status()
            texto = (resposta.json().get("text") or "").strip()
            return texto or None
        except (httpx.HTTPError, ValueError):
            log.warning("Falha ao transcrever áudio (%s); seguindo sem transcrição", mime_base)
            return None
        finally:
            if self._http is None:
                await cliente.aclose()

    async def fechar(self) -> None:
        if self._http is not None and not self._http_proprio:
            return
        if self._http is not None:
            await self._http.aclose()
