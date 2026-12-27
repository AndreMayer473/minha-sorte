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
        (1, False),  # a 1ª do navegador é a do captcha da entrada (test_avaliar)
        (11, False),
        (20, False),
        (21, True),
        (22, False),
        (40, False),
        (41, True),
        (101, True),
    ],
)
def test_exige_captcha(numero, esperado):
    assert limites.exige_captcha(numero) is esperado


LIBERADA, EXIGE, BLOQUEADA = Situacao.LIBERADA, Situacao.EXIGE_CAPTCHA, Situacao.BLOQUEADA


@pytest.mark.parametrize(
    ("navegador", "ip", "captcha_ok", "da_entrada", "esperado"),
    [
        # A 1ª do navegador exige um captcha: o da entrada ou um junto com ela.
        (1, 1, False, False, EXIGE),
        (1, 1, False, True, LIBERADA),
        (1, 1, True, False, LIBERADA),
        # Da 2ª à 20ª, livre. Trocar de rede (1ª daquele IP) não pede captcha.
        (2, 2, False, False, LIBERADA),
        (20, 20, False, False, LIBERADA),
        (5, 1, False, False, LIBERADA),
        # Na 21ª, o captcha da entrada não serve mais.
        (21, 21, False, True, EXIGE),
        (21, 21, True, False, LIBERADA),
        # A conta do IP não pede captcha: outro aparelho no mesmo Wi-Fi não o adianta.
        (1, 21, False, True, LIBERADA),
        (4, 21, False, True, LIBERADA),
        (15, 41, False, True, LIBERADA),
        (21, 38, False, True, EXIGE),
        # 100 por IP: captcha nenhum libera a 101ª.
        (5, 100, False, False, LIBERADA),
        (1, 101, True, True, BLOQUEADA),
        (5, 101, True, True, BLOQUEADA),
    ],
)
def test_avaliar(navegador, ip, captcha_ok, da_entrada, esperado):
    assert limites.avaliar(navegador, ip, captcha_ok, da_entrada) is esperado
