"""Textos que o usuário lê (CONTEXTO_CODIGO.md, 7.5 a 7.9).

Os números vêm de models/regras/probabilidades.py (invariante 17); aqui só se
monta a frase. Nenhum texto pode criar expectativa (invariante 5). O apelido
entra como texto puro; quem exibe usa textContent (invariante 12).
"""

from src.models.regras.classificacao import Resultado, classificar
from src.models.regras.probabilidades import (
    CHANCE_TRIO_NA_PRIMEIRA,
    CHANCE_TRIO_NA_SEGUNDA,
    CHANCES,
    Chance,
)
from src.models.regras.simbolos import PLURAIS, Tentativa, trio

AVISO_PRIVACIDADE = (
    "Seu apelido e o resultado da sua primeira tentativa do dia aparecem no histórico público."
)

AVISO_LIMITE = (
    "Só a primeira tentativa do dia aparece no histórico. "
    "Você pode continuar jogando, mas as outras não aparecem nele.",
    "Jogar mais vezes não muda a chance de cada tentativa: ela é sempre a mesma.",
)


MENSAGENS_DE_ERRO = {
    "apelido_invalido": "Use de 2 a 20 caracteres: letras, números, espaço, ponto, hífen ou sublinhado.",
    "apelido_bloqueado": "Este apelido não é permitido. Escolha outro.",
    "pedido_invalido": "Pedido inválido.",
    "captcha_necessario": "Confirme que você não é um robô para continuar.",
    "limite_diario": (
        "O limite de tentativas de hoje foi atingido. "
        "O jogo libera de novo à meia-noite (horário de Brasília)."
    ),
    "indisponivel": "O jogo está indisponível no momento.",
    "cookie_invalido": "Não foi possível reconhecer este navegador. Recarregue a página.",
}


def _chance(chance: Chance, unidade: str) -> str:
    return f"{chance.percentual} ({chance.aproximacao} {unidade})"


def _plurais_dos_trios(tentativa: Tentativa) -> tuple[str | None, str | None]:
    trio1 = trio(tentativa.etapa1)
    trio2 = trio(tentativa.etapa2) if tentativa.etapa2 else None
    return (PLURAIS[trio1] if trio1 else None, PLURAIS[trio2] if trio2 else None)


def linhas_resultado(apelido: str, tentativa: Tentativa) -> tuple[str, str, str]:
    """As 3 linhas da tela de resultado (7.5)."""
    resultado = classificar(tentativa)
    s1, s2 = _plurais_dos_trios(tentativa)
    chance = _chance(CHANCES[resultado].total, "tentativas")

    if resultado is Resultado.SORTE_RARISSIMA:
        return (
            f'{apelido}, você tirou "sorte raríssima"!',
            f"Foram 3 {s1} na primeira etapa e 3 {s1} de novo na segunda.",
            f"A chance de formar o mesmo trio duas vezes era de apenas {chance}.",
        )
    if resultado is Resultado.MUITA_SORTE:
        return (
            f'{apelido}, você tirou "muita sorte"!',
            f"Foram 3 {s1} na primeira etapa e 3 {s2} na segunda.",
            f"A chance de formar dois trios diferentes era de apenas {chance}.",
        )
    if resultado is Resultado.COM_SORTE:
        return (
            f'{apelido}, você está "com sorte"!',
            f"Foram 3 {s1} na primeira etapa.",
            f"A chance de formar um trio só na primeira etapa era de apenas {chance}.",
        )
    # Sem sorte: sem exclamação e sem "apenas"; a chance é a de ganhar (7.5).
    chance = _chance(CHANCE_TRIO_NA_PRIMEIRA, "tentativas")
    return (
        f'{apelido}, você está "sem sorte".',
        "Nenhum trio se formou na primeira etapa.",
        f"A chance de formar um trio na primeira etapa era de {chance}.",
    )


def linhas_passagem(apelido: str, tentativa: Tentativa) -> tuple[str, str] | None:
    """O aviso de quem formou trio na primeira etapa (7.5); None se não formou.

    Não diz nada sobre o que vai sair na segunda (invariante 5).
    """
    s1, _ = _plurais_dos_trios(tentativa)
    if s1 is None:
        return None
    return (
        f"Parabéns, {apelido}! Você passou para a segunda etapa.",
        f"Saíram 3 {s1}. Agora é a prova real: uma única jogada, com 5 símbolos em cada rolo em vez de 3.",
    )


# A segunda etapa: de que é a chance e quanto ela vale. É sempre a chance de
# ganhar, nunca a de perder, mesmo para quem não formou trio (7.6).
_SEGUNDA_ETAPA = {
    Resultado.SORTE_RARISSIMA: (
        "repetir o mesmo trio",
        CHANCES[Resultado.SORTE_RARISSIMA].etapa2,
    ),
    Resultado.MUITA_SORTE: ("formar um trio diferente", CHANCES[Resultado.MUITA_SORTE].etapa2),
    Resultado.COM_SORTE: ("formar um trio", CHANCE_TRIO_NA_SEGUNDA),
}


def linhas_detalhe(resultado: Resultado) -> tuple[str, str]:
    """As 2 linhas do botão "Qual era a minha chance em cada etapa?" (7.6)."""
    chance1 = _chance(CHANCE_TRIO_NA_PRIMEIRA, "jogadas")
    linha1 = f"Primeira etapa: a chance de formar um trio era de {chance1}."
    if resultado is Resultado.SEM_SORTE:
        return (linha1, "Segunda etapa: não foi jogada, porque não saiu trio na primeira.")
    evento2, chance2 = _SEGUNDA_ETAPA[resultado]
    linha2 = f"Segunda etapa: a chance de {evento2} era de {_chance(chance2, 'jogadas')}."
    return (linha1, linha2)


def frase_historico(apelido: str, tentativa: Tentativa) -> str:
    """A frase de uma tentativa no histórico (7.7)."""
    resultado = classificar(tentativa)
    s1, s2 = _plurais_dos_trios(tentativa)

    if resultado is Resultado.SORTE_RARISSIMA:
        return f'{apelido} tirou "sorte raríssima": 3 {s1} nas duas etapas'
    if resultado is Resultado.MUITA_SORTE:
        return f'{apelido} tirou "muita sorte": 3 {s1} e depois 3 {s2}'
    if resultado is Resultado.COM_SORTE:
        return f'{apelido} está "com sorte": 3 {s1} na primeira etapa'
    return f'{apelido} está "sem sorte"'
