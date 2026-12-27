"""GET /api/historico — as últimas 20 tentativas do dia (7.7).

A resposta fica 10 s no cache da CDN da Vercel (s-maxage): todos os visitantes
juntos fazem no máximo uma leitura no Redis a cada 10 s, o que cabe nos 500
mil comandos por mês do plano gratuito. max-age=0: o navegador não guarda.

A CDN guarda uma cópia para cada endereço completo: ?x=1, ?x=2... passariam
todos pelo cache. E pedido com o cabeçalho Authorization nunca usa o cache. A
tela não envia nenhum dos dois: são recusados sem ler o Redis.
"""

from datetime import datetime

from fastapi import APIRouter, Depends, Request
from fastapi.responses import JSONResponse

from src.models.dados.repositorio import Repositorio
from src.models.regras import dia
from src.views import respostas

from .dependencias import obter_agora, obter_repositorio

router = APIRouter()

CACHE_HISTORICO = "public, max-age=0, s-maxage=10"


@router.get("/api/historico")
def ler_historico(
    request: Request,
    repositorio: Repositorio = Depends(obter_repositorio),
    agora: datetime = Depends(obter_agora),
) -> JSONResponse:
    if request.url.query or "authorization" in request.headers:
        return JSONResponse(
            respostas.resposta_erro("pedido_invalido"),
            status_code=400,
            headers={"Cache-Control": "no-store"},
        )
    guardados = repositorio.ler_historico(dia.dia_de(agora))
    corpo = respostas.resposta_historico(guardados, agora)
    return JSONResponse(corpo, headers={"Cache-Control": CACHE_HISTORICO})
