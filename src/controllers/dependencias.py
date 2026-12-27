"""O que os controllers recebem prontos, por injeção de dependência do FastAPI.

Com `Depends`, a rota declara do que precisa (configuração, repositório,
captcha, relógio) e o FastAPI entrega. Nos testes, `app.dependency_overrides`
troca cada peça (repositório em memória, relógio parado na meia-noite...) sem
mexer no código da rota.
"""

from datetime import datetime
from functools import lru_cache

from fastapi import Depends

from src import config as configuracao
from src.config import Config
from src.models.dados.memoria import RepositorioEmMemoria
from src.models.dados.repositorio import ErroDeDados, Repositorio
from src.models.externos.captcha import (
    CaptchaIndisponivel,
    CaptchaLocal,
    CaptchaTurnstile,
    ValidadorCaptcha,
)
from src.models.regras import dia


@lru_cache
def obter_config() -> Config:
    return configuracao.carregar()


@lru_cache
def _repositorio_em_memoria() -> RepositorioEmMemoria:
    return RepositorioEmMemoria()


@lru_cache
def _repositorio_upstash(url: str, token: str) -> Repositorio:
    # Import aqui dentro: quem roda em memória não precisa da biblioteca.
    # O cliente é reaproveitado enquanto a função está "quente", como a
    # documentação do Upstash recomenda; ele não guarda dado do jogo.
    from src.models.dados.upstash import RepositorioUpstash

    return RepositorioUpstash(url, token)


def obter_repositorio(config: Config = Depends(obter_config)) -> Repositorio:
    if config.dados_em_memoria:
        return _repositorio_em_memoria()
    if not config.redis_url or not config.redis_token:
        raise ErroDeDados("Redis não configurado")
    return _repositorio_upstash(config.redis_url, config.redis_token)


def obter_captcha(config: Config = Depends(obter_config)) -> ValidadorCaptcha:
    if config.captcha_local:
        return CaptchaLocal()
    if config.turnstile_chave_site and config.turnstile_chave_secreta:
        return CaptchaTurnstile(config.turnstile_chave_site, config.turnstile_chave_secreta)
    return CaptchaIndisponivel()


def obter_agora() -> datetime:
    return dia.agora()
