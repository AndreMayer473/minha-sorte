"""POST /api/apelido — a entrada: confere o apelido e o captcha em "Continuar" (7.8 e 7.9).

Não joga, não conta tentativa e não usa o banco. A tela só mostra a máquina
depois que esta rota aceita. Dá para pular pelo F12, mas não adianta:
POST /api/tentativas confere o apelido de novo e, sem a prova do captcha que
nasce aqui (cookie `ms_captcha`), a 1ª tentativa do dia não sai.
"""

from datetime import datetime

from fastapi import APIRouter, Depends, Request
from fastapi.responses import JSONResponse
from pydantic import BaseModel, ConfigDict, Field

from src.config import Config
from src.models.externos.captcha import ValidadorCaptcha
from src.models.regras import apelido as regra_apelido
from src.models.regras import dia, identificacao
from src.models.regras.filtro_apelido import e_ofensivo
from src.views import respostas

from .dependencias import obter_agora, obter_captcha, obter_config
from .navegador import (
    COOKIE_CAPTCHA,
    confirmou_captcha_hoje,
    identificar,
    pedir_captcha,
    recusar_cookie,
    responder,
)

router = APIRouter()


class PedidoApelido(BaseModel):
    model_config = ConfigDict(extra="forbid")

    apelido: str = Field(max_length=200)
    token_captcha: str | None = Field(default=None, max_length=4096)


def conferir(texto: str) -> tuple[str | None, str | None]:
    """(apelido normalizado, None) se for aceito; (None, código do erro) se não."""
    apelido = regra_apelido.validar(texto)
    if apelido is None:
        return None, "apelido_invalido"
    if e_ofensivo(apelido):
        return None, "apelido_bloqueado"
    return apelido, None


@router.post("/api/apelido")
def conferir_apelido(
    pedido: PedidoApelido,
    request: Request,
    config: Config = Depends(obter_config),
    captcha: ValidadorCaptcha = Depends(obter_captcha),
    agora: datetime = Depends(obter_agora),
) -> JSONResponse:
    apelido, erro = conferir(pedido.apelido)
    if erro:
        return responder(400, respostas.resposta_erro(erro))

    chave_cookie, _ = config.exigir_chaves()
    navegador, cookies = identificar(request, chave_cookie)
    if navegador is None:
        return recusar_cookie()

    # Uma confirmação por dia: quem recarrega a página ou troca o apelido não repete.
    hoje = dia.dia_de(agora)
    if not confirmou_captcha_hoje(request, navegador, hoje, chave_cookie):
        if not pedido.token_captcha or not captcha.validar(pedido.token_captcha):
            return pedir_captcha(captcha)
        cookies[COOKIE_CAPTCHA] = identificacao.provar_captcha(navegador, hoje, chave_cookie)

    return responder(200, {"apelido": apelido}, cookies)
