"""O "dia" do jogo é a data em America/Sao_Paulo (invariante 16, 7.10).

No Windows o Python não traz a base de fusos horários: o pacote `tzdata`
(requirements.txt) fornece. Sem ele, ZoneInfo dá ZoneInfoNotFoundError.
"""

from datetime import date, datetime, time, timedelta
from zoneinfo import ZoneInfo

FUSO = ZoneInfo("America/Sao_Paulo")


def agora() -> datetime:
    return datetime.now(FUSO)


def _conferir_fuso(momento: datetime) -> None:
    # Um horário sem fuso ("ingênuo") é ambíguo: não dá para saber de que dia é.
    if momento.tzinfo is None:
        raise ValueError("o momento precisa ter fuso horário")


def dia_de(momento: datetime) -> date:
    _conferir_fuso(momento)
    return momento.astimezone(FUSO).date()


def proxima_meia_noite(momento: datetime) -> datetime:
    """Quando histórico e contagens do dia de `momento` expiram."""
    amanha = dia_de(momento) + timedelta(days=1)
    return datetime.combine(amanha, time(0, 0), tzinfo=FUSO)
