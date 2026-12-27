"""POST /api/tentativas — uma tentativa completa (CONTEXTO_CODIGO.md, seção 5).

Ordem: valida o apelido (formato e palavrões) → identifica navegador e IP →
valida o captcha, se veio → reserva a tentativa (limites, atômico) → sorteia (a
segunda etapa só existe se sair trio na primeira) → registra no histórico, se
for o caso (7.7) → responde (invariante 19).
"""

from datetime import datetime

from fastapi import APIRouter, Depends, Request
from fastapi.responses import JSONResponse
from pydantic import BaseModel, ConfigDict, Field

from src.config import Config
from src.models.dados.repositorio import ErroDeDados, Repositorio
from src.models.externos.captcha import ValidadorCaptcha
from src.models.regras import dia, identificacao, limites
from src.models.regras.limites import Situacao
from src.models.regras.sorteio import sortear_tentativa
from src.views import respostas

from .apelido import conferir
from .dependencias import obter_agora, obter_captcha, obter_config, obter_repositorio
from .navegador import (
    COOKIE_CAPTCHA,
    confirmou_captcha_hoje,
    identificar,
    pedir_captcha,
    recusar_cookie,
    responder,
)

router = APIRouter()


class PedidoTentativa(BaseModel):
    # extra="forbid": campo a mais (resultado, categoria, símbolos...) é
    # recusado com erro 422 (invariante 24).
    model_config = ConfigDict(extra="forbid")

    apelido: str = Field(max_length=200)
    token_captcha: str | None = Field(default=None, max_length=4096)


def _ip_do_cliente(request: Request) -> str:
    # Na Vercel, x-vercel-forwarded-for é o cabeçalho que um proxy no meio
    # não consegue trocar. Fora dela (no PC), vale o endereço da conexão.
    cabecalho = request.headers.get("x-vercel-forwarded-for") or request.headers.get(
        "x-forwarded-for"
    )
    if cabecalho:
        return cabecalho.split(",")[0].strip()
    return request.client.host if request.client else "desconhecido"


@router.post("/api/tentativas")
def criar_tentativa(
    pedido: PedidoTentativa,
    request: Request,
    config: Config = Depends(obter_config),
    repositorio: Repositorio = Depends(obter_repositorio),
    captcha: ValidadorCaptcha = Depends(obter_captcha),
    agora: datetime = Depends(obter_agora),
) -> JSONResponse:
    apelido, erro = conferir(pedido.apelido)
    if erro:
        return responder(400, respostas.resposta_erro(erro))

    chave_cookie, chave_ip = config.exigir_chaves()

    # Navegador: cookie assinado (invariante 10).
    navegador, cookies = identificar(request, chave_cookie)
    if navegador is None:
        return recusar_cookie()

    hoje = dia.dia_de(agora)
    expira_em = dia.proxima_meia_noite(agora)
    # O IP em texto não sai desta linha: daqui em diante só existe o HMAC.
    ip = identificacao.hash_do_ip(_ip_do_cliente(request), hoje, chave_ip)

    captcha_ok = False
    if pedido.token_captcha:
        captcha_ok = captcha.validar(pedido.token_captcha)
        if not captcha_ok:
            return pedir_captcha(captcha, cookies)
        # Quem confirma aqui (jogava na virada do dia) não confirma de novo na entrada.
        cookies[COOKIE_CAPTCHA] = identificacao.provar_captcha(navegador, hoje, chave_cookie)
    captcha_da_entrada = confirmou_captcha_hoje(request, navegador, hoje, chave_cookie)

    reserva = repositorio.reservar_tentativa(
        hoje, navegador, ip, captcha_ok, captcha_da_entrada, expira_em
    )
    if reserva.situacao is Situacao.BLOQUEADA:
        return responder(429, respostas.resposta_erro("limite_diario"), cookies)
    if reserva.situacao is Situacao.EXIGE_CAPTCHA:
        return pedir_captcha(captcha, cookies)

    tentativa = sortear_tentativa()

    guardado = None
    if limites.aparece_no_historico(reserva.numero_navegador):
        guardado = respostas.item_para_guardar(apelido, tentativa, agora)
        try:
            repositorio.registrar_no_historico(hoje, guardado, expira_em)
        except ErroDeDados:
            # A tentativa já foi contada: o resultado não é mostrado (o texto de
            # "indisponível" não afirma que nada foi contado) e o cookie novo vai
            # junto, para o próximo clique não virar outro navegador.
            return responder(503, respostas.resposta_erro("indisponivel"), cookies)

    corpo = respostas.resposta_tentativa(apelido, tentativa, reserva.numero_navegador, guardado)
    return responder(200, corpo, cookies)
