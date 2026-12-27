"""Símbolos de cada etapa e os tipos de uma tentativa (CONTEXTO_CODIGO.md, 7.1 e 7.2).

Os identificadores são em ASCII, sem acento, porque viajam no JSON da API e
viram nomes de arquivo (public/img/simbolos/<id>.svg). O nome com acento e o
plural são o que aparece para o usuário.
"""

from dataclasses import dataclass
from types import MappingProxyType

TUCANO = "tucano"
GUARANA = "guarana"
ONCA = "onca"
ARARA = "arara"
TREVO = "trevo"

ROLOS_POR_JOGADA = 3

# MappingProxyType deixa o dicionário só de leitura: nenhum código consegue
# acrescentar ou tirar símbolo de uma etapa em tempo de execução (invariante 3).
SIMBOLOS_POR_ETAPA = MappingProxyType(
    {
        1: (TUCANO, GUARANA, ONCA),
        2: (TUCANO, GUARANA, ONCA, ARARA, TREVO),
    }
)

# Rótulo do símbolo na máquina, sozinho: com maiúscula. Dentro de frase usa-se PLURAIS.
NOMES = MappingProxyType(
    {TUCANO: "Tucano", GUARANA: "Guaraná", ONCA: "Onça", ARARA: "Arara", TREVO: "Trevo"}
)

PLURAIS = MappingProxyType(
    {TUCANO: "tucanos", GUARANA: "guaranás", ONCA: "onças", ARARA: "araras", TREVO: "trevos"}
)

# Uma jogada é o resultado dos 3 rolos de uma etapa, da esquerda para a direita.
Jogada = tuple[str, str, str]


def trio(jogada: Jogada) -> str | None:
    """O símbolo do trio, se os 3 rolos forem iguais; senão None.

    Dois símbolos iguais não têm tratamento especial (7.1).
    """
    primeiro, segundo, terceiro = jogada
    return primeiro if primeiro == segundo == terceiro else None


@dataclass(frozen=True)
class Tentativa:
    """As jogadas de uma tentativa. `frozen=True`: depois de criada, não muda.

    `etapa2` é None quando não saiu trio na primeira: a segunda não é jogada.
    """

    etapa1: Jogada
    etapa2: Jogada | None = None

    def __post_init__(self) -> None:
        # Recusa jogada com número errado de rolos ou símbolo que não existe na
        # etapa: assim nenhuma tentativa impossível chega à classificação.
        self._conferir(1, self.etapa1)
        if (trio(self.etapa1) is not None) != (self.etapa2 is not None):
            raise ValueError("a segunda etapa existe só quando sai trio na primeira")
        if self.etapa2 is not None:
            self._conferir(2, self.etapa2)

    @staticmethod
    def _conferir(etapa: int, jogada: Jogada) -> None:
        permitidos = SIMBOLOS_POR_ETAPA[etapa]
        if len(jogada) != ROLOS_POR_JOGADA or any(s not in permitidos for s in jogada):
            raise ValueError(f"jogada inválida na etapa {etapa}: {jogada!r}")
