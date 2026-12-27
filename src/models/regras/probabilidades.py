"""Chances exibidas ao usuário: a única fonte desses números (invariante 17).

Cada chance guarda a fração exata e os dois textos que a tela mostra. Os textos
ficam literais (CONTEXTO_CODIGO.md, 7.4), em vez de serem gerados por uma
fórmula de arredondamento. Os testes (tests/test_regras.py) conferem que cada
texto bate com a fração, e que cada fração bate com a contagem de todas as
tentativas possíveis.
"""

from dataclasses import dataclass
from fractions import Fraction
from types import MappingProxyType

from .classificacao import Resultado


@dataclass(frozen=True)
class Chance:
    fracao: Fraction
    percentual: str  # como aparece na tela, ex.: "0,09%"
    aproximacao: str  # ex.: "1 a cada 1.125" ou "cerca de 1 a cada 281"


CHANCE_TRIO_NA_PRIMEIRA = Chance(Fraction(1, 9), "11,1%", "1 a cada 9")

CHANCE_TRIO_NA_SEGUNDA = Chance(Fraction(1, 25), "4%", "1 a cada 25")  # qualquer trio
CHANCE_MESMO_TRIO_NA_SEGUNDA = Chance(Fraction(1, 125), "0,8%", "1 a cada 125")
CHANCE_OUTRO_TRIO_NA_SEGUNDA = Chance(Fraction(4, 125), "3,2%", "cerca de 1 a cada 31")

# A chance mostrada junto com cada resultado: a da tentativa inteira. Quem não
# formou trio vê a chance de ganhar, nunca a de perder (7.5).
CHANCE_DO_RESULTADO = MappingProxyType(
    {
        Resultado.SORTE_RARISSIMA: Chance(Fraction(1, 1125), "0,09%", "1 a cada 1.125"),
        Resultado.MUITA_SORTE: Chance(Fraction(4, 1125), "0,36%", "cerca de 1 a cada 281"),
        Resultado.COM_SORTE: Chance(Fraction(8, 75), "10,7%", "cerca de 1 a cada 9"),
        Resultado.SEM_SORTE: CHANCE_TRIO_NA_PRIMEIRA,
    }
)
