import os
from dotenv import load_dotenv
from config.settings import PROJECT_ROOT

load_dotenv(PROJECT_ROOT / ".env")

# USD per 1,000,000 tokens. Set these for the model you selected.
INPUT_PRICE_PER_MILLION = float(os.getenv("INPUT_PRICE_PER_MILLION", "0"))
OUTPUT_PRICE_PER_MILLION = float(os.getenv("OUTPUT_PRICE_PER_MILLION", "0"))

def estimate_cost_usd(input_tokens: int, output_tokens: int) -> float:
    input_cost = max(0, input_tokens) / 1_000_000 * INPUT_PRICE_PER_MILLION
    output_cost = max(0, output_tokens) / 1_000_000 * OUTPUT_PRICE_PER_MILLION
    return round(input_cost + output_cost, 10)
