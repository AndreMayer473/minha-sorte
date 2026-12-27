"""Entrada do FastAPI.

A Vercel procura uma variável chamada `app` neste arquivo (src/main.py).

Não monte a pasta public/ com app.mount(): a Vercel a serve direto
(invariante 18). No PC, ferramentas/servidor_local.py monta só para testar.
"""

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from src.config import ErroDeConfiguracao
from src.controllers import apelido, historico, tentativas
from src.models.dados.repositorio import ErroDeDados
from src.models.externos.captcha import ErroDeCaptcha
from src.views.respostas import resposta_erro

# O FastAPI publica sozinho páginas que descrevem a API (/docs, /redoc e
# /openapi.json). Quem joga não precisa delas: desligadas.
app = FastAPI(title="Minha Sorte", docs_url=None, redoc_url=None, openapi_url=None)
app.include_router(apelido.router)
app.include_router(tentativas.router)
app.include_router(historico.router)


@app.exception_handler(ErroDeDados)
@app.exception_handler(ErroDeConfiguracao)
@app.exception_handler(ErroDeCaptcha)
async def _indisponivel(request: Request, erro: Exception) -> JSONResponse:
    # Invariante 14: falhou o armazenamento ou o captcha, ou falta
    # configuração, antes do sorteio → mensagem amigável e nada é sorteado. Falha ao gravar o
    # histórico depois do sorteio é tratada em controllers/tentativas.py.
    return JSONResponse(
        resposta_erro("indisponivel"), status_code=503, headers={"Cache-Control": "no-store"}
    )


@app.exception_handler(RequestValidationError)
async def _pedido_invalido(request: Request, erro: RequestValidationError) -> JSONResponse:
    # A resposta padrão do FastAPI repete o que a pessoa enviou. Com texto
    # malformado ela não vira JSON (erro 500), e um corpo enorme volta inteiro.
    return JSONResponse(
        resposta_erro("pedido_invalido"), status_code=422, headers={"Cache-Control": "no-store"}
    )
