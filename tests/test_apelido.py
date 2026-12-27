"""Formato do apelido (CONTEXTO_CODIGO.md, 7.9)."""

import pytest

from src.models.regras import apelido


@pytest.mark.parametrize(
    ("entrada", "esperado"),
    [
        ("André", "André"),
        ("Zé", "Zé"),
        ("  João   Silva  ", "João Silva"),
        ("ana.bia-c_d 2", "ana.bia-c_d 2"),
        ("x" * 20, "x" * 20),
        ("Andre\u0301", "André"),  # "e" + acento combinado vira "é"
    ],
)
def test_apelidos_validos(entrada, esperado):
    assert apelido.validar(entrada) == esperado


@pytest.mark.parametrize(
    "entrada",
    [
        "",
        " ",
        "a",
        "x" * 21,
        "<b>",
        "<script>",
        "Ana&Bia",
        "a@b",
        "Ana\tBia",
        "Ana\nBia",
        "olá!",
        "a/b",
    ],
)
def test_apelidos_invalidos(entrada):
    assert apelido.validar(entrada) is None


@pytest.mark.parametrize("invisivel", ["\u3164\u3164", "\u115f\u1160", "\uffa0\uffa0", "A\u3164"])
def test_apelido_com_letra_invisivel_e_recusado(invisivel):
    assert apelido.validar(invisivel) is None
