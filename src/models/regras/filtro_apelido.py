"""Filtro de palavrões e ofensas do apelido (CONTEXTO_CODIGO.md, 7.9).

A comparação direta com uma lista falha dos dois lados: deixa passar "p.u.t.a"
e "c4ralho", e recusa "Cunha" (que começa com "cu"). Por isso:

1. o apelido é simplificado (sem acento, minúsculo) e separado em pedaços;
2. cada palavra da lista vira uma expressão regular que aceita disfarces;
3. a lista tem três grupos, do mais rígido ao mais cuidadoso
   (`palavras_bloqueadas.py`).

Nenhum filtro pega tudo; na dúvida, este prefere não recusar um nome real.
"""

import re
import unicodedata
from itertools import groupby

from .palavras_bloqueadas import PALAVRAS, SOZINHAS, TRECHOS

# Números usados no lugar de letras.
_DISFARCES = {
    "a": "[a4]", "b": "[b8]", "e": "[e3]", "g": "[g9]", "i": "[i1]",
    "l": "[l1]", "o": "[o0]", "s": "[s5]", "t": "[t7]",
}  # fmt: skip

# Letras cirílicas iguais às latinas na tela: "рutа" parece "puta".
_IGUAIS_NA_TELA = str.maketrans("аеорсухкмтві", "aeopcyxkmtbi")


def _simplificar(texto: str) -> str:
    # O "ñ" vira "nh" antes de os acentos saírem: sem isso, "coño" ficaria
    # igual a "cono", que é uma palavra comum em espanhol.
    texto = unicodedata.normalize("NFC", texto.casefold()).replace("ñ", "nh")
    # NFKD separa letra e acento ("ã" vira "a" + "~"); aí o acento é jogado fora.
    separado = unicodedata.normalize("NFKD", texto)
    sem_acento = "".join(c for c in separado if not unicodedata.combining(c))
    return sem_acento.translate(_IGUAIS_NA_TELA)


def _padrao(palavra: str) -> str:
    # Cada letra aceita repetição ("puuuta"). Letra dobrada na lista exige pelo
    # menos duas: "nigger" não pode barrar "Niger", que é um país.
    partes = []
    for letra, repetidas in groupby(_simplificar(palavra)):
        minimo = len(list(repetidas))
        partes.append(f"{_DISFARCES.get(letra, letra)}{{{minimo},}}")
    return "".join(partes)


def _juntar(palavras: list[str]) -> str:
    return "|".join(_padrao(p) for p in palavras)


_TRECHO = re.compile(_juntar(TRECHOS))
# Números e "x" de enfeite nas pontas não escondem a palavra: "puta123", "xxputaxx".
_PALAVRA = re.compile(rf"[\dx]*(?:{_juntar(PALAVRAS)})[\dx]*")
_SOZINHA = re.compile(rf"[\dx]*(?:{_juntar(SOZINHAS)})[\dx]*")

# "Meu" ou "minha" seguido de qualquer palavra é recusado (pedido do usuário):
# quase sempre é piada, e a palavra que vem depois não precisa estar na lista.
_POSSE = re.compile(_juntar(["meu", "meus", "minha", "minhas"]))
# Colado, só "minha": "Meury" e "Meurer" são nomes de verdade. "Minhaj",
# "Minhajul", "Minhazul" e "Minhanh" também, e ficam de fora.
_POSSE_COLADA = re.compile(rf"(?:{_padrao('minha')})(?!s?$|j$|jul|zul|nh$)[a-z]")


def _pedacos(apelido: str) -> list[str]:
    # Separa nos sinais e onde uma minúscula encontra uma maiúscula ("AnaMaria").
    apelido = re.sub(r"[ ._-]+", " ", apelido)
    com_espacos = "".join(
        f" {c}" if i and c.isupper() and apelido[i - 1].islower() else c
        for i, c in enumerate(apelido)
    )
    return [_simplificar(p) for p in com_espacos.split()]


def _pode_juntar(grupo: list[str], e_o_apelido_todo: bool) -> bool:
    """Se faz sentido ler os pedaços vizinhos como uma palavra só."""
    if all(len(p) == 1 for p in grupo):
        # "p u t a" é disfarce, mas "Luis C. U." são iniciais: duas letras
        # soltas só contam quando são o apelido inteiro.
        return len(grupo) >= 3 or e_o_apelido_todo
    # Letra solta no fim costuma ser inicial de sobrenome: "Wan K."
    return len(grupo) == 1 or len(grupo[-1]) > 1


def _tem_posse(apelido: str, pedacos: list[str]) -> bool:
    """"Meu rabo", "o meu amor", "minhapica"; "Meu" sozinho não."""
    for inicio in range(len(pedacos)):
        for fim in range(inicio + 1, len(pedacos)):
            # Junta para achar "m e u ovo" e "miNha pica" (cortado em "mi" + "nha").
            if _POSSE.fullmatch("".join(pedacos[inicio:fim])):
                # Pula número no meio: "meu 10 rabo". "Meu 10" passa.
                if any(c.isalpha() for c in "".join(pedacos[fim:])):
                    return True
    # O "ñ" foi lido como "nh": sem este desvio, "Miñana" viraria "minha" + "na".
    if "ñ" in apelido.casefold():
        return False
    return any(_POSSE_COLADA.match(p) for p in pedacos)


def e_ofensivo(apelido: str) -> bool:
    """True se o apelido contém palavrão ou ofensa da lista, ou "meu/minha X"."""
    pedacos = _pedacos(apelido)
    if _tem_posse(apelido, pedacos):
        return True
    inteiro = _simplificar(apelido).strip(" ._-")
    if all(len(p) == 1 for p in pedacos):
        inteiro = "".join(pedacos)  # "p.i.c.a"
    if _SOZINHA.fullmatch(inteiro):
        return True
    if any(_TRECHO.search(p) for p in pedacos):
        return True
    # Junta pedaços vizinhos para achar "p u t a" e "filho da puta". A palavra
    # precisa começar no início de um pedaço: "Homer Dallas" não é "merda".
    for inicio in range(len(pedacos)):
        for fim in range(inicio + 1, len(pedacos) + 1):
            grupo = pedacos[inicio:fim]
            junto = "".join(grupo)
            if junto.isdecimal():  # "455" é só um número
                continue
            if not _pode_juntar(grupo, len(grupo) == len(pedacos)):
                continue
            if _PALAVRA.fullmatch(junto) or _TRECHO.match(junto):
                return True
    return False
