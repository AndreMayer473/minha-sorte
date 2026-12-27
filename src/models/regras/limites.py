"""Limites de tentativas por dia (CONTEXTO_CODIGO.md, 7.7 e 7.8).

Funções puras: recebem o número da tentativa e decidem. Quem conta é o
repositório, de forma atômica (invariante 8). O script Lua de
models/dados/upstash.py repete a função `avaliar`: mudou aqui, muda lá.
"""

from enum import Enum

LIMITE_HISTORICO = 1  # só a 1ª tentativa do dia de cada navegador vale para o histórico
TAMANHO_HISTORICO = 20  # o histórico mostra as últimas 20 do dia
INTERVALO_CAPTCHA = 20  # depois do captcha da entrada, na 21ª, 41ª, 61ª...
LIMITE_IP = 100  # a 101ª tentativa do mesmo IP é bloqueada


class Situacao(Enum):
    LIBERADA = "liberada"
    EXIGE_CAPTCHA = "exige_captcha"
    BLOQUEADA = "bloqueada"


def aparece_no_historico(numero_navegador: int) -> bool:
    """Só a primeira tentativa do dia, com ou sem trio."""
    return numero_navegador <= LIMITE_HISTORICO


def exige_captcha(numero_navegador: int) -> bool:
    """21ª, 41ª, 61ª... A 1ª é tratada em `avaliar`, pelo captcha da entrada."""
    return numero_navegador > 1 and (numero_navegador - 1) % INTERVALO_CAPTCHA == 0


def ip_bloqueado(numero_ip: int) -> bool:
    return numero_ip > LIMITE_IP


def avaliar(
    numero_navegador: int, numero_ip: int, captcha_ok: bool, captcha_da_entrada: bool
) -> Situacao:
    """Decide a tentativa de número `numero_navegador` (no navegador) e `numero_ip` (no IP).

    `captcha_ok`: veio um captcha válido junto com esta tentativa.
    `captcha_da_entrada`: o navegador confirmou o captcha hoje, ao clicar em
    "Continuar". Só vale para a 1ª tentativa do dia; se valesse para as outras,
    um captcha liberaria o dia inteiro.

    O IP só serve para o bloqueio. Se pedisse captcha, os aparelhos do mesmo
    Wi-Fi somariam as jogadas, e ele apareceria antes da 21ª de cada um.
    """
    if ip_bloqueado(numero_ip):
        return Situacao.BLOQUEADA
    primeira = numero_navegador == 1
    if captcha_ok or (primeira and captcha_da_entrada):
        return Situacao.LIBERADA
    if primeira or exige_captcha(numero_navegador):
        return Situacao.EXIGE_CAPTCHA
    return Situacao.LIBERADA
