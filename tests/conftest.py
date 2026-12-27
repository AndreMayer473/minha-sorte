"""Peças compartilhadas pelos testes da API: tudo sem rede (invariante 15).

`app.dependency_overrides` troca as dependências reais pelas de teste:
repositório em memória, captcha local e um relógio que o teste controla.
"""

from datetime import datetime

import pytest
from fastapi.testclient import TestClient

from src.config import Config
from src.controllers.dependencias import obter_agora, obter_captcha, obter_config, obter_repositorio
from src.main import app
from src.models.dados.memoria import RepositorioEmMemoria
from src.models.externos.captcha import CaptchaLocal
from src.models.regras import sorteio
from src.models.regras.dia import FUSO

CONFIG_DE_TESTE = Config(
    dados_em_memoria=True,
    captcha_local=True,
    redis_url=None,
    redis_token=None,
    chave_cookie=b"chave-de-teste-cookie",
    chave_ip=b"chave-de-teste-ip",
)


class Relogio:
    def __init__(self) -> None:
        self.momento = datetime(2026, 12, 26, 15, 0, tzinfo=FUSO)

    def __call__(self) -> datetime:
        return self.momento


@pytest.fixture
def repositorio():
    return RepositorioEmMemoria()


@pytest.fixture
def sempre_trio(monkeypatch):
    """Todo rolo para no primeiro símbolo: trio nas duas etapas."""
    monkeypatch.setattr(sorteio.secrets, "choice", lambda simbolos: simbolos[0])


@pytest.fixture
def relogio():
    return Relogio()


@pytest.fixture
def app_de_teste(repositorio, relogio):
    app.dependency_overrides = {
        obter_config: lambda: CONFIG_DE_TESTE,
        obter_repositorio: lambda: repositorio,
        obter_captcha: lambda: CaptchaLocal(),
        obter_agora: relogio,
    }
    yield app
    app.dependency_overrides = {}


@pytest.fixture
def entrar():
    """O clique em "Continuar", com o captcha confirmado."""

    def clicar(cliente):
        return cliente.post("/api/apelido", json={"apelido": "Ana", "token_captcha": "local"})

    return clicar


@pytest.fixture
def cliente_na_porta(app_de_teste):
    """Navegador que acabou de abrir o site: sem cookie e sem captcha."""
    # base_url https: o cookie é Secure e só volta em HTTPS, como no site real.
    with TestClient(app_de_teste, base_url="https://testserver") as c:
        yield c


@pytest.fixture
def cliente(cliente_na_porta, entrar):
    """Navegador que já passou pela entrada."""
    entrar(cliente_na_porta)
    return cliente_na_porta


@pytest.fixture
def novo_cliente(app_de_teste, entrar):
    """Fábrica de clientes: cada um é um navegador diferente, que já passou pela entrada."""
    abertos = []

    def criar(ip: str = "203.0.113.7") -> TestClient:
        c = TestClient(
            app_de_teste,
            base_url="https://testserver",
            headers={"x-vercel-forwarded-for": ip},
        )
        entrar(c)
        abertos.append(c)
        return c

    yield criar
    for c in abertos:
        c.close()
