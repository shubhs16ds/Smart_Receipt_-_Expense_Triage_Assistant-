import base64
import json
import logging
from typing import Any

from openai import OpenAI
from pydantic import ValidationError

from config.settings import GROQ_API_KEY, GROQ_MODEL, APP_LOG_PATH
from schemas.expense_schema import ExpenseData

logging.basicConfig(
    filename=str(APP_LOG_PATH),
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(name)s %(message)s",
)
logger = logging.getLogger(__name__)

def get_client() -> OpenAI:
    if not GROQ_API_KEY:
        raise RuntimeError("OPENAI_API_KEY is missing. Add it to your .env file.")
    return OpenAI(api_key=GROQ_API_KEY,
                  base_url="https://api.groq.com/openai/v1"
                  )

def _usage_dict(response: Any) -> dict:
    usage = getattr(response, "usage", None)
    if not usage:
        return {"input_tokens": 0, "output_tokens": 0, "total_tokens": 0}
    return {
        "input_tokens": int(getattr(usage, "input_tokens", 0) or 0),
        "output_tokens": int(getattr(usage, "output_tokens", 0) or 0),
        "total_tokens": int(getattr(usage, "total_tokens", 0) or 0),
    }

def extract_structured_expense(
    user_text: str,
    image_data_url: str | None = None,
    source: str = "text",
) -> tuple[ExpenseData, dict]:
    client = get_client()
    instructions = """
You are an expense data extraction engine, not a general chatbot.
Extract expense facts from the supplied user text and/or receipt image.
Return only data matching the supplied ExpenseData schema.
Do not invent merchant, date, tax, or payment method.
Use null for unknown optional fields.
The amount must be the final payable total, not subtotal, when a receipt clearly shows it.
If the input does not contain a valid positive expense amount or currency, do not fabricate one;
return the best available fields and let application validation request correction.
Use ISO date YYYY-MM-DD and three-letter currency codes where identifiable.
Set source to the supplied source label.
"""
    content: list[dict] = [{"type": "input_text", "text": user_text}]
    if image_data_url:
        content.append({"type": "input_image", "image_url": image_data_url, "detail": "high"})

    response = client.responses.parse(
        model=GROQ_MODEL,
        instructions=instructions,
        input=[{"role": "user", "content": content}],
        text_format=ExpenseData,
    )
    parsed = response.output_parsed
    if parsed is None:
        logger.error("Model returned no parsed structured expense")
        raise ValueError("The model could not extract structured expense data.")
    parsed.source = source
    usage = _usage_dict(response)
    logger.info("Expense extraction completed; tokens=%s", usage.get("total_tokens"))
    return parsed, usage

def stream_confirmation(message: str):
    """Yield text chunks from the Responses API for UI streaming."""
    client = get_client()
    stream = client.responses.create(
        model=GROQ_MODEL,
        instructions=(
            "You are a concise, helpful expense processing assistant. "
            "Only report actions as completed when the application confirms success. "
            "Do not claim to have saved an expense unless the tool result says so."
        ),
        input=message,
        stream=True,
    )
    for event in stream:
        if getattr(event, "type", "") == "response.output_text.delta":
            delta = getattr(event, "delta", "")
            if delta:
                yield delta
