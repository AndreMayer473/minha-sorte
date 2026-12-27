"""POST /api/apelido — confere o apelido ao clicar em "Continuar" (7.9).

Não joga, não conta tentativa e não usa o banco. Serve para a tela não mostrar
a máquina a quem precisa trocar o apelido. Quem garante a regra continua sendo
POST /api/tentativas, que confere de novo: esta rota dá para pular pelo F12.
"""

from fastapi import APIRouter
from fastapi.responses import JSONResponse
from pydantic import BaseModel, ConfigDict, Field

from src.models.regras import apelido as regra_apelido
from src.models.regras.filtro_apelido import e_ofensivo
from src.views import respostas

router = APIRouter()


class PedidoApelido(BaseModel):
    model_config = ConfigDict(extra="forbid")

    apelido: str = Field(max_length=200)


def conferir(texto: str) -> tuple[str | None, str | None]:
    """(apelido normalizado, None) se for aceito; (None, código do erro) se não."""
    apelido = regra_apelido.validar(texto)
    if apelido is None:
        return None, "apelido_invalido"
    if e_ofensivo(apelido):
        return None, "apelido_bloqueado"
    return apelido, None


@router.post("/api/apelido")
def conferir_apelido(pedido: PedidoApelido) -> JSONResponse:
    apelido, erro = conferir(pedido.apelido)
    corpo = respostas.resposta_erro(erro) if erro else {"apelido": apelido}
    return JSONResponse(
        corpo, status_code=400 if erro else 200, headers={"Cache-Control": "no-store"}
    )
