"""Classificação de uma tentativa (CONTEXTO_CODIGO.md, 7.3).

São 4 resultados, um por categoria. Sem trio na primeira etapa, a tentativa
acaba ali: não existe trio só na segunda.
"""

from enum import Enum

from .simbolos import Tentativa, trio


class Categoria(Enum):
    """O nome que o usuário vê, sem as aspas."""

    SORTE_RARISSIMA = "sorte raríssima"
    MUITA_SORTE = "muita sorte"
    COM_SORTE = "com sorte"
    SEM_SORTE = "sem sorte"


class Resultado(Enum):
    """O que aconteceu na tentativa. O valor é o identificador usado no código."""

    SORTE_RARISSIMA = "sorte_rarissima"
    MUITA_SORTE = "muita_sorte"
    COM_SORTE = "com_sorte"
    SEM_SORTE = "sem_sorte"

    @property
    def categoria(self) -> Categoria:
        return _CATEGORIA_DO_RESULTADO[self]


_CATEGORIA_DO_RESULTADO = {
    Resultado.SORTE_RARISSIMA: Categoria.SORTE_RARISSIMA,
    Resultado.MUITA_SORTE: Categoria.MUITA_SORTE,
    Resultado.COM_SORTE: Categoria.COM_SORTE,
    Resultado.SEM_SORTE: Categoria.SEM_SORTE,
}


def classificar(tentativa: Tentativa) -> Resultado:
    trio1 = trio(tentativa.etapa1)
    if trio1 and tentativa.etapa2:
        trio2 = trio(tentativa.etapa2)
        if trio2 is None:
            return Resultado.COM_SORTE
        return Resultado.SORTE_RARISSIMA if trio1 == trio2 else Resultado.MUITA_SORTE
    return Resultado.SEM_SORTE
