"""Formato do JSON que a API devolve (CONTEXTO_CODIGO.md, seção 5).

Nada aqui expõe IP, código do navegador ou outro identificador (invariante 20).
"""

from datetime import datetime

from src.models.regras.classificacao import classificar
from src.models.regras.simbolos import NOMES, SIMBOLOS_POR_ETAPA, Tentativa

from .textos import (
    AVISO_LIMITE,
    MENSAGENS_DE_ERRO,
    frase_historico,
    linhas_detalhe,
    linhas_passagem,
    linhas_resultado,
)


def _simbolos(ids: tuple[str, ...]) -> list[dict]:
    return [{"id": s, "nome": NOMES[s]} for s in ids]


def item_para_guardar(apelido: str, tentativa: Tentativa, momento: datetime) -> dict:
    """O que vai para o histórico no armazenamento: dados, não frases.

    A frase é montada na leitura, para que os textos tenham uma fonte só.
    """
    return {
        "apelido": apelido,
        "etapa1": list(tentativa.etapa1),
        "etapa2": list(tentativa.etapa2) if tentativa.etapa2 else None,
        "momento": momento.timestamp(),
    }


def item_do_historico(guardado: dict) -> dict | None:
    """O item como a tela recebe; None se o guardado estiver inválido."""
    try:
        etapa2 = guardado["etapa2"]
        tentativa = Tentativa(tuple(guardado["etapa1"]), tuple(etapa2) if etapa2 else None)
        apelido = str(guardado["apelido"])
        momento = float(guardado["momento"])
    except (KeyError, TypeError, ValueError):
        return None
    return {
        "frase": frase_historico(apelido, tentativa),
        "resultado": classificar(tentativa).value,
        "momento": momento,
    }


def resposta_tentativa(
    apelido: str, tentativa: Tentativa, numero: int, guardado: dict | None
) -> dict:
    resultado = classificar(tentativa)
    passagem = linhas_passagem(apelido, tentativa)
    return {
        "numero_tentativa": numero,
        "etapa1": _simbolos(tentativa.etapa1),
        # null: não saiu trio na primeira, então a segunda não foi jogada.
        "etapa2": _simbolos(tentativa.etapa2) if tentativa.etapa2 else None,
        # Todos os símbolos de cada etapa, para o giro passar por todos e não
        # antecipar o resultado (CONTEXTO_DESIGN.md, 4.2).
        "simbolos_da_etapa1": _simbolos(SIMBOLOS_POR_ETAPA[1]),
        "simbolos_da_etapa2": _simbolos(SIMBOLOS_POR_ETAPA[2]),
        "resultado": resultado.value,
        "categoria": resultado.categoria.value,
        "textos": {
            "passagem": list(passagem) if passagem else None,
            "resultado": list(linhas_resultado(apelido, tentativa)),
            "detalhe": list(linhas_detalhe(resultado)),
            "aviso_limite": list(AVISO_LIMITE),
        },
        # null: só a primeira tentativa do dia vai para o histórico (7.7).
        "item_historico": item_do_historico(guardado) if guardado else None,
    }


def resposta_historico(guardados: list[dict], agora: datetime) -> dict:
    itens = [i for i in (item_do_historico(g) for g in guardados) if i is not None]
    return {"agora": agora.timestamp(), "itens": itens}


def resposta_erro(codigo: str, **extra) -> dict:
    return {"erro": codigo, "mensagem": MENSAGENS_DE_ERRO[codigo], **extra}
