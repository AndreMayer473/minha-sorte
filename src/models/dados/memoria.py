"""Repositório em memória: para testes e para rodar o site no PC.

Nunca é usado na Vercel: lá o processo não guarda estado (invariante 7). A
trava (Lock) faz o papel da atomicidade do Redis: duas requisições ao mesmo
tempo não leem a mesma contagem (invariante 8).
"""

import threading
from datetime import date, datetime

from src.models.regras import limites
from src.models.regras.limites import Situacao

from .repositorio import Reserva, chave_historico, chave_ip, chave_navegador


class RepositorioEmMemoria:
    def __init__(self) -> None:
        self._trava = threading.Lock()
        self._contagens: dict[str, int] = {}
        self._historicos: dict[str, list[dict]] = {}

    def reservar_tentativa(
        self,
        dia: date,
        navegador: str,
        ip: str,
        captcha_ok: bool,
        captcha_da_entrada: bool,
        expira_em: datetime,
    ) -> Reserva:
        k_nav, k_ip = chave_navegador(dia, navegador), chave_ip(dia, ip)
        with self._trava:
            numero_nav = self._contagens.get(k_nav, 0) + 1
            numero_ip = self._contagens.get(k_ip, 0) + 1
            situacao = limites.avaliar(numero_nav, numero_ip, captcha_ok, captcha_da_entrada)
            if situacao is Situacao.LIBERADA:
                self._contagens[k_nav] = numero_nav
                self._contagens[k_ip] = numero_ip
        return Reserva(situacao, numero_nav)

    def registrar_no_historico(self, dia: date, item: dict, expira_em: datetime) -> None:
        with self._trava:
            lista = self._historicos.setdefault(chave_historico(dia), [])
            lista.insert(0, dict(item))
            del lista[limites.TAMANHO_HISTORICO :]

    def ler_historico(self, dia: date) -> list[dict]:
        with self._trava:
            return [dict(i) for i in self._historicos.get(chave_historico(dia), [])]
