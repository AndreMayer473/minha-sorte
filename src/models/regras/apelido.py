"""Validação do apelido (CONTEXTO_CODIGO.md, 7.9).

De 2 a 20 caracteres: letras (com acento), números, espaço, ponto, hífen e
sublinhado. Espaços do começo e do fim saem, e espaços repetidos viram um.
O filtro de palavrões fica em `filtro_apelido.py`.
"""

import re
import unicodedata

TAMANHO_MINIMO = 2
TAMANHO_MAXIMO = 20
_SINAIS_PERMITIDOS = frozenset(" .-_")
# Caracteres que o Unicode classifica como letra, mas que não aparecem na tela:
# um apelido feito deles vira um nome invisível no histórico.
_LETRAS_INVISIVEIS = frozenset("\u115f\u1160\u3164\uffa0")


def normalizar(texto: str) -> str:
    # NFC junta letra + acento num caractere só ("e" + "´" vira "é"), para que
    # "André" digitado de jeitos diferentes conte igual.
    texto = unicodedata.normalize("NFC", texto).strip()
    return re.sub(" {2,}", " ", texto)


def _caractere_permitido(c: str) -> bool:
    if c in _LETRAS_INVISIVEIS:
        return False
    return c.isalpha() or c.isdecimal() or c in _SINAIS_PERMITIDOS


def validar(texto: str) -> str | None:
    """O apelido normalizado, se for válido; senão None."""
    apelido = normalizar(texto)
    if not TAMANHO_MINIMO <= len(apelido) <= TAMANHO_MAXIMO:
        return None
    if not all(_caractere_permitido(c) for c in apelido):
        return None
    return apelido
