"""Testes das regras puras da fase 3: limites, dia, apelido e identificação."""

from datetime import date, datetime, timezone

import pytest

from src.models.regras import apelido, dia, identificacao, limites
from src.models.regras.limites import Situacao

# --- Limites (7.8) -----------------------------------------------------------


@pytest.mark.parametrize(
    ("numero", "esperado"), [(1, True), (2, False), (3, False), (50, False)]
)
def test_aparece_no_historico(numero, esperado):
    assert limites.aparece_no_historico(numero) is esperado


@pytest.mark.parametrize(
    ("numero", "esperado"),
    [(1, False), (10, False), (11, True), (12, False), (20, False), (21, True), (31, True), (101, True)],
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


# --- Dia em America/Sao_Paulo (7.10) ----------------------------------------


def test_dia_e_meia_noite_de_sao_paulo():
    antes = datetime(2026, 12, 26, 23, 59, 59, tzinfo=dia.FUSO)
    depois = datetime(2026, 12, 27, 0, 0, 0, tzinfo=dia.FUSO)
    assert dia.dia_de(antes) == date(2026, 12, 26)
    assert dia.dia_de(depois) == date(2026, 12, 27)
    assert dia.proxima_meia_noite(antes) == depois


def test_utc_e_convertido_para_sao_paulo():
    # 02:59 UTC do dia 27 = 23:59 do dia 26 em São Paulo (UTC-3).
    assert dia.dia_de(datetime(2026, 12, 27, 2, 59, tzinfo=timezone.utc)) == date(2026, 12, 26)
    assert dia.dia_de(datetime(2026, 12, 27, 3, 0, tzinfo=timezone.utc)) == date(2026, 12, 27)


def test_horario_sem_fuso_e_recusado():
    with pytest.raises(ValueError):
        dia.dia_de(datetime(2026, 12, 26, 12, 0))


# --- Apelido (7.9) ----------------------------------------------------------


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
    ["", " ", "a", "x" * 21, "<b>", "<script>", "Ana&Bia", "a@b", "Ana\tBia", "Ana\nBia", "olá!", "a/b"],
)
def test_apelidos_invalidos(entrada):
    assert apelido.validar(entrada) is None


# --- Identificação: cookie assinado e HMAC do IP ----------------------------

CHAVE = b"chave-de-teste"


def test_cookie_assinado_volta_o_codigo():
    codigo = identificacao.novo_codigo_navegador()
    assert identificacao.verificar(identificacao.assinar(codigo, CHAVE), CHAVE) == codigo


@pytest.mark.parametrize("estrago", ["codigo", "carimbo", "chave", "formato"])
def test_cookie_alterado_e_recusado(estrago):
    codigo = identificacao.novo_codigo_navegador()
    valor = identificacao.assinar(codigo, CHAVE)
    chave = CHAVE
    if estrago == "codigo":
        valor = "A" + valor
    elif estrago == "carimbo":
        valor = valor[:-1] + ("A" if valor[-1] != "A" else "B")
    elif estrago == "chave":
        chave = b"outra-chave"
    else:
        valor = codigo  # sem carimbo
    assert identificacao.verificar(valor, chave) is None


def test_hash_do_ip_nao_contem_o_ip_e_muda_por_dia_e_chave():
    ip = "203.0.113.7"
    h1 = identificacao.hash_do_ip(ip, date(2026, 12, 26), CHAVE)
    assert ip not in h1
    assert h1 == identificacao.hash_do_ip(ip, date(2026, 12, 26), CHAVE)
    assert h1 != identificacao.hash_do_ip(ip, date(2026, 12, 27), CHAVE)
    assert h1 != identificacao.hash_do_ip(ip, date(2026, 12, 26), b"outra")


def test_cookie_com_caractere_nao_ascii_e_recusado_sem_erro():
    # Achado da revisão: compare_digest com str não ASCII levantava TypeError (erro 500).
    assert identificacao.verificar("abc.é", CHAVE) is None
    assert identificacao.verificar("ção.carimbo", CHAVE) is None


@pytest.mark.parametrize("invisivel", ["\u3164\u3164", "\u115f\u1160", "\uffa0\uffa0", "A\u3164"])
def test_apelido_com_letra_invisivel_e_recusado(invisivel):
    assert apelido.validar(invisivel) is None


def _hash(ip):
    return identificacao.hash_do_ip(ip, date(2026, 12, 27), CHAVE)


def test_ipv6_conta_pelo_bloco_da_rede():
    assert _hash("2804:14c:1:2::1") == _hash("2804:14c:1:2:ffff:ffff:ffff:ffff")
    assert _hash("2804:14c:1:2::1") != _hash("2804:14c:1:3::1")


def test_ipv4_conta_pelo_endereco_inteiro():
    assert _hash("203.0.113.7") != _hash("203.0.113.8")
    assert _hash("::ffff:203.0.113.7") == _hash("203.0.113.7")
    assert _hash("desconhecido") != _hash("203.0.113.7")
