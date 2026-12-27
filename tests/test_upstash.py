"""Tempo limite do cliente do Upstash, com um servidor falso neste PC (sem internet)."""

import socket
import time
from datetime import date, datetime, timezone

import httpx
import pytest

from src.models.dados.repositorio import ErroDeDados
from src.models.dados.upstash import TEMPO_LIMITE_S, RepositorioUpstash

HOJE = date(2026, 12, 27)
EXPIRA = datetime(2026, 12, 28, 3, tzinfo=timezone.utc)


@pytest.fixture
def banco_travado():
    """Aceita a conexão e nunca responde, como um banco travado."""
    with socket.create_server(("127.0.0.1", 0)) as servidor:
        yield f"http://127.0.0.1:{servidor.getsockname()[1]}"


@pytest.mark.parametrize(
    "operacao",
    [
        lambda r: r.reservar_tentativa(HOJE, "nav", "ip", False, False, EXPIRA),
        lambda r: r.registrar_no_historico(HOJE, {"apelido": "Ana"}, EXPIRA),
        lambda r: r.ler_historico(HOJE),
    ],
    ids=["reservar", "registrar", "ler"],
)
def test_banco_travado_vira_erro_de_dados(banco_travado, operacao):
    repositorio = RepositorioUpstash(banco_travado, "token", tempo_limite_s=0.2)
    inicio = time.monotonic()
    with pytest.raises(ErroDeDados) as erro:
        operacao(repositorio)
    assert isinstance(erro.value.__cause__, httpx.TimeoutException)
    assert time.monotonic() - inicio < 3


def test_tempo_limite_vale_por_padrao():
    repositorio = RepositorioUpstash("http://127.0.0.1:1", "token")
    assert repositorio._redis._http._client.timeout == httpx.Timeout(TEMPO_LIMITE_S)
