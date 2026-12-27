"""Repositório no Upstash Redis (plano gratuito), usado no site de verdade.

A biblioteca `upstash-redis` fala com o Redis por HTTP, sem conexão aberta: é
a recomendada pela documentação para funções da Vercel.

Atomicidade (invariante 8): conferir o limite e somar 1 acontece num script
Lua. O Redis executa um script inteiro sem intercalar outro comando, então
dois cliques simultâneos não leem a mesma contagem. O histórico usa MULTI
(transação: os comandos rodam juntos).
"""

import json
from datetime import date, datetime

import httpx
from upstash_redis import Redis

from src.models.regras import limites
from src.models.regras.limites import Situacao

from .repositorio import ErroDeDados, Reserva, chave_historico, chave_ip, chave_navegador

# Quanto esperar pelo Redis antes de responder "indisponível".
TEMPO_LIMITE_S = 5.0

# Espelho de limites.avaliar (src/models/regras/limites.py). Mudou lá, muda aqui.
_SCRIPT_RESERVA = """
local nav = tonumber(redis.call('GET', KEYS[1]) or '0') + 1
local ip = tonumber(redis.call('GET', KEYS[2]) or '0') + 1
local limite_ip = tonumber(ARGV[1])
local intervalo = tonumber(ARGV[2])
local captcha_ok = ARGV[3] == '1'
local captcha_da_entrada = ARGV[4] == '1'
local expira = tonumber(ARGV[5])
local primeira = nav == 1
local function exige(n) return n > 1 and (n - 1) % intervalo == 0 end
if ip > limite_ip then return {'bloqueada', nav} end
if not (captcha_ok or (primeira and captcha_da_entrada))
  and (primeira or exige(nav) or exige(ip)) then return {'exige_captcha', nav} end
redis.call('SET', KEYS[1], nav)
redis.call('EXPIREAT', KEYS[1], expira)
redis.call('SET', KEYS[2], ip)
redis.call('EXPIREAT', KEYS[2], expira)
return {'liberada', nav}
"""


class RepositorioUpstash:
    def __init__(self, url: str, token: str, tempo_limite_s: float = TEMPO_LIMITE_S) -> None:
        # rest_retries=0: se a resposta se perder, a biblioteca reenviaria o
        # script, e a tentativa seria contada duas vezes.
        self._redis = Redis(url=url, token=token, rest_retries=0, allow_telemetry=False)
        # A biblioteca cria o cliente HTTP sem tempo limite e não tem opção
        # para isso: ajusta-se o cliente interno. Ao atualizar upstash-redis,
        # tests/test_upstash.py avisa se este caminho mudou.
        self._redis._http._client.timeout = httpx.Timeout(tempo_limite_s)

    def reservar_tentativa(
        self,
        dia: date,
        navegador: str,
        ip: str,
        captcha_ok: bool,
        captcha_da_entrada: bool,
        expira_em: datetime,
    ) -> Reserva:
        try:
            situacao, numero_nav = self._redis.eval(
                _SCRIPT_RESERVA,
                keys=[chave_navegador(dia, navegador), chave_ip(dia, ip)],
                args=[
                    str(limites.LIMITE_IP),
                    str(limites.INTERVALO_CAPTCHA),
                    "1" if captcha_ok else "0",
                    "1" if captcha_da_entrada else "0",
                    str(int(expira_em.timestamp())),
                ],
            )
            return Reserva(Situacao(situacao), int(numero_nav))
        except Exception as erro:  # rede, autenticação, resposta inesperada
            raise ErroDeDados("falha ao reservar a tentativa") from erro

    def registrar_no_historico(self, dia: date, item: dict, expira_em: datetime) -> None:
        chave = chave_historico(dia)
        try:
            transacao = self._redis.multi()
            transacao.lpush(chave, json.dumps(item, ensure_ascii=False))
            transacao.ltrim(chave, 0, limites.TAMANHO_HISTORICO - 1)
            transacao.expireat(chave, int(expira_em.timestamp()))
            transacao.exec()
        except Exception as erro:
            raise ErroDeDados("falha ao registrar no histórico") from erro

    def ler_historico(self, dia: date) -> list[dict]:
        try:
            brutos = self._redis.lrange(chave_historico(dia), 0, limites.TAMANHO_HISTORICO - 1)
        except Exception as erro:
            raise ErroDeDados("falha ao ler o histórico") from erro
        itens = []
        for bruto in brutos:
            try:
                itens.append(json.loads(bruto))
            except (TypeError, ValueError):
                continue  # item corrompido não derruba o histórico inteiro
        return itens
