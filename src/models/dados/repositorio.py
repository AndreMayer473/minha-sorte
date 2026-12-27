"""O contrato do armazenamento: o que os controllers podem pedir aos dados.

Existem duas implementações com o mesmo contrato:
- `upstash.RepositorioUpstash`: o site de verdade (invariante 7);
- `memoria.RepositorioEmMemoria`: testes e servidor local, só quando pedido
  explicitamente (MINHA_SORTE_DADOS=memoria).

Por que um contrato: os controllers não sabem qual das duas estão usando, e
os testes rodam sem rede trocando uma pela outra.
"""

from dataclasses import dataclass
from datetime import date, datetime
from typing import Protocol

from src.models.regras.limites import Situacao


class ErroDeDados(Exception):
    """O armazenamento falhou. Quem recebe responde com mensagem amigável e não sorteia."""


@dataclass(frozen=True)
class Reserva:
    situacao: Situacao
    numero_navegador: int  # número desta tentativa no dia, no navegador


class Repositorio(Protocol):
    def reservar_tentativa(
        self,
        dia: date,
        navegador: str,
        ip: str,
        captcha_ok: bool,
        captcha_da_entrada: bool,
        expira_em: datetime,
    ) -> Reserva:
        """Confere os limites e, se liberada, conta a tentativa — tudo numa operação atômica.

        Os dois captchas estão explicados em `limites.avaliar`.
        Tentativa bloqueada ou sem captcha não é contada.
        """
        ...

    def registrar_no_historico(self, dia: date, item: dict, expira_em: datetime) -> None:
        """Põe o item no topo do histórico do dia e mantém só os últimos 20."""
        ...

    def ler_historico(self, dia: date) -> list[dict]:
        """Os itens do dia, do mais recente para o mais antigo."""
        ...


def chave_navegador(dia: date, navegador: str) -> str:
    return f"ms:{dia.isoformat()}:navegador:{navegador}"


def chave_ip(dia: date, ip: str) -> str:
    return f"ms:{dia.isoformat()}:ip:{ip}"


def chave_historico(dia: date) -> str:
    return f"ms:{dia.isoformat()}:historico"
