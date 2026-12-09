from tools.convert_currency import convert_currency

def convert(amount: float, from_currency: str, to_currency: str, exchange_rate: float) -> dict:
    """Local conversion using a provided rate; does not fetch live FX rates."""
    return convert_currency(amount, from_currency, to_currency, exchange_rate)
