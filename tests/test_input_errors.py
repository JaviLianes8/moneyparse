from collections.abc import Callable

import pytest

from moneyparse import MoneyError, get_currency, get_locale, parse, parse_money


@pytest.mark.parametrize("lookup", [get_currency, get_locale, parse, parse_money])
def test_bad_input_is_not_copied_into_errors(lookup: Callable[[str], object]) -> None:
    marker = "synthetic_name_"
    with pytest.raises(MoneyError) as caught:
        lookup(marker + "x" * 4096)
    assert marker not in str(caught.value)
    assert len(str(caught.value)) < 160
