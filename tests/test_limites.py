"""Limites de tentativas por dia (CONTEXTO_CODIGO.md, 7.7 e 7.8)."""

import pytest

from src.models.regras import limites
from src.models.regras.limites import Situacao


@pytest.mark.parametrize(("numero", "esperado"), [(1, True), (2, False), (3, False), (50, False)])
def test_aparece_no_historico(numero, esperado):
    assert limites.aparece_no_historico(numero) is esperado


@pytest.mark.parametrize(
    ("numero", "esperado"),
    [
        (1, False),
        (10, False),
        (11, True),
        (12, False),
        (20, False),
        (21, True),
        (31, True),
        (101, True),
    ],
)
def test_exige_captcha(numero, esperado):
    assert limites.exige_captcha(numero) is esperado


def test_avaliar():
    assert limites.avaliar(10, 10, False) is Situacao.LIBERADA
    assert limites.avaliar(11, 11, False) is Situacao.EXIGE_CAPTCHA
    assert limites.avaliar(11, 11, True) is Situacao.LIBERADA
    assert limites.avaliar(5, 21, False) is Situacao.EXIGE_CAPTCHA  # pelo IP
    assert limites.avaliar(5, 100, False) is Situacao.LIBERADA
    assert limites.avaliar(5, 101, True) is Situacao.BLOQUEADA  # captcha não libera
