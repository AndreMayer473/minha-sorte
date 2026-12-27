"""Validação do captcha (invariante 11).

A integração com o Cloudflare Turnstile entra na fase 5. Até lá:
- `CaptchaLocal`: só no servidor local; aceita o token "local", para testar o
  fluxo sem conta no Cloudflare;
- `CaptchaIndisponivel`: o padrão; recusa todo token (falha fechada).
"""

from typing import Protocol

TOKEN_LOCAL = "local"


class ValidadorCaptcha(Protocol):
    modo: str | None  # o que a tela precisa mostrar: "local", "turnstile" ou None

    def validar(self, token: str, ip: str) -> bool: ...


class CaptchaLocal:
    modo = "local"

    def validar(self, token: str, ip: str) -> bool:
        return token == TOKEN_LOCAL


class CaptchaIndisponivel:
    modo = None

    def validar(self, token: str, ip: str) -> bool:
        return False
