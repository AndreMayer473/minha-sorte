"""POST /api/tentativas — uma tentativa completa (CONTEXTO_CODIGO.md, seção 5).

Ordem: valida o apelido (formato e palavrões) → identifica navegador e IP → valida o captcha, se
veio → reserva a tentativa (limites, atômico) → sorteia (a segunda
etapa só existe se sair trio na primeira) → registra no histórico, se
for o caso (7.7) → responde (invariante 19).
"""

from datetime import datetime

from fastapi import APIRouter, Depends, Request
from fastapi.responses import JSONResponse
from pydantic import BaseModel, ConfigDict, Field

from src.config import Config
from src.models.dados.repositorio import ErroDeDados, Repositorio
from src.models.externos.captcha import ValidadorCaptcha
from src.models.regras import apelido as regra_apelido
from src.models.regras import dia, identificacao, limites
from src.models.regras.filtro_apelido import e_ofensivo
from src.models.regras.limites import Situacao
from src.models.regras.sorteio import sortear_tentativa
from src.views import respostas

from .dependencias import obter_agora, obter_captcha, obter_config, obter_repositorio

router = APIRouter()

COOKIE_NAVEGADOR = "ms_navegador"
_UM_ANO = 365 * 24 * 60 * 60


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


def _json(status: int, corpo: dict, cookie_novo: str | None = None) -> JSONResponse:
    resposta = JSONResponse(corpo, status_code=status, headers={"Cache-Control": "no-store"})
    if cookie_novo:
        resposta.set_cookie(
            COOKIE_NAVEGADOR,
            cookie_novo,
            max_age=_UM_ANO,
            httponly=True,  # o JavaScript da página não lê o cookie
            secure=True,  # só viaja em HTTPS (o navegador aceita http://localhost)
            samesite="lax",  # não vai em requisições disparadas por outros sites
        )
    return resposta


def _pedir_captcha(captcha: ValidadorCaptcha, cookie_novo: str | None) -> JSONResponse:
    corpo = respostas.resposta_erro(
        "captcha_necessario", modo_captcha=captcha.modo, chave_site_captcha=captcha.chave_site
    )
    return _json(403, corpo, cookie_novo)


@router.post("/api/tentativas")
def criar_tentativa(
    pedido: PedidoTentativa,
    request: Request,
    config: Config = Depends(obter_config),
    repositorio: Repositorio = Depends(obter_repositorio),
    captcha: ValidadorCaptcha = Depends(obter_captcha),
    agora: datetime = Depends(obter_agora),
) -> JSONResponse:
    apelido = regra_apelido.validar(pedido.apelido)
    if apelido is None:
        return _json(400, respostas.resposta_erro("apelido_invalido"))
    if e_ofensivo(apelido):
        return _json(400, respostas.resposta_erro("apelido_bloqueado"))

    chave_cookie, chave_ip = config.exigir_chaves()

    # Navegador: cookie assinado (invariante 10). Sem cookie, nasce um código novo.
    cookie_novo = None
    valor = request.cookies.get(COOKIE_NAVEGADOR)
    if valor:
        navegador = identificacao.verificar(valor, chave_cookie)
        if navegador is None:
            resposta = _json(400, respostas.resposta_erro("cookie_invalido"))
            resposta.delete_cookie(COOKIE_NAVEGADOR)
            return resposta
    else:
        navegador = identificacao.novo_codigo_navegador()
        cookie_novo = identificacao.assinar(navegador, chave_cookie)

    hoje = dia.dia_de(agora)
    expira_em = dia.proxima_meia_noite(agora)
    # O IP em texto não sai desta linha: daqui em diante só existe o HMAC.
    ip = identificacao.hash_do_ip(_ip_do_cliente(request), hoje, chave_ip)

    captcha_ok = False
    if pedido.token_captcha:
        captcha_ok = captcha.validar(pedido.token_captcha)
        if not captcha_ok:
            return _pedir_captcha(captcha, cookie_novo)

    reserva = repositorio.reservar_tentativa(hoje, navegador, ip, captcha_ok, expira_em)
    if reserva.situacao is Situacao.BLOQUEADA:
        return _json(429, respostas.resposta_erro("limite_diario"), cookie_novo)
    if reserva.situacao is Situacao.EXIGE_CAPTCHA:
        return _pedir_captcha(captcha, cookie_novo)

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
            return _json(503, respostas.resposta_erro("indisponivel"), cookie_novo)

    corpo = respostas.resposta_tentativa(apelido, tentativa, reserva.numero_navegador, guardado)
    return _json(200, corpo, cookie_novo)
