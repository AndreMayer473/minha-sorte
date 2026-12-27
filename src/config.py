"""Configuração lida das variáveis de ambiente (invariante 13: segredos só aqui).

Nomes e para que servem: CONTEXTO_CODIGO.md, seção 3, e .env.example.
"""

import os
from dataclasses import dataclass


class ErroDeConfiguracao(Exception):
    """Falta uma variável obrigatória. O site responde "indisponível" e não sorteia."""


@dataclass(frozen=True)
class Config:
    dados_em_memoria: bool  # só no PC: MINHA_SORTE_DADOS=memoria
    captcha_local: bool  # só no PC: MINHA_SORTE_CAPTCHA=local
    redis_url: str | None
    redis_token: str | None
    chave_cookie: bytes | None
    chave_ip: bytes | None
    turnstile_chave_site: str | None = None  # pública: vai para a tela
    turnstile_chave_secreta: str | None = None

    def exigir_chaves(self) -> tuple[bytes, bytes]:
        if not self.chave_cookie or not self.chave_ip:
            raise ErroDeConfiguracao("CHAVE_COOKIE e CHAVE_HMAC_IP são obrigatórias")
        return self.chave_cookie, self.chave_ip


def _texto(*nomes: str) -> str | None:
    for nome in nomes:
        valor = os.environ.get(nome, "").strip()
        if valor:
            return valor
    return None


def _bytes(nome: str) -> bytes | None:
    valor = _texto(nome)
    return valor.encode() if valor else None


def carregar() -> Config:
    return Config(
        dados_em_memoria=_texto("MINHA_SORTE_DADOS") == "memoria",
        captcha_local=_texto("MINHA_SORTE_CAPTCHA") == "local",
        # A integração da Vercel cria KV_REST_API_*; o Upstash direto, UPSTASH_REDIS_REST_*.
        redis_url=_texto("UPSTASH_REDIS_REST_URL", "KV_REST_API_URL"),
        redis_token=_texto("UPSTASH_REDIS_REST_TOKEN", "KV_REST_API_TOKEN"),
        chave_cookie=_bytes("CHAVE_COOKIE"),
        chave_ip=_bytes("CHAVE_HMAC_IP"),
        turnstile_chave_site=_texto("TURNSTILE_CHAVE_SITE"),
        turnstile_chave_secreta=_texto("TURNSTILE_CHAVE_SECRETA"),
    )
