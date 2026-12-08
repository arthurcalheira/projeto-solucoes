"""Formato da resposta do agente: mensagens ao cliente, ação e ficha do caso.

O SCHEMA vai para a API (saída estruturada) e garante JSON válido nesse formato.
Os modelos Pydantic validam a resposta do lado de cá e dão tipos ao resto do código.
Se mudar um, mude o outro: tests/test_ficha.py confere que estão iguais.
"""

from __future__ import annotations

import copy
from typing import Literal

from pydantic import BaseModel, ConfigDict

Nivel = Literal["alta", "media", "baixa"]

# Nomes legíveis para o painel e os avisos (cobre advocacia, energia solar, odonto/estética e voz).
ASSUNTOS = {
    # Advocacia previdenciária
    "aposentadoria": "Aposentadoria",
    "incapacidade": "Doença ou acidente",
    "bpc": "BPC/LOAS",
    "pensao": "Pensão por morte",
    "negativa": "Negativa do INSS",
    # Energia solar
    "solar_residencial": "Solar residencial",
    "solar_comercial": "Solar comercial (B2B)",
    "condominio": "Condomínio",
    "manutencao": "Manutenção / limpeza",
    # Odontologia e estética
    "implante": "Implante / Protocolo",
    "ortodontia": "Ortodontia / Alinhadores",
    "estetica_dental": "Lentes / Clareamento",
    "harmonizacao": "Harmonização / Estética",
    "urgencia": "Dor / Urgência",
    "remarcacao": "Remarcação",
    # Gerais / Voz
    "ligacao_voz": "Ligação (Voz IA)",
    "outro": "Outro assunto",
    "": "",
}
CASO_DE = {"proprio": "Próprio", "familiar": "Familiar", "empresa": "Empresa / CNPJ", "": ""}
Acao = Literal["continuar", "humano", "concluido"]


def rotulo_assunto(codigo: str) -> str:
    if not codigo:
        return ""
    return ASSUNTOS.get(codigo, codigo.replace("_", " ").capitalize())


class _Base(BaseModel):
    model_config = ConfigDict(extra="forbid")


class Resposta(_Base):
    pergunta: str
    resposta: str


class Sinal(_Base):
    texto: str
    nivel: Nivel


class Ficha(_Base):
    nome: str
    caso_de: Literal["proprio", "familiar", "empresa", ""]
    assunto: str
    beneficio_negado: str
    cidade_uf: str
    respostas: list[Resposta]
    sinais: list[Sinal]
    documentos_recebidos: list[str]
    documentos_pendentes: list[str]
    prioridade: Literal["alta", "media", "baixa", ""]
    resumo_para_advogado: str

    @classmethod
    def vazia(cls) -> "Ficha":
        return cls(
            nome="", caso_de="", assunto="", beneficio_negado="", cidade_uf="",
            respostas=[], sinais=[], documentos_recebidos=[], documentos_pendentes=[],
            prioridade="", resumo_para_advogado="",
        )


class TurnoAgente(_Base):
    mensagens: list[str]
    acao: Acao
    motivo_humano: str
    ficha: Ficha


def _objeto(propriedades: dict) -> dict:
    return {
        "type": "object",
        "properties": propriedades,
        "required": list(propriedades),
        "additionalProperties": False,
    }


_TEXTO = {"type": "string"}
_LISTA_TEXTO = {"type": "array", "items": _TEXTO}

SCHEMA: dict = _objeto({
    "mensagens": _LISTA_TEXTO,
    "acao": {"type": "string", "enum": ["continuar", "humano", "concluido"]},
    "motivo_humano": _TEXTO,
    "ficha": _objeto({
        "nome": _TEXTO,
        "caso_de": {"type": "string", "enum": ["proprio", "familiar", "empresa", ""]},
        "assunto": _TEXTO,
        "beneficio_negado": _TEXTO,
        "cidade_uf": _TEXTO,
        "respostas": {"type": "array", "items": _objeto({"pergunta": _TEXTO, "resposta": _TEXTO})},
        "sinais": {
            "type": "array",
            "items": _objeto({
                "texto": _TEXTO,
                "nivel": {"type": "string", "enum": ["alta", "media", "baixa"]},
            }),
        },
        "documentos_recebidos": _LISTA_TEXTO,
        "documentos_pendentes": _LISTA_TEXTO,
        "prioridade": {"type": "string", "enum": ["alta", "media", "baixa", ""]},
        "resumo_para_advogado": _TEXTO,
    }),
})


def schema_para_assuntos(assuntos: tuple[str, ...] | list[str]) -> dict:
    """Restringe o enum de ficha.assunto aos códigos configurados pelo nicho."""
    if not assuntos:
        return SCHEMA
    copia = copy.deepcopy(SCHEMA)
    lista = list(dict.fromkeys([*assuntos, ""]))
    copia["properties"]["ficha"]["properties"]["assunto"] = {"type": "string", "enum": lista}
    return copia
