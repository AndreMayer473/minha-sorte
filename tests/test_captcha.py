"""Turnstile sem rede: `httpx.post` é trocado por uma resposta combinada."""

import httpx
import pytest

from src.config import Config
from src.controllers.dependencias import obter_captcha
from src.models.externos import captcha
from src.models.externos.captcha import (
    CaptchaIndisponivel,
    CaptchaLocal,
    CaptchaTurnstile,
    ErroDeCaptcha,
)
from src.views.textos import MENSAGENS_DE_ERRO


def _cloudflare_responde(monkeypatch, resposta) -> list[dict]:
    enviados = []

    def post(url, data, timeout):
        assert url == captcha.URL_SITEVERIFY and timeout
        enviados.append(data)
        if isinstance(resposta, Exception):
            raise resposta
        return resposta

    monkeypatch.setattr(captcha.httpx, "post", post)
    return enviados


def _recusa(*codigos):
    return httpx.Response(200, json={"success": False, "error-codes": list(codigos)})


turnstile = CaptchaTurnstile("site", "secreta")


def test_token_aprovado_envia_so_a_chave_secreta_e_o_token(monkeypatch):
    enviados = _cloudflare_responde(monkeypatch, httpx.Response(200, json={"success": True}))
    assert turnstile.validar("tok") is True
    assert enviados == [{"secret": "secreta", "response": "tok"}]  # sem IP (invariante 9)


@pytest.mark.parametrize("codigo", ["invalid-input-response", "timeout-or-duplicate"])
def test_token_ruim_e_recusado(monkeypatch, codigo):
    _cloudflare_responde(monkeypatch, _recusa(codigo))
    assert turnstile.validar("tok") is False


@pytest.mark.parametrize(
    "resposta",
    [
        httpx.ConnectTimeout("demorou"),
        httpx.Response(502, text="<html>"),
        httpx.Response(200, json=[]),
        _recusa("invalid-input-secret"),
        _recusa("internal-error"),
        _recusa(),
    ],
)
def test_falha_da_consulta_nao_aprova_nem_culpa_a_pessoa(monkeypatch, resposta):
    _cloudflare_responde(monkeypatch, resposta)
    with pytest.raises(ErroDeCaptcha):
        turnstile.validar("tok")


def _config(**extra) -> Config:
    base = dict(
        dados_em_memoria=True,
        captcha_local=False,
        redis_url=None,
        redis_token=None,
        chave_cookie=b"k",
        chave_ip=b"k",
    )
    return Config(**{**base, **extra})


def test_escolha_do_validador():
    chaves = dict(turnstile_chave_site="s", turnstile_chave_secreta="x")
    assert isinstance(obter_captcha(_config(**chaves)), CaptchaTurnstile)
    assert isinstance(obter_captcha(_config(captcha_local=True, **chaves)), CaptchaLocal)
    # Falta uma das chaves: recusa tudo (falha fechada).
    assert isinstance(obter_captcha(_config()), CaptchaIndisponivel)
    assert isinstance(obter_captcha(_config(turnstile_chave_site="s")), CaptchaIndisponivel)
    assert isinstance(obter_captcha(_config(turnstile_chave_secreta="x")), CaptchaIndisponivel)


def test_fluxo_na_api(cliente, app_de_teste, monkeypatch):
    app_de_teste.dependency_overrides[obter_captcha] = lambda: turnstile

    def jogar(**extra):
        return cliente.post("/api/tentativas", json={"apelido": "Ana", **extra})

    for _ in range(20):
        assert jogar().status_code == 200
    pedido = jogar()
    assert pedido.status_code == 403
    assert pedido.json()["modo_captcha"] == "turnstile"
    assert pedido.json()["chave_site_captcha"] == "site"
    assert "secreta" not in pedido.text

    _cloudflare_responde(monkeypatch, _recusa("invalid-input-response"))
    assert jogar(token_captcha="ruim").status_code == 403

    # Cloudflare fora do ar: não sorteia, não conta.
    _cloudflare_responde(monkeypatch, httpx.ConnectError("fora do ar"))
    r = jogar(token_captcha="tok")
    assert r.status_code == 503
    assert r.json()["mensagem"] == MENSAGENS_DE_ERRO["indisponivel"]

    _cloudflare_responde(monkeypatch, httpx.Response(200, json={"success": True}))
    assert jogar(token_captcha="tok").json()["numero_tentativa"] == 21


def test_entrada_com_a_cloudflare_fora_do_ar_nao_deixa_passar(
    cliente_na_porta, app_de_teste, monkeypatch
):
    app_de_teste.dependency_overrides[obter_captcha] = lambda: turnstile
    _cloudflare_responde(monkeypatch, httpx.ConnectError("fora do ar"))
    r = cliente_na_porta.post("/api/apelido", json={"apelido": "Ana", "token_captcha": "tok"})
    assert r.status_code == 503
    assert "set-cookie" not in r.headers
