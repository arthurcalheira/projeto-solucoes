from app.config import RAIZ, carregar_escritorio
from app.ficha import Ficha, rotulo_assunto, schema_para_assuntos
from app.prompt import montar_prompt_sistema


def test_carrega_e_monta_prompt_energia_solar():
    empresa = carregar_escritorio(RAIZ / "perfis" / "energia-solar.example.json")
    assert empresa.nicho == "energia_solar"
    assert "solar_residencial" in empresa.assuntos
    texto = montar_prompt_sistema(empresa)
    assert empresa.nome in texto
    assert "Coelba" in texto
    assert "{{" not in texto


def test_carrega_e_monta_prompt_odontologia_estetica():
    empresa = carregar_escritorio(RAIZ / "perfis" / "odontologia-estetica.example.json")
    assert empresa.nicho == "odontologia_estetica"
    assert "implante" in empresa.assuntos and "harmonizacao" in empresa.assuntos
    texto = montar_prompt_sistema(empresa)
    assert empresa.nome in texto
    assert "CFO" in texto and "CFM" in texto
    assert "{{" not in texto


def test_schema_para_assuntos_restringe_enum_sem_mutar_base():
    schema = schema_para_assuntos(("implante", "harmonizacao"))
    campo = schema["properties"]["ficha"]["properties"]["assunto"]
    assert campo == {"type": "string", "enum": ["implante", "harmonizacao", ""]}
    # Ficha continua aceitando assuntos de qualquer nicho.
    ficha = Ficha.model_validate(Ficha.vazia().model_dump() | {"assunto": "solar_comercial", "caso_de": "empresa"})
    assert ficha.assunto == "solar_comercial"
    assert rotulo_assunto("solar_comercial") == "Solar comercial (B2B)"
    assert rotulo_assunto("assunto_novo") == "Assunto novo"
