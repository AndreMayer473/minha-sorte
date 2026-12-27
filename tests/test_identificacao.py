"""Cookie assinado do navegador e HMAC do IP (invariantes 9 e 10)."""

from datetime import date

import pytest

from src.models.regras import identificacao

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
    # compare_digest com str não ASCII levanta TypeError, que viraria erro 500.
    assert identificacao.verificar("abc.é", CHAVE) is None
    assert identificacao.verificar("ção.carimbo", CHAVE) is None


def test_prova_do_captcha_so_vale_para_o_mesmo_navegador_e_dia():
    hoje, amanha = date(2026, 12, 27), date(2026, 12, 28)
    prova = identificacao.provar_captcha("abc", hoje, CHAVE)
    assert identificacao.captcha_provado(prova, "abc", hoje, CHAVE)
    assert not identificacao.captcha_provado(prova, "outro", hoje, CHAVE)
    assert not identificacao.captcha_provado(prova, "abc", amanha, CHAVE)
    assert not identificacao.captcha_provado(prova, "abc", hoje, b"outra-chave")
    for falsa in ("", "é", prova[:-1]):
        assert not identificacao.captcha_provado(falsa, "abc", hoje, CHAVE)


def test_prova_do_captcha_nao_serve_de_cookie_do_navegador():
    hoje = date(2026, 12, 27)
    prova = identificacao.provar_captcha("abc", hoje, CHAVE)
    assert identificacao.verificar(f"captcha.{hoje.isoformat()}.abc.{prova}", CHAVE) is None


def _hash(ip):
    return identificacao.hash_do_ip(ip, date(2026, 12, 27), CHAVE)


def test_ipv6_conta_pelo_bloco_da_rede():
    assert _hash("2804:14c:1:2::1") == _hash("2804:14c:1:2:ffff:ffff:ffff:ffff")
    assert _hash("2804:14c:1:2::1") != _hash("2804:14c:1:3::1")


def test_ipv4_conta_pelo_endereco_inteiro():
    assert _hash("203.0.113.7") != _hash("203.0.113.8")
    assert _hash("::ffff:203.0.113.7") == _hash("203.0.113.7")
    assert _hash("desconhecido") != _hash("203.0.113.7")
