import pytest
from tools.convert_currency import convert_currency

def test_convert():
    result = convert_currency(10, "usd", "inr", 85)
    assert result["converted_amount"] == 850
    assert result["from_currency"] == "USD"

def test_invalid_rate():
    with pytest.raises(ValueError):
        convert_currency(10, "USD", "INR", 0)
