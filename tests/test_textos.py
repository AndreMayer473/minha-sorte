"""Testes dos textos (teste obrigatório 4): resultado, detalhe, histórico e plurais.

Os exemplos literais são os da especificação (CONTEXTO_CODIGO.md, 7.5 a 7.8).
"""

from itertools import product

import pytest

from src.models.regras.classificacao import Resultado, classificar
from src.models.regras.simbolos import PLURAIS, SIMBOLOS_POR_ETAPA, Tentativa
from src.views.textos import (
    AVISO_LIMITE,
    AVISO_PRIVACIDADE,
    frase_historico,
    linhas_detalhe,
    linhas_passagem,
    linhas_resultado,
)

SEM_TRIO_1 = ("tucano", "guarana", "onca")
SEM_TRIO_2 = ("arara", "trevo", "tucano")


def trio_de(simbolo):
    return (simbolo,) * 3


# --- Tela de resultado (7.5) -----------------------------------------------


def test_texto_sorte_rarissima():
    t = Tentativa(trio_de("tucano"), trio_de("tucano"))
    assert linhas_resultado("André", t) == (
        'André, você tirou "sorte raríssima"!',
        "Foram 3 tucanos na primeira etapa e 3 tucanos de novo na segunda.",
        "A chance de formar o mesmo trio duas vezes era de apenas 0,09% "
        "(1 a cada 1.125 tentativas).",
    )


def test_texto_muita_sorte():
    t = Tentativa(trio_de("guarana"), trio_de("arara"))
    assert linhas_resultado("João", t) == (
        'João, você tirou "muita sorte"!',
        "Foram 3 guaranás na primeira etapa e 3 araras na segunda.",
        "A chance de formar dois trios diferentes era de apenas 0,36% "
        "(cerca de 1 a cada 281 tentativas).",
    )


def test_texto_com_sorte():
    t = Tentativa(trio_de("guarana"), SEM_TRIO_2)
    assert linhas_resultado("Maria", t) == (
        'Maria, você está "com sorte"!',
        "Foram 3 guaranás na primeira etapa.",
        "A chance de formar um trio só na primeira etapa era de apenas 10,7% "
        "(cerca de 1 a cada 9 tentativas).",
    )


def test_texto_sem_sorte():
    t = Tentativa(SEM_TRIO_1)
    assert linhas_resultado("Pedro", t) == (
        'Pedro, você está "sem sorte".',
        "Nenhum trio se formou na primeira etapa.",
        "A chance de formar um trio na primeira etapa era de 11,1% (1 a cada 9 tentativas).",
    )


def test_aviso_de_passagem_para_a_segunda_etapa():
    assert linhas_passagem("Ana", Tentativa(trio_de("onca"), SEM_TRIO_2)) == (
        "Parabéns, Ana! Você passou para a segunda etapa.",
        "Saíram 3 onças. Agora é a prova real: uma única jogada, "
        "com 5 símbolos em cada rolo em vez de 3.",
    )
    assert linhas_passagem("Ana", Tentativa(SEM_TRIO_1)) is None


def test_aviso_de_passagem_nao_antecipa_a_segunda_etapa():
    # O mesmo aviso, qualquer que seja o resultado já sorteado para a segunda.
    segundas = [SEM_TRIO_2, *(trio_de(s) for s in SIMBOLOS_POR_ETAPA[2])]
    assert len({linhas_passagem("Ana", Tentativa(trio_de("onca"), s)) for s in segundas}) == 1


def test_aviso_de_passagem_diz_a_quantidade_certa_de_simbolos():
    texto = linhas_passagem("Ana", Tentativa(trio_de("onca"), SEM_TRIO_2))[1]
    n1, n2 = len(SIMBOLOS_POR_ETAPA[1]), len(SIMBOLOS_POR_ETAPA[2])
    assert f"com {n2} símbolos em cada rolo em vez de {n1}." in texto


# --- Detalhe por etapa (7.6) -----------------------------------------------


@pytest.mark.parametrize(
    ("resultado", "esperado"),
    [
        (
            Resultado.SORTE_RARISSIMA,
            (
                "Primeira etapa: a chance de formar um trio era de 11,1% (1 a cada 9 jogadas).",
                "Segunda etapa: a chance de repetir o mesmo trio era de 0,8% (1 a cada 125 jogadas).",
            ),
        ),
        (
            Resultado.MUITA_SORTE,
            (
                "Primeira etapa: a chance de formar um trio era de 11,1% (1 a cada 9 jogadas).",
                "Segunda etapa: a chance de formar um trio diferente era de 3,2% (cerca de 1 a cada 31 jogadas).",
            ),
        ),
        (
            Resultado.COM_SORTE,
            (
                "Primeira etapa: a chance de formar um trio era de 11,1% (1 a cada 9 jogadas).",
                "Segunda etapa: a chance de formar um trio era de 4% (1 a cada 25 jogadas).",
            ),
        ),
        (
            Resultado.SEM_SORTE,
            (
                "Primeira etapa: a chance de formar um trio era de 11,1% (1 a cada 9 jogadas).",
                "Segunda etapa: não foi jogada, porque não saiu trio na primeira.",
            ),
        ),
    ],
)
def test_detalhe_por_etapa(resultado, esperado):
    assert linhas_detalhe(resultado) == esperado


# --- Histórico (7.7) -------------------------------------------------------


@pytest.mark.parametrize(
    ("apelido", "tentativa", "esperado"),
    [
        ("André", Tentativa(trio_de("tucano"), trio_de("tucano")),
         'André tirou "sorte raríssima": 3 tucanos nas duas etapas'),
        ("Carla", Tentativa(trio_de("onca"), trio_de("arara")),
         'Carla tirou "muita sorte": 3 onças e depois 3 araras'),
        ("Maria", Tentativa(trio_de("guarana"), SEM_TRIO_2),
         'Maria está "com sorte": 3 guaranás na primeira etapa'),
        ("Pedro", Tentativa(SEM_TRIO_1), 'Pedro está "sem sorte"'),
    ],
)
def test_frase_do_historico(apelido, tentativa, esperado):
    assert frase_historico(apelido, tentativa) == esperado


# --- Plurais ---------------------------------------------------------------


def test_plurais_de_todos_os_simbolos():
    assert dict(PLURAIS) == {
        "tucano": "tucanos",
        "guarana": "guaranás",
        "onca": "onças",
        "arara": "araras",
        "trevo": "trevos",
    }


@pytest.mark.parametrize("simbolo", SIMBOLOS_POR_ETAPA[2])
def test_plural_de_cada_simbolo_no_trio_da_segunda_etapa(simbolo):
    primeiro = "onca" if simbolo == "tucano" else "tucano"
    t = Tentativa(trio_de(primeiro), trio_de(simbolo))
    s1, s2 = PLURAIS[primeiro], PLURAIS[simbolo]
    assert linhas_resultado("Ana", t)[1] == f"Foram 3 {s1} na primeira etapa e 3 {s2} na segunda."
    assert frase_historico("Ana", t) == f'Ana tirou "muita sorte": 3 {s1} e depois 3 {s2}'


@pytest.mark.parametrize("simbolo", SIMBOLOS_POR_ETAPA[1])
def test_plural_de_cada_simbolo_no_trio_da_primeira_etapa(simbolo):
    t = Tentativa(trio_de(simbolo), SEM_TRIO_2)
    plural = PLURAIS[simbolo]
    assert linhas_resultado("Ana", t)[1] == f"Foram 3 {plural} na primeira etapa."
    assert frase_historico("Ana", t) == f'Ana está "com sorte": 3 {plural} na primeira etapa'


# --- Regras gerais dos textos, em todas as tentativas possíveis ------------


def todas_as_tentativas():
    jogadas2 = list(product(SIMBOLOS_POR_ETAPA[2], repeat=3))
    for etapa1 in product(SIMBOLOS_POR_ETAPA[1], repeat=3):
        if len(set(etapa1)) == 1:
            for etapa2 in jogadas2:
                yield Tentativa(etapa1, etapa2)
        else:
            yield Tentativa(etapa1)


EXPRESSOES_PROIBIDAS = ("quase", "por pouco", "próxima", "tente", "jogue de novo", "jogar de novo")


def test_regras_gerais_dos_textos_em_todas_as_combinacoes():
    for t in todas_as_tentativas():
        resultado = classificar(t)
        linhas = linhas_resultado("Ana", t)
        passagem = linhas_passagem("Ana", t) or ()
        textos = (*linhas, *linhas_detalhe(resultado), frase_historico("Ana", t), *passagem)
        juntos = " ".join(textos).lower()

        # Invariante 5: nada de criar expectativa.
        assert not any(e in juntos for e in EXPRESSOES_PROIBIDAS), textos
        # 7.4: nada de frações, multiplicações ou combinações.
        assert not any(c in juntos for c in ("/", "×", "*", "combinaç")), textos
        # Categoria sempre entre aspas e nenhuma outra categoria citada.
        categoria = f'"{resultado.categoria.value}"'
        assert categoria in linhas[0]
        assert juntos.count('"') == 4  # só as aspas da categoria (resultado e histórico)
        # Ninguém fica sem o símbolo certo no texto.
        assert "None" not in juntos

        if resultado is Resultado.SEM_SORTE:
            assert not linhas[0].endswith("!")
            assert "apenas" not in juntos
        else:
            assert linhas[0].endswith("!")
            assert "apenas" in linhas[2]


# --- Avisos (7.8 e 7.9) ----------------------------------------------------


def test_avisos_literais():
    assert AVISO_PRIVACIDADE == (
        "Seu apelido e o resultado da sua primeira tentativa do dia aparecem no histórico público."
    )
    assert AVISO_LIMITE == (
        "Só a primeira tentativa do dia aparece no histórico. "
        "Você pode continuar jogando, mas as outras não aparecem nele.",
        "Jogar mais vezes não muda a chance de cada tentativa: ela é sempre a mesma.",
    )
