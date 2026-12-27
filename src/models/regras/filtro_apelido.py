"""Filtro de palavrões e ofensas do apelido (CONTEXTO_CODIGO.md, 7.9).

A comparação direta com uma lista falha dos dois lados: deixa passar "p.u.t.a"
e "c4ralho", e recusa "Cunha" (que começa com "cu"). Por isso:

1. o apelido é simplificado (sem acento, minúsculo) e separado em pedaços;
2. cada palavra da lista vira uma expressão regular que aceita disfarces;
3. a lista tem quatro grupos, do mais rígido ao mais cuidadoso
   (`palavras_bloqueadas.py`).

Nenhum filtro pega tudo; na dúvida, este prefere não recusar um nome real.
"""

import re
import unicodedata
from itertools import groupby

from .palavras_bloqueadas import PALAVRAS, SO_COM_NUMERO, SOZINHAS, TRECHOS

# Números usados no lugar de letras: "pic4", "6uceta". O "1" antes de "0" não
# conta: "Cara10" é "cara" + 10, não "caraio".
_NUMEROS = {
    "a": "[a4]", "b": "[b86]", "e": "[e3]", "g": "[g96]", "i": "(?:i|1(?!0))",
    "l": "(?:l|1(?!0))", "o": "[o0]", "s": "[s5]", "t": "[t7]", "z": "[z2]",
}  # fmt: skip

# Os números e também as letras de som ou desenho parecido: "karalho", "phoda",
# "pvta", "pyroca", "bokete".
_SONS = _NUMEROS | {
    "c": "[ckq]", "f": "(?:f|ph)", "i": "(?:[iy]|1(?!0))", "qu": "(?:qu|q|k)",
    "s": "[s5z]", "u": "[uv]", "x": "(?:x|ch)", "y": "[yi]",
}  # fmt: skip

# "I" maiúsculo e "l" minúsculo são iguais na tela: "caraIho". Só nos TRECHOS,
# que são longos: numa palavra curta, "viado" pegaria "Vlado", que é nome.
_SONS_E_DESENHO = _SONS | {"i": "(?:[iyl]|1(?!0))", "l": "(?:[li]|1(?!0))"}

# Letras de outros alfabetos (cirílico, grego, letras de enfeite) iguais às
# latinas na tela: "рutа" parece "puta", "ᴘɪᴄᴀ" parece "PICA".
_IGUAIS_NA_TELA = str.maketrans(
    "аеорсухкмтвіαεικνορτυχᴀʙᴄᴅᴇꜰɢʜɪᴊᴋʟᴍɴᴏᴘʀꜱᴛᴜᴠᴡʏᴢıøłđħŧɑɡƒ",
    "aeopcyxkmtbiaeikvoptuxabcdefghijklmnoprstuvwyzioldhtagf",
)

# Parecem palavra da lista, mas não são: os passarinhos e o lugar (e carro) Kona.
# "Pica pau duro" não é passarinho.
_INOCENTES = re.compile(
    r"(?<![a-z0-9])(?:pica ?(?:paus?|flor|peixe)|kona)(?![a-z]| ?(?:dur|gross)o)", re.IGNORECASE
)


def _simplificar(texto: str) -> str:
    # O "ñ" vira "nh" antes de os acentos saírem: sem isso, "coño" ficaria
    # igual a "cono", que é uma palavra comum em espanhol.
    texto = unicodedata.normalize("NFC", texto.casefold()).replace("ñ", "nh")
    # NFKD separa letra e acento ("ã" vira "a" + "~"); aí o acento é jogado fora.
    # Também saem as "letras modificadoras" (Lm), que parecem apóstrofo: "puʼta".
    separado = unicodedata.normalize("NFKD", texto)
    limpo = "".join(
        c for c in separado if not unicodedata.combining(c) and unicodedata.category(c) != "Lm"
    )
    # O segundo casefold é para letras como "𝐏", que só viram "P" no NFKD.
    return limpo.casefold().translate(_IGUAIS_NA_TELA)


def _padrao(palavra: str, trocas: dict[str, str]) -> str:
    # "qu" é um som só, por isso conta como uma letra.
    letras = re.findall("qu|.", _simplificar(palavra))
    # Cada letra aceita repetição ("puuuta"). Letra dobrada na lista exige pelo
    # menos duas: "nigger" não pode barrar "Niger", que é um país.
    grupos = [(letra, len(list(repetidas))) for letra, repetidas in groupby(letras)]
    partes = [f"{trocas.get(letra, letra)}{{{minimo},}}" for letra, minimo in grupos]
    # No fim, o "1" é só um número ("Ana1" não é "anal") e o "z" não vale por
    # "s": "Kuntz" e "Titz" são sobrenomes.
    ultima, minimo = grupos[-1]
    if trocas and ultima in "ls":
        partes[-1] = f"{'l' if ultima == 'l' else '[s5]'}{{{minimo},}}"
    return "".join(partes)


def _juntar(palavras: list[str], trocas: dict[str, str]) -> str:
    # Palavra de até 3 letras não aceita troca por som: "cu" pegaria "CV".
    return "|".join(_padrao(p, trocas if len(p) > 3 else _NUMEROS) for p in palavras)


def _inteira(expressao: str) -> re.Pattern[str]:
    # Números e "x" de enfeite nas pontas não escondem a palavra: "puta123", "xxputaxx".
    return re.compile(rf"[\dx]*(?:{expressao})[\dx]*")


_TRECHO = re.compile(_juntar(TRECHOS, _SONS_E_DESENHO))
_PALAVRA = _inteira(_juntar(PALAVRAS, _SONS))
_SOZINHA = _inteira(_juntar(SOZINHAS, _NUMEROS))
_COM_NUMERO = _inteira(_juntar(SOZINHAS + SO_COM_NUMERO, _NUMEROS))
_SEM_NUMERO = re.compile("|".join(_padrao(p, {}) for p in SOZINHAS + SO_COM_NUMERO))

# "Meu" ou "minha" seguido de qualquer palavra é recusado: quase sempre
# é piada, e a palavra que vem depois não precisa estar na lista.
_POSSE = re.compile(_juntar(["meu", "meus", "minha", "minhas"], _SONS))
# Colado, só "minha": "Meury" e "Meurer" são nomes de verdade. "Minhaj",
# "Minhajul", "Minhazul" e "Minhanh" também, e ficam de fora.
_POSSE_COLADA = re.compile(rf"(?:{_padrao('minha', _NUMEROS)})(?!s?$|j$|jul|zul|nh$)[a-z]")


def _sem_sinais(apelido: str) -> str:
    return re.sub(r"[ ._-]+", " ", apelido)


def _cortar_nas_maiusculas(texto: str) -> str:
    """ "AnaMaria" vira "Ana Maria"."""
    return "".join(
        f" {c}" if i and c.isupper() and texto[i - 1].islower() else c for i, c in enumerate(texto)
    )


def _pode_juntar(grupo: list[str], e_o_apelido_todo: bool) -> bool:
    """Se faz sentido ler os pedaços vizinhos (como foram digitados) como uma palavra só."""
    if len(grupo) == 1:
        return True
    primeiro, ultimo = grupo[0], grupo[-1]
    if all(len(p) == 1 for p in grupo):
        # "p u t a" é disfarce, mas "Luis C. U." são iniciais: duas letras
        # soltas só contam quando são o apelido inteiro.
        return len(grupo) >= 3 or e_o_apelido_todo
    if len(ultimo) > 1 or len(primeiro) == 1:  # "pi ca", "p ut a"
        return True
    # Letra solta no fim costuma ser inicial de sobrenome ("Wan K.", "ana l"), e
    # número solto é só um número ("Shi 7"). Só conta a vogal minúscula, ou o
    # número no lugar dela: "pic a", "pic 4".
    return ultimo in "aeo430"


def _tem_posse(apelido: str, pedacos: list[str]) -> bool:
    """ "Meu rabo", "o meu amor", "minhapica"; "Meu" sozinho não."""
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


def _palavra_proibida(junto: str) -> bool:
    if _PALAVRA.fullmatch(junto) or _TRECHO.match(junto):
        return True
    # "r0la" e "p1nto": o número está dentro da palavra. Em "Pinto10" ele está
    # só do lado, e a palavra aparece escrita normalmente.
    return bool(_COM_NUMERO.fullmatch(junto)) and not _SEM_NUMERO.search(junto)


def _tem_palavra(texto: str) -> bool:
    """Procura as palavras da lista num texto com os pedaços separados por espaço."""
    # A barra não é aceita em apelido: marca o lugar sem se juntar aos vizinhos.
    digitados = _INOCENTES.sub("|", texto).split()
    pedacos = [_simplificar(p) for p in digitados]
    if _pode_juntar(digitados, True) and _SOZINHA.fullmatch("".join(pedacos)):
        return True
    # Junta pedaços vizinhos para achar "p u t a" e "filho da puta". A palavra
    # precisa começar no início de um pedaço: "Homer Dallas" não é "merda".
    for inicio in range(len(pedacos)):
        for fim in range(inicio + 1, len(pedacos) + 1):
            grupo = digitados[inicio:fim]
            junto = "".join(pedacos[inicio:fim])
            if junto.isdecimal():  # "455" é só um número
                continue
            if _pode_juntar(grupo, len(grupo) == len(digitados)) and _palavra_proibida(junto):
                return True
    return False


def e_ofensivo(apelido: str) -> bool:
    """True se o apelido contém palavrão ou ofensa da lista, ou "meu/minha X"."""
    inteiro = _sem_sinais(apelido)
    cortado = _cortar_nas_maiusculas(inteiro)
    pedacos = [_simplificar(p) for p in cortado.split()]
    if _tem_posse(apelido, pedacos):
        return True
    # Só nos pedaços cortados: a emenda de "LiviaDaoud" forma "viadao".
    if any(_TRECHO.search(p) for p in pedacos):
        return True
    # Cortado acha "AnaPuta"; sem cortar acha "picA", que viraria "pic" + "A".
    return _tem_palavra(cortado) or _tem_palavra(inteiro)
