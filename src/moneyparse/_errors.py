"""Typed errors raised by moneyparse.

Every error is a :class:`ValueError` through :class:`MoneyError`, so a single
``except ValueError`` still catches everything. Errors raised while reading text are
also :class:`MoneyParseError`, the name the first release exported.
"""

from __future__ import annotations


class MoneyError(ValueError):
    """Base class of every error raised by moneyparse.

    >>> try:
    ...     Money("NaN", "EUR")
    ... except MoneyError as exc:
    ...     print(exc)
    amount must be finite
    """


class MoneyParseError(MoneyError):
    """Raised when a string is not a valid money value or is ambiguous.

    >>> try:
    ...     parse("")
    ... except MoneyParseError as exc:
    ...     print(exc)
    empty money string
    """


class AmbiguousSeparatorError(MoneyParseError):
    """The decimal and grouping separators cannot be told apart.

    ``"1,234"`` and ``"1.234"`` mean one thousand two hundred thirty-four in one
    convention and one point two three four in the other. Pass ``locale`` or
    ``decimal`` (or ``decimal_comma`` on :func:`parse_money`) to decide.
    ``separator`` is the character that could play either role.

    >>> try:
    ...     parse("1,234")
    ... except AmbiguousSeparatorError as exc:
    ...     print(exc.separator)
    ,
    """

    def __init__(self, message: str, separator: str = "") -> None:
        super().__init__(message)
        self.separator = separator

    def __reduce__(
        self,
    ) -> tuple[type[AmbiguousSeparatorError], tuple[object, ...], dict[str, object]]:
        return type(self), self.args, self.__dict__


class AmbiguousCurrencyError(MoneyParseError):
    """A currency symbol maps to several currencies and no hint chose one.

    ``candidates`` lists the ISO 4217 codes the symbol can stand for.

    >>> try:
    ...     parse("$3")
    ... except AmbiguousCurrencyError as exc:
    ...     print("USD" in exc.candidates)
    True
    """

    def __init__(self, symbol: str, candidates: tuple[str, ...]) -> None:
        self.symbol = symbol
        self.candidates = candidates
        shown = ", ".join(candidates)
        super().__init__(
            f"currency symbol {symbol!r} is ambiguous ({shown}): pass currency= or locale="
        )

    def __reduce__(
        self,
    ) -> tuple[type[AmbiguousCurrencyError], tuple[str, tuple[str, ...]], dict[str, object]]:
        return type(self), (self.symbol, self.candidates), self.__dict__


class CurrencyConflictError(MoneyParseError):
    """The text names a currency that contradicts the ``currency`` hint.

    >>> try:
    ...     parse("EUR 5", currency="USD")
    ... except CurrencyConflictError:
    ...     print("currency hint disagrees")
    currency hint disagrees
    """


class MinorUnitError(MoneyParseError):
    """An amount has more fractional digits than its currency's minor units allow.

    >>> try:
    ...     Money("1.125", "EUR").to_minor()
    ... except MinorUnitError:
    ...     print("fractional cent")
    fractional cent
    """


class UnknownCurrencyError(MoneyError):
    """A currency code is not in the embedded ISO 4217 table.

    >>> try:
    ...     get_currency("ZZZ")
    ... except UnknownCurrencyError:
    ...     print("unknown currency")
    unknown currency
    """


class UnknownLocaleError(MoneyError):
    """A locale tag has no embedded CLDR number data.

    >>> try:
    ...     get_locale("zz-ZZ")
    ... except UnknownLocaleError:
    ...     print("unknown locale")
    unknown locale
    """


class CurrencyMismatchError(MoneyError):
    """Arithmetic or comparison between amounts in different currencies.

    >>> try:
    ...     Money("1", "EUR") + Money("1", "USD")
    ... except CurrencyMismatchError:
    ...     print("different currencies")
    different currencies
    """
