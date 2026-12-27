"""Os cookies do navegador e as respostas que os levam (invariantes 10 e 11).

Usado pelas duas rotas que falam com quem joga: POST /api/apelido (o captcha da
entrada) e POST /api/tentativas. São dois cookies, e a tela não lê nenhum:

- `ms_navegador`: o código do navegador, assinado; serve para contar;
- `ms_captcha`: a prova de que esse navegador confirmou o captcha hoje.
"""

from datetime import date

from fastapi import Request
from fastapi.responses import JSONResponse

from src.models.externos.captcha import ValidadorCaptcha
from src.models.regras import identificacao
from src.views import respostas

COOKIE_NAVEGADOR = "ms_navegador"
COOKIE_CAPTCHA = "ms_captcha"

_UM_DIA = 24 * 60 * 60
# A prova do captcha vale pela data que está dentro dela, não por este prazo.
_DURACAO = {COOKIE_NAVEGADOR: 365 * _UM_DIA, COOKIE_CAPTCHA: _UM_DIA}


def identificar(request: Request, chave: bytes) -> tuple[str | None, dict[str, str]]:
    """(código do navegador, cookies que a resposta deve criar).

    Sem cookie, nasce um código novo. Com o cookie alterado, o código é None.
    """
    valor = request.cookies.get(COOKIE_NAVEGADOR)
    if valor:
        return identificacao.verificar(valor, chave), {}
    codigo = identificacao.novo_codigo_navegador()
    return codigo, {COOKIE_NAVEGADOR: identificacao.assinar(codigo, chave)}


def confirmou_captcha_hoje(request: Request, codigo: str, hoje: date, chave: bytes) -> bool:
    prova = request.cookies.get(COOKIE_CAPTCHA, "")
    return identificacao.captcha_provado(prova, codigo, hoje, chave)


def responder(status: int, corpo: dict, cookies: dict[str, str] | None = None) -> JSONResponse:
    resposta = JSONResponse(corpo, status_code=status, headers={"Cache-Control": "no-store"})
    for nome, valor in (cookies or {}).items():
        resposta.set_cookie(
            nome,
            valor,
            max_age=_DURACAO[nome],
            httponly=True,  # o JavaScript da página não lê o cookie
            secure=True,  # só viaja em HTTPS (o navegador aceita http://localhost)
            samesite="lax",  # não vai em requisições disparadas por outros sites
        )
    return resposta


def recusar_cookie() -> JSONResponse:
    resposta = responder(400, respostas.resposta_erro("cookie_invalido"))
    resposta.delete_cookie(COOKIE_NAVEGADOR)
    return resposta


def pedir_captcha(
    captcha: ValidadorCaptcha, cookies: dict[str, str] | None = None
) -> JSONResponse:
    corpo = respostas.resposta_erro(
        "captcha_necessario", modo_captcha=captcha.modo, chave_site_captcha=captcha.chave_site
    )
    return responder(403, corpo, cookies)
