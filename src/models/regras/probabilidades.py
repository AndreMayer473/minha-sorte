"""Chances exibidas ao usuário: a única fonte desses números (invariante 17).

Cada chance guarda a fração exata e os dois textos que a tela mostra. Os textos
foram escritos pelo usuário (CONTEXTO_CODIGO.md, 7.4) e por isso ficam
literais aqui, em vez de serem gerados por uma fórmula de arredondamento. Os
testes (tests/test_regras.py) conferem que cada texto bate com a fração, e
que cada fração bate com a contagem de todas as tentativas possíveis.
"""

from dataclasses import dataclass
from fractions import Fraction
from types import MappingProxyType

from .classificacao import Resultado
from .simbolos import ROLOS_POR_JOGADA, SIMBOLOS_POR_ETAPA


@dataclass(frozen=True)
class Chance:
    fracao: Fraction
    percentual: str  # como aparece na tela, ex.: "0,09%"
    aproximacao: str  # ex.: "1 a cada 1.125" ou "cerca de 1 a cada 281"


@dataclass(frozen=True)
class ChancesDoResultado:
    total: Chance  # chance da tentativa inteira (tela de resultado)
    etapa1: Chance  # detalhe "Primeira etapa"
    etapa2: Chance | None  # detalhe "Segunda etapa"; None se ela não foi jogada


COMBINACOES_POR_ETAPA = MappingProxyType(
    {etapa: len(simbolos) ** ROLOS_POR_JOGADA for etapa, simbolos in SIMBOLOS_POR_ETAPA.items()}
)

CHANCE_TRIO_NA_PRIMEIRA = Chance(Fraction(1, 9), "11,1%", "1 a cada 9")
_SEM_TRIO_NA_PRIMEIRA = Chance(Fraction(8, 9), "88,9%", "8 a cada 9")
# Qualquer trio na segunda: a chance de ganhar mostrada a quem não o formou.
CHANCE_TRIO_NA_SEGUNDA = Chance(Fraction(1, 25), "4%", "1 a cada 25")
_MESMO_TRIO_NA_SEGUNDA = Chance(Fraction(1, 125), "0,8%", "1 a cada 125")
_OUTRO_TRIO_NA_SEGUNDA = Chance(Fraction(4, 125), "3,2%", "cerca de 1 a cada 31")
_SEM_TRIO_NA_SEGUNDA = Chance(Fraction(24, 25), "96%", "24 a cada 25")

CHANCES = MappingProxyType(
    {
        Resultado.SORTE_RARISSIMA: ChancesDoResultado(
            Chance(Fraction(1, 1125), "0,09%", "1 a cada 1.125"),
            CHANCE_TRIO_NA_PRIMEIRA,
            _MESMO_TRIO_NA_SEGUNDA,
        ),
        Resultado.MUITA_SORTE: ChancesDoResultado(
            Chance(Fraction(4, 1125), "0,36%", "cerca de 1 a cada 281"),
            CHANCE_TRIO_NA_PRIMEIRA,
            _OUTRO_TRIO_NA_SEGUNDA,
        ),
        Resultado.COM_SORTE: ChancesDoResultado(
            Chance(Fraction(8, 75), "10,7%", "cerca de 1 a cada 9"),
            CHANCE_TRIO_NA_PRIMEIRA,
            _SEM_TRIO_NA_SEGUNDA,
        ),
        # A tentativa acaba na primeira etapa: a chance total é a dela.
        Resultado.SEM_SORTE: ChancesDoResultado(
            _SEM_TRIO_NA_PRIMEIRA,
            _SEM_TRIO_NA_PRIMEIRA,
            None,
        ),
    }
)
