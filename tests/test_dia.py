"""O dia do jogo em America/Sao_Paulo (CONTEXTO_CODIGO.md, 7.10)."""

from datetime import date, datetime, timezone

import pytest

from src.models.regras import dia


def test_dia_e_meia_noite_de_sao_paulo():
    antes = datetime(2026, 12, 26, 23, 59, 59, tzinfo=dia.FUSO)
    depois = datetime(2026, 12, 27, 0, 0, 0, tzinfo=dia.FUSO)
    assert dia.dia_de(antes) == date(2026, 12, 26)
    assert dia.dia_de(depois) == date(2026, 12, 27)
    assert dia.proxima_meia_noite(antes) == depois


def test_utc_e_convertido_para_sao_paulo():
    # 02:59 UTC do dia 27 = 23:59 do dia 26 em São Paulo (UTC-3).
    assert dia.dia_de(datetime(2026, 12, 27, 2, 59, tzinfo=timezone.utc)) == date(2026, 12, 26)
    assert dia.dia_de(datetime(2026, 12, 27, 3, 0, tzinfo=timezone.utc)) == date(2026, 12, 27)


def test_horario_sem_fuso_e_recusado():
    with pytest.raises(ValueError):
        dia.dia_de(datetime(2026, 12, 26, 12, 0))
