"""Limites de tentativas por dia (CONTEXTO_CODIGO.md, 7.7 e 7.8).

Funções puras: recebem o número da tentativa e decidem. Quem conta é o
repositório, de forma atômica (invariante 8). O script Lua de
models/dados/upstash.py repete a função `avaliar`: mudou aqui, muda lá.
"""

from enum import Enum

LIMITE_HISTORICO = 1  # só a 1ª tentativa do dia de cada navegador vale para o histórico
TAMANHO_HISTORICO = 20  # o histórico mostra as últimas 20 do dia
PRIMEIRO_CAPTCHA = 11  # 11ª, 21ª, 31ª...
INTERVALO_CAPTCHA = 10
LIMITE_IP = 100  # a 101ª tentativa do mesmo IP é bloqueada


class Situacao(Enum):
    LIBERADA = "liberada"
    EXIGE_CAPTCHA = "exige_captcha"
    BLOQUEADA = "bloqueada"


def aparece_no_historico(numero_navegador: int) -> bool:
    """Só a primeira tentativa do dia, com ou sem trio."""
    return numero_navegador <= LIMITE_HISTORICO


def exige_captcha(numero: int) -> bool:
    return numero >= PRIMEIRO_CAPTCHA and (numero - PRIMEIRO_CAPTCHA) % INTERVALO_CAPTCHA == 0


def ip_bloqueado(numero_ip: int) -> bool:
    return numero_ip > LIMITE_IP


def avaliar(numero_navegador: int, numero_ip: int, captcha_ok: bool) -> Situacao:
    """Decide a tentativa de número `numero_navegador` (no navegador) e `numero_ip` (no IP)."""
    if ip_bloqueado(numero_ip):
        return Situacao.BLOQUEADA
    if (exige_captcha(numero_navegador) or exige_captcha(numero_ip)) and not captcha_ok:
        return Situacao.EXIGE_CAPTCHA
    return Situacao.LIBERADA
