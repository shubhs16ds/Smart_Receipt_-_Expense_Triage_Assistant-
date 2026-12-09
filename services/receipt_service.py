from services.llm_service import extract_structured_expense

def extract_expense_from_image(encoded_image: str, mime_type: str):
    data_url = f"data:{mime_type};base64,{encoded_image}"
    return extract_structured_expense(
        user_text="Extract the financial expense details from this receipt or invoice image.",
        image_data_url=data_url,
        source="receipt_image",
    )
