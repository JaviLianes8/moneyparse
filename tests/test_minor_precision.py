from decimal import Decimal

import pytest

from moneyparse import Money, MoneyError


def test_from_minor_refuses_to_drop_the_last_cent() -> None:
    with pytest.raises(MoneyError):
        Money.from_minor(10**10_000 + 1, "EUR")


def test_from_minor_keeps_the_last_cent_at_the_precision_limit() -> None:
    units = 10**9_999 + 1
    assert Money.from_minor(units, "EUR").amount.as_integer_ratio() == (units, 100)
    assert Money.from_minor(0, "EUR").amount == Decimal("0.00")
