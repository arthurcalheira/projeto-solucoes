"""Configuração lida do ambiente (.env) e do arquivo do escritório."""

from __future__ import annotations

import json
import os
from dataclasses import dataclass
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent


@dataclass(frozen=True)
class Horario:
    dias: tuple[int, ...]  # 0 = segunda-feira
    inicio: str  # "08:00"
    fim: str  # "18:00"
    fuso: str  # "America/Sao_Paulo"

    def descricao(self) -> str:
        nomes = ["seg", "ter", "qua", "qui", "sex", "sáb", "dom"]
        dias = ", ".join(nomes[d] for d in self.dias)
        return f"{dias}, das {self.inicio} às {self.fim}"


@dataclass(frozen=True)
class Escritorio:
    nome: str
    prazo_retorno: str
    politica_honorarios: str
    horario: Horario
    guia_triagem: Path
    nicho: str = "previdenciario"
    prompt_sistema: Path | None = None
    assuntos: tuple[str, ...] = ()
    titulo_painel: str = "Painel do escritório"
    rotulo_resumo: str = "Resumo para o advogado"


@dataclass(frozen=True)
class Config:
    modelo: str
    esforco: str
    banco: Path
    escritorio: Escritorio
    whatsapp_token: str
    whatsapp_phone_number_id: str
    whatsapp_verify_token: str
    whatsapp_app_secret: str
    whatsapp_api_versao: str
    painel_token: str
    painel_url: str
    aviso_webhook_url: str
    smtp_host: str
    smtp_porta: int
    smtp_usuario: str
    smtp_senha: str
    aviso_email_de: str
    aviso_email_para: tuple[str, ...]
    pasta_documentos: Path
    agrupar_segundos: float
    transcricao_api_key: str = ""
    transcricao_url: str = "https://api.groq.com/openai/v1/audio/transcriptions"
    transcricao_modelo: str = "whisper-large-v3-turbo"
    voz_webhook_token: str = ""


def _resolver_arquivo(valor: str, base_config: Path) -> Path:
    caminho = Path(valor)
    if caminho.is_absolute():
        return caminho
    # Relativo ao arquivo da empresa; se não achar, relativo à pasta do agente.
    perto = (base_config.parent / caminho).resolve()
    return perto if perto.exists() else (RAIZ / caminho).resolve()


def carregar_escritorio(caminho: Path) -> Escritorio:
    dados = json.loads(caminho.read_text(encoding="utf-8"))
    h = dados["horario"]
    guia = _resolver_arquivo(dados["guia_triagem"], caminho)
    prompt = _resolver_arquivo(dados["prompt_sistema"], caminho) if dados.get("prompt_sistema") else None
    politica = dados.get("politica_honorarios") or dados.get("politica_valores", "")
    assuntos = tuple(dados.get("assuntos", ()))
    return Escritorio(
        nome=dados["nome"],
        prazo_retorno=dados["prazo_retorno"],
        politica_honorarios=politica,
        horario=Horario(tuple(h["dias"]), h["inicio"], h["fim"], h["fuso"]),
        guia_triagem=guia,
        nicho=dados.get("nicho", "previdenciario"),
        prompt_sistema=prompt,
        assuntos=assuntos,
        titulo_painel=dados.get("titulo_painel", "Painel do escritório"),
        rotulo_resumo=dados.get("rotulo_resumo", "Resumo para o advogado"),
    )


def carregar_config() -> Config:
    from dotenv import load_dotenv

    load_dotenv(RAIZ / ".env")
    env = os.environ.get

    config_arquivo = env("EMPRESA_CONFIG") or env("ESCRITORIO_CONFIG") or "escritorio.json"
    caminho_escritorio = Path(config_arquivo)
    if not caminho_escritorio.is_absolute():
        caminho_escritorio = RAIZ / caminho_escritorio
    if not caminho_escritorio.exists():
        caminho_escritorio = RAIZ / "escritorio.example.json"

    def caminho(nome: str, padrao: str) -> Path:
        c = Path(env(nome, padrao))
        return c if c.is_absolute() else RAIZ / c

    return Config(
        modelo=env("CLAUDE_MODELO", "claude-haiku-5-5"),
        esforco=env("CLAUDE_ESFORCO", "high"),
        banco=caminho("BANCO", "dados/atendimento.db"),
        escritorio=carregar_escritorio(caminho_escritorio),
        whatsapp_token=env("WHATSAPP_TOKEN", ""),
        whatsapp_phone_number_id=env("WHATSAPP_PHONE_NUMBER_ID", ""),
        whatsapp_verify_token=env("WHATSAPP_VERIFY_TOKEN", ""),
        whatsapp_app_secret=env("WHATSAPP_APP_SECRET", ""),
        whatsapp_api_versao=env("WHATSAPP_API_VERSAO", "v23.0"),
        painel_token=env("PAINEL_TOKEN", ""),
        painel_url=env("PAINEL_URL", ""),
        aviso_webhook_url=env("AVISO_WEBHOOK_URL", ""),
        smtp_host=env("SMTP_HOST", ""),
        smtp_porta=int(env("SMTP_PORTA", "587")),
        smtp_usuario=env("SMTP_USUARIO", ""),
        smtp_senha=env("SMTP_SENHA", ""),
        aviso_email_de=env("AVISO_EMAIL_DE", ""),
        aviso_email_para=tuple(e.strip() for e in env("AVISO_EMAIL_PARA", "").split(",") if e.strip()),
        pasta_documentos=caminho("PASTA_DOCUMENTOS", "dados/documentos"),
        agrupar_segundos=float(env("AGRUPAR_SEGUNDOS", "4")),
        transcricao_api_key=env("TRANSCRICAO_API_KEY", ""),
        transcricao_url=env("TRANSCRICAO_URL", "https://api.groq.com/openai/v1/audio/transcriptions"),
        transcricao_modelo=env("TRANSCRICAO_MODELO", "whisper-large-v3-turbo"),
        voz_webhook_token=env("VOZ_WEBHOOK_TOKEN", ""),
    )
