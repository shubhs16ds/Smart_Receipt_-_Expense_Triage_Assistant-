from datetime import date
from typing import Optional
from pydantic import BaseModel, Field, field_validator

class ExpenseData(BaseModel):
    merchant: Optional[str] = None
    expense_date: Optional[date] = None
    amount: float = Field(gt=0, description="Final payable expense amount")
    currency: str = Field(min_length=3, max_length=3, description="ISO 4217 currency code")
    category: Optional[str] = None
    payment_method: Optional[str] = None
    tax: Optional[float] = Field(default=None, ge=0)
    description: Optional[str] = None
    source: Optional[str] = "unknown"

    @field_validator("currency")
    @classmethod
    def normalize_currency(cls, value: str) -> str:
        value = value.strip().upper()
        if not value.isalpha():
            raise ValueError("Currency must contain alphabetic ISO code characters")
        return value

    @field_validator("merchant", "category", "payment_method", "description", "source")
    @classmethod
    def clean_optional_text(cls, value):
        if value is None:
            return None
        value = value.strip()
        return value or None
