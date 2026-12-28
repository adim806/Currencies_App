"""Currency conversion logic with hardcoded exchange rates (relative to USD)."""

# Units of each currency per 1 USD (e.g. 1 USD = 0.92 EUR).
RATES: dict[str, float] = {
    "USD": 1.0,
    "EUR": 0.92,
    "GBP": 0.79,
    "JPY": 149.0,
}

SUPPORTED_CURRENCIES = frozenset(RATES.keys())


class ConversionError(ValueError):
    """Raised when conversion input is invalid."""


def convert(amount: float, from_currency: str, to_currency: str) -> tuple[float, float]:
    """
    Convert amount from one currency to another via USD.

    Returns (result, effective_rate) where effective_rate multiplies `amount` to get `result`.
    """
    from_code = from_currency.upper()
    to_code = to_currency.upper()

    if from_code not in SUPPORTED_CURRENCIES:
        raise ConversionError(f"Unsupported source currency: {from_currency}")
    if to_code not in SUPPORTED_CURRENCIES:
        raise ConversionError(f"Unsupported target currency: {to_currency}")
    if amount < 0:
        raise ConversionError("Amount must be non-negative")

    if from_code == to_code:
        return amount, 1.0

    amount_usd = amount / RATES[from_code]
    result = amount_usd * RATES[to_code]
    effective_rate = RATES[to_code] / RATES[from_code]
    return round(result, 4), round(effective_rate, 6)
