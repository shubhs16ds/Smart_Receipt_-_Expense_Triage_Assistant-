def convert_currency(
    amount: float,
    from_currency: str,
    to_currency: str,
    exchange_rate: float,
) -> dict:
    if amount <= 0:
        raise ValueError("Amount must be greater than zero.")
    if exchange_rate <= 0:
        raise ValueError("Exchange rate must be greater than zero.")
    from_currency = from_currency.strip().upper()
    to_currency = to_currency.strip().upper()
    if len(from_currency) != 3 or len(to_currency) != 3:
        raise ValueError("Use three-letter currency codes such as USD or INR.")
    converted = round(float(amount) * float(exchange_rate), 2)
    return {
        "original_amount": round(float(amount), 2),
        "from_currency": from_currency,
        "converted_amount": converted,
        "to_currency": to_currency,
        "exchange_rate": float(exchange_rate),
    }
