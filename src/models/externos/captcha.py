"""Validação do captcha (invariante 11).

- `CaptchaTurnstile`: o do site publicado (Cloudflare Turnstile);
- `CaptchaLocal`: só no servidor local; aceita o token "local", para testar o
  fluxo sem conta no Cloudflare;
- `CaptchaIndisponivel`: quando faltam as chaves; recusa todo token (falha
  fechada).

Como o Turnstile funciona: a tela mostra o widget com a chave do site
(pública); a Cloudflare entrega ao navegador um token de uso único, válido por
5 minutos; o servidor pergunta à Cloudflare, com a chave secreta, se o token é
verdadeiro. Sem essa pergunta, qualquer um inventaria um token.
"""

import logging
from typing import Protocol

import httpx

TOKEN_LOCAL = "local"
URL_SITEVERIFY = "https://challenges.cloudflare.com/turnstile/v0/siteverify"
TEMPO_LIMITE_S = 5.0

# Códigos que falam do token. Os outros (chave secreta errada, erro interno da
# Cloudflare...) são problema do site, não de quem está jogando.
_ERROS_DO_TOKEN = {"missing-input-response", "invalid-input-response", "timeout-or-duplicate"}

_log = logging.getLogger(__name__)


class ErroDeCaptcha(Exception):
    """Não deu para conferir o token. O site responde "indisponível" e não sorteia."""


class ValidadorCaptcha(Protocol):
    modo: str | None  # o que a tela precisa mostrar: "local", "turnstile" ou None
    chave_site: str | None  # chave pública do widget, só no modo "turnstile"

    def validar(self, token: str) -> bool: ...


class CaptchaTurnstile:
    modo = "turnstile"

    def __init__(self, chave_site: str, chave_secreta: str) -> None:
        self.chave_site = chave_site
        self._chave_secreta = chave_secreta

    def validar(self, token: str) -> bool:
        # O IP (`remoteip`) é opcional e não é enviado: o IP em texto não sai
        # do servidor (invariante 9).
        try:
            resposta = httpx.post(
                URL_SITEVERIFY,
                data={"secret": self._chave_secreta, "response": token},
                timeout=TEMPO_LIMITE_S,
            )
            corpo = resposta.json()
        except (httpx.HTTPError, ValueError) as erro:
            _log.error("Turnstile sem resposta válida: %s", type(erro).__name__)
            raise ErroDeCaptcha("Turnstile sem resposta válida") from erro

        if not isinstance(corpo, dict):
            raise ErroDeCaptcha("Turnstile respondeu em formato inesperado")
        if corpo.get("success") is True:
            return True
        codigos = corpo.get("error-codes") or []
        if _ERROS_DO_TOKEN.intersection(codigos):
            return False
        _log.error("Turnstile recusou a consulta: %s", codigos)
        raise ErroDeCaptcha("Turnstile recusou a consulta")


class CaptchaLocal:
    modo = "local"
    chave_site = None

    def validar(self, token: str) -> bool:
        return token == TOKEN_LOCAL


class CaptchaIndisponivel:
    modo = None
    chave_site = None

    def validar(self, token: str) -> bool:
        return False
