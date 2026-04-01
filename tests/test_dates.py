from datetime import date

import pytest

from de_payments_batch_elt.utils.dates import daterange, parse_iso_date


def test_parse_iso_date() -> None:
    assert parse_iso_date("2026-01-02") == date(2026, 1, 2)


def test_daterange_is_inclusive() -> None:
    assert daterange(date(2026, 1, 1), date(2026, 1, 3)) == [
        date(2026, 1, 1),
        date(2026, 1, 2),
        date(2026, 1, 3),
    ]


def test_daterange_rejects_invalid_input() -> None:
    with pytest.raises(ValueError):
        daterange(date(2026, 1, 3), date(2026, 1, 1))
