"""Seeded round trips over synthetic amounts; the oracle works in integer cents."""

from decimal import Decimal
from random import Random

import pytest

from moneyparse import Money, MoneyParseError, find_money, format_money, parse


def test_synthetic_amounts_keep_every_cent_and_span() -> None:
    rng = Random(64819)
    for _ in range(500):
        cents = rng.randint(-(10**12), 10**12)
        sign = "-" if cents < 0 else ""
        major, minor = divmod(abs(cents), 100)
        expected = Decimal(f"{sign}{major}.{minor:02}")
        amount = Money.from_minor(cents, "EUR")
        assert amount.amount == expected
        locale = rng.choice(("de-DE", "fr-FR", "en-US"))
        rendered = format_money(amount, locale=locale)
        assert parse(rendered, locale=locale, currency="EUR").amount == expected
        sample = f"fee: {rendered}; end"
        (match,) = find_money(sample, locale=locale, currency="EUR")
        assert sample[match.start : match.end] == match.text == rendered
        assert match.money.to_minor() == cents


def test_synthetic_malformed_values_are_rejected_without_echoing_input() -> None:
    rng = Random(642187)
    for _ in range(300):
        bad = "fixture_" + "".join(rng.choices("abcdef0123456789._!", k=rng.randrange(1, 150)))
        with pytest.raises(MoneyParseError) as caught:
            parse(bad)
        assert bad not in str(caught.value)
