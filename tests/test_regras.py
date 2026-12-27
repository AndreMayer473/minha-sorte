"""Testes das regras do jogo: sorteio, classificação e probabilidades, sem rede."""

import ast
import re
import sys
from collections import Counter
from decimal import ROUND_HALF_UP, Decimal
from fractions import Fraction
from itertools import product
from pathlib import Path

import pytest

from src.models.regras import sorteio
from src.models.regras.classificacao import Categoria, Resultado, classificar
from src.models.regras.probabilidades import (
    CHANCE_DO_RESULTADO,
    CHANCE_MESMO_TRIO_NA_SEGUNDA,
    CHANCE_OUTRO_TRIO_NA_SEGUNDA,
    CHANCE_TRIO_NA_PRIMEIRA,
    CHANCE_TRIO_NA_SEGUNDA,
    Chance,
)
from src.models.regras.simbolos import SIMBOLOS_POR_ETAPA, Tentativa, trio

# Em cada 27 x 125 = 3.375 tentativas. Sem trio na primeira etapa a tentativa
# acaba ali, então cada uma dessas jogadas vale por 125.
TOTAL = 3375
CONTAGEM_ESPERADA = {
    Resultado.SORTE_RARISSIMA: 3,
    Resultado.MUITA_SORTE: 12,
    Resultado.COM_SORTE: 360,
    Resultado.SEM_SORTE: 3000,
}


def todas_as_tentativas():
    """As 399 tentativas possíveis, com o peso de cada uma em 3.375."""
    jogadas2 = list(product(SIMBOLOS_POR_ETAPA[2], repeat=3))
    for etapa1 in product(SIMBOLOS_POR_ETAPA[1], repeat=3):
        if trio(etapa1):
            for etapa2 in jogadas2:
                yield Tentativa(etapa1, etapa2), 1
        else:
            yield Tentativa(etapa1), len(jogadas2)


# --- Todas as tentativas possíveis -----------------------------------------


def test_total_de_resultados_possiveis():
    assert len(SIMBOLOS_POR_ETAPA[1]) ** 3 == 27
    assert len(SIMBOLOS_POR_ETAPA[2]) ** 3 == 125
    assert sum(1 for _ in todas_as_tentativas()) == 24 + 3 * 125
    assert sum(peso for _, peso in todas_as_tentativas()) == TOTAL


def test_contagem_de_cada_resultado():
    contagem = Counter()
    for tentativa, peso in todas_as_tentativas():
        contagem[classificar(tentativa)] += peso
    assert contagem == CONTAGEM_ESPERADA


def test_um_resultado_para_cada_categoria():
    assert [r.categoria for r in Resultado] == list(Categoria)


@pytest.mark.parametrize(
    ("etapa1", "etapa2", "esperado"),
    [
        (("tucano",) * 3, ("tucano",) * 3, Resultado.SORTE_RARISSIMA),
        (("guarana",) * 3, ("arara",) * 3, Resultado.MUITA_SORTE),
        (("onca",) * 3, ("guarana",) * 3, Resultado.MUITA_SORTE),
        (("guarana",) * 3, ("tucano", "onca", "trevo"), Resultado.COM_SORTE),
        (("guarana",) * 3, ("arara", "arara", "trevo"), Resultado.COM_SORTE),
        (("tucano", "guarana", "onca"), None, Resultado.SEM_SORTE),
        (("tucano", "tucano", "onca"), None, Resultado.SEM_SORTE),  # par não é trio
    ],
)
def test_classificacao_de_casos_conhecidos(etapa1, etapa2, esperado):
    assert classificar(Tentativa(etapa1, etapa2)) is esperado


# --- Os números exibidos batem com as contagens ----------------------------


def test_fracao_de_cada_resultado_bate_com_a_contagem():
    esperadas = {r: Fraction(casos, TOTAL) for r, casos in CONTAGEM_ESPERADA.items()}
    # Quem não formou trio vê a chance de ganhar, e não a de perder.
    esperadas[Resultado.SEM_SORTE] = 1 - esperadas[Resultado.SEM_SORTE]
    assert {r: c.fracao for r, c in CHANCE_DO_RESULTADO.items()} == esperadas


def test_chances_das_etapas_multiplicadas_dao_a_chance_total():
    # Como as etapas são independentes (invariante 1), a chance da tentativa é
    # o produto das chances de cada etapa.
    trio_na_1 = CHANCE_TRIO_NA_PRIMEIRA.fracao
    for resultado, chance_na_2 in {
        Resultado.SORTE_RARISSIMA: CHANCE_MESMO_TRIO_NA_SEGUNDA.fracao,
        Resultado.MUITA_SORTE: CHANCE_OUTRO_TRIO_NA_SEGUNDA.fracao,
        Resultado.COM_SORTE: 1 - CHANCE_TRIO_NA_SEGUNDA.fracao,
    }.items():
        assert trio_na_1 * chance_na_2 == CHANCE_DO_RESULTADO[resultado].fracao


def test_chances_de_cada_etapa_batem_com_a_contagem_da_etapa():
    jogadas1 = list(product(SIMBOLOS_POR_ETAPA[1], repeat=3))
    jogadas2 = list(product(SIMBOLOS_POR_ETAPA[2], repeat=3))
    trios1 = sum(1 for j in jogadas1 if len(set(j)) == 1)
    trios2 = sum(1 for j in jogadas2 if len(set(j)) == 1)

    assert CHANCE_TRIO_NA_PRIMEIRA.fracao == Fraction(trios1, len(jogadas1))
    assert CHANCE_TRIO_NA_SEGUNDA.fracao == Fraction(trios2, len(jogadas2))
    # Dos trios da segunda, só um repete o da primeira.
    assert CHANCE_MESMO_TRIO_NA_SEGUNDA.fracao == Fraction(1, len(jogadas2))
    assert CHANCE_OUTRO_TRIO_NA_SEGUNDA.fracao == Fraction(trios2 - 1, len(jogadas2))


CHANCES_EXIBIDAS: list[Chance] = [
    *CHANCE_DO_RESULTADO.values(),  # a de "sem sorte" é a do trio na primeira
    CHANCE_TRIO_NA_SEGUNDA,
    CHANCE_MESMO_TRIO_NA_SEGUNDA,
    CHANCE_OUTRO_TRIO_NA_SEGUNDA,
]


@pytest.mark.parametrize("chance", CHANCES_EXIBIDAS, ids=lambda c: c.percentual)
def test_percentual_exibido_e_a_fracao_arredondada(chance):
    texto = chance.percentual
    assert re.fullmatch(r"\d+(,\d+)?%", texto), texto
    casas = len(texto.split(",")[1]) - 1 if "," in texto else 0
    exibido = Decimal(texto.rstrip("%").replace(",", "."))
    exato = Decimal(chance.fracao.numerator * 100) / Decimal(chance.fracao.denominator)
    assert exato.quantize(Decimal(1).scaleb(-casas), rounding=ROUND_HALF_UP) == exibido


@pytest.mark.parametrize("chance", CHANCES_EXIBIDAS, ids=lambda c: c.aproximacao)
def test_aproximacao_exibida_e_coerente_com_a_fracao(chance):
    m = re.fullmatch(r"(cerca de )?(\d+) a cada (\d{1,3}(?:\.\d{3})*)", chance.aproximacao)
    assert m, chance.aproximacao
    aproximada = Fraction(int(m.group(2)), int(m.group(3).replace(".", "")))
    if aproximada == chance.fracao:
        assert m.group(1) is None, "valor exato não leva 'cerca de'"
    else:
        assert m.group(1) == "cerca de ", "valor aproximado precisa de 'cerca de'"
        assert abs(aproximada - chance.fracao) / chance.fracao < Fraction(5, 100)


# --- Cada etapa sorteia só os símbolos permitidos --------------------------


@pytest.mark.parametrize("etapa", [1, 2])
def test_sorteio_usa_apenas_os_simbolos_da_etapa(etapa):
    vistos = Counter()
    for _ in range(2000):
        jogada = sorteio.sortear_jogada(etapa)
        assert len(jogada) == 3
        vistos.update(jogada)
    # Todos os símbolos permitidos aparecem e nenhum outro.
    assert set(vistos) == set(SIMBOLOS_POR_ETAPA[etapa])


def test_tentativa_sorteada_e_valida():
    for _ in range(500):
        tentativa = sorteio.sortear_tentativa()
        assert set(tentativa.etapa1) <= set(SIMBOLOS_POR_ETAPA[1])
        # A segunda etapa existe se, e só se, saiu trio na primeira.
        assert (tentativa.etapa2 is not None) == (trio(tentativa.etapa1) is not None)
        assert set(tentativa.etapa2 or ()) <= set(SIMBOLOS_POR_ETAPA[2])


@pytest.mark.parametrize(
    ("escolha", "resultado_esperado", "etapas"),
    [
        (lambda simbolos, n: simbolos[0], Resultado.SORTE_RARISSIMA, (1, 2)),
        # Trio na primeira e nenhum na segunda: também não pode sortear de novo.
        (lambda simbolos, n: simbolos[0 if n < 3 else n % 3], Resultado.COM_SORTE, (1, 2)),
        # Símbolos alternados: nenhum trio. Pega um código que sortearia de novo
        # quando sai "sem sorte" (invariante 3): ele faria mais de 3 chamadas.
        (lambda simbolos, n: simbolos[n % len(simbolos)], Resultado.SEM_SORTE, (1,)),
    ],
    ids=["sorte_rarissima", "com_sorte", "sem_sorte"],
)
def test_cada_rolo_e_um_sorteio_separado_com_secrets(
    monkeypatch, escolha, resultado_esperado, etapas
):
    # Invariantes 1 a 3: exatamente uma chamada de secrets.choice por rolo,
    # sempre sobre a lista completa da etapa, qualquer que seja o resultado.
    chamadas = []

    def choice_espiao(simbolos):
        chamadas.append(simbolos)
        return escolha(simbolos, len(chamadas) - 1)

    monkeypatch.setattr(sorteio.secrets, "choice", choice_espiao)
    tentativa = sorteio.sortear_tentativa()
    assert classificar(tentativa) is resultado_esperado
    assert chamadas == [SIMBOLOS_POR_ETAPA[e] for e in etapas for _ in range(3)]


@pytest.mark.parametrize(
    ("etapa1", "etapa2"),
    [
        (("arara",) * 3, ("tucano",) * 3),  # arara não existe na etapa 1
        (("tucano", "guarana", "onca"), ("tucano",) * 3),  # segunda etapa sem trio na primeira
        (("tucano",) * 3, None),  # trio na primeira sem a segunda etapa
        (("tucano",) * 3, ("tucano", "onca", "papagaio")),  # símbolo inexistente
        (("tucano",) * 3, ("tucano",) * 2),  # rolos de menos
    ],
)
def test_tentativa_impossivel_e_recusada(etapa1, etapa2):
    with pytest.raises(ValueError):
        Tentativa(etapa1, etapa2)


# --- Invariante 15: regras puras, sem rede ---------------------------------


MODULOS_DE_REDE = {"socket", "ssl", "http", "urllib", "asyncio", "ftplib", "smtplib", "xmlrpc"}


def test_regras_nao_importam_rede_nem_outras_camadas():
    # Lê cada arquivo com o analisador do próprio Python (ast), em vez de
    # procurar texto: pega qualquer forma de import. Só vale biblioteca padrão
    # sem rede, ou import relativo de um vizinho dentro de models/regras.
    pasta = Path(__file__).resolve().parents[1] / "src" / "models" / "regras"
    for arquivo in pasta.glob("*.py"):
        arvore = ast.parse(arquivo.read_text(encoding="utf-8"))
        for no in ast.walk(arvore):
            if isinstance(no, ast.Import):
                modulos = [apelido.name for apelido in no.names]
            elif isinstance(no, ast.ImportFrom):
                if no.level:  # import relativo: só "from .x import y"
                    assert no.level == 1, f"{arquivo.name}: import sai de models/regras"
                    continue
                modulos = [no.module]
            else:
                continue
            for modulo in modulos:
                raiz = modulo.split(".")[0]
                assert raiz in sys.stdlib_module_names, f"{arquivo.name}: importa {modulo}"
                assert raiz not in MODULOS_DE_REDE, f"{arquivo.name}: importa {modulo}"
