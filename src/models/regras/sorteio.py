"""Sorteio das jogadas (invariantes 1 a 4 e 19 do CONTEXTO_CODIGO.md).

Por que `secrets` e não `random`: o `random` usa um gerador previsível (quem
observa saídas suficientes consegue calcular as próximas). O `secrets` usa o
gerador criptográfico do sistema operacional, feito para não ser previsto.

Cada rolo é uma chamada separada de `secrets.choice` sobre a lista exata da
etapa: nenhum rolo olha os outros e nada é sorteado de novo. A primeira etapa
só decide se a segunda acontece; nunca o que sai nela. Não existe parâmetro para influenciar o resultado.
"""

import secrets

from .simbolos import SIMBOLOS_POR_ETAPA, Jogada, Tentativa, trio


def sortear_jogada(etapa: int) -> Jogada:
    """Sorteia os 3 rolos de uma etapa, cada um de forma independente (invariantes 1 e 2)."""
    simbolos = SIMBOLOS_POR_ETAPA[etapa]
    return (secrets.choice(simbolos), secrets.choice(simbolos), secrets.choice(simbolos))


def sortear_tentativa() -> Tentativa:
    """Uma jogada na primeira etapa e, só se sair trio, uma na segunda.

    Tudo é sorteado de uma vez, antes de qualquer resposta (invariante 19).
    """
    etapa1 = sortear_jogada(1)
    etapa2 = sortear_jogada(2) if trio(etapa1) else None
    return Tentativa(etapa1, etapa2)
