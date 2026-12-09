import json
import uuid
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd
import streamlit as st

from config.settings import APP_TITLE, MAX_IMAGE_MB, SUPPORTED_IMAGE_TYPES
from schemas.expense_schema import ExpenseData
from services.receipt_service import extract_expense_from_image
from services.expense_service import extract_expense_from_text, process_expense_request
from services.cost_tracker import CostTracker
from storage.ledger import ExpenseLedger
from utils.image_utils import validate_and_encode_image
from utils.validators import validate_expense

st.set_page_config(page_title=APP_TITLE, page_icon="🧾", layout="wide")
st.title("🧾 Smart Receipt & Expense Triage Assistant")
#st.caption("AI-based receipt processing and expense automation")

ledger = ExpenseLedger()
tracker = CostTracker()

if "latest_expense" not in st.session_state:
    st.session_state.latest_expense = None
if "last_request_id" not in st.session_state:
    st.session_state.last_request_id = None

with st.sidebar:
    st.header("Expense Assistant")
    st.write("Upload a receipt or enter an expense description.")
    st.metric("Saved expenses", len(ledger.read_all()))
    usage = tracker.get_summary()
    st.metric("Estimated API cost", f"${usage['estimated_cost_usd']:.6f}")
    st.metric("Total tokens", usage["total_tokens"])

tab_image, tab_text, tab_ledger, tab_usage = st.tabs(
    ["Receipt / Invoice", "Text Expense", "Expense Ledger", "API Usage"]
)

with tab_image:
    uploaded = st.file_uploader(
        "Upload receipt or invoice",
        type=[x.replace(".", "") for x in SUPPORTED_IMAGE_TYPES],
        help=f"Maximum file size: {MAX_IMAGE_MB} MB"
    )
    if uploaded:
        st.image(uploaded, caption="Uploaded document", width=420)
        if st.button("Extract expense details", type="primary"):
            request_id = str(uuid.uuid4())
            try:
                encoded, mime_type = validate_and_encode_image(
                    uploaded.getvalue(), uploaded.name, uploaded.type, MAX_IMAGE_MB
                )
                with st.spinner("Analyzing receipt..."):
                    result, usage_info = extract_expense_from_image(encoded, mime_type)
                tracker.record(request_id, "image_extraction", usage_info)
                validated = validate_expense(result)
                st.session_state.latest_expense = validated.model_dump(mode="json")
                st.session_state.last_request_id = request_id
                st.success("Receipt information extracted. Review it before saving.")
            except Exception as exc:
                st.error(f"Could not process this receipt: {exc}")

with tab_text:
    description = st.text_area(
        "Describe your expense",
        placeholder="Example: I paid 1200 INR for internet service yesterday."
    )
    if st.button("Understand expense", type="primary"):
        if not description.strip():
            st.warning("Please enter an expense description.")
        else:
            request_id = str(uuid.uuid4())
            try:
                with st.spinner("Understanding expense..."):
                    result, usage_info = extract_expense_from_text(description)
                tracker.record(request_id, "text_extraction", usage_info)
                validated = validate_expense(result)
                st.session_state.latest_expense = validated.model_dump(mode="json")
                st.session_state.last_request_id = request_id
                st.success("Expense details extracted. Review them before saving.")
            except Exception as exc:
                st.error(f"Could not understand this expense: {exc}")

if st.session_state.latest_expense:
    st.divider()
    st.subheader("Review extracted information")
    current = st.session_state.latest_expense
    with st.form("review_expense"):
        merchant = st.text_input("Merchant", value=current.get("merchant") or "")
        expense_date = st.text_input("Date (YYYY-MM-DD)", value=current.get("expense_date") or "")
        amount = st.number_input("Amount", min_value=0.0, value=float(current.get("amount") or 0.0), step=1.0)
        currency = st.text_input("Currency (ISO code)", value=current.get("currency") or "INR").upper()
        category = st.text_input("Category", value=current.get("category") or "")
        payment_method = st.text_input("Payment method", value=current.get("payment_method") or "")
        tax = st.number_input("Tax (optional; 0 if unknown)", min_value=0.0, value=float(current.get("tax") or 0.0), step=1.0)
        description = st.text_input("Description", value=current.get("description") or "")
        save_clicked = st.form_submit_button("Save expense to ledger", type="primary")
    if save_clicked:
        try:
            data = {
                "merchant": merchant or None,
                "expense_date": expense_date or None,
                "amount": amount,
                "currency": currency,
                "category": category or None,
                "payment_method": payment_method or None,
                "tax": tax if tax > 0 else None,
                "description": description or None,
                "source": current.get("source", "user_review"),
            }
            validated = validate_expense(data)
            save_result = process_expense_request(
                action="log_expense",
                expense=validated,
                ledger=ledger
            )
            st.success(save_result["message"])
            st.session_state.latest_expense = None
            st.rerun()
        except Exception as exc:
            st.error(f"Expense was not saved: {exc}")

with tab_ledger:
    records = ledger.read_all()
    if records:
        df = pd.DataFrame(records)
        st.dataframe(df, use_container_width=True, hide_index=True)
        csv_bytes = ledger.export_csv_bytes()
        st.download_button(
            "Download ledger as CSV",
            data=csv_bytes,
            file_name="expenses.csv",
            mime="text/csv"
        )
    else:
        st.info("No expenses have been saved yet.")

    st.subheader("Currency conversion")
    with st.form("currency_conversion"):
        c1, c2 = st.columns(2)
        convert_amount = c1.number_input("Amount", min_value=0.01, value=100.0)
        from_currency = c2.text_input("From currency", value="USD").upper()
        to_currency = c1.text_input("To currency", value="INR").upper()
        rate = c2.number_input(
            "Exchange rate (1 from-currency = ? to-currency)",
            min_value=0.000001,
            value=85.0,
            format="%.6f"
        )
        convert_clicked = st.form_submit_button("Convert")
    if convert_clicked:
        try:
            result = process_expense_request(
                action="convert_currency",
                amount=convert_amount,
                from_currency=from_currency,
                to_currency=to_currency,
                exchange_rate=rate
            )
            st.success(
                f"{result['original_amount']:.2f} {result['from_currency']} = "
                f"{result['converted_amount']:.2f} {result['to_currency']}"
            )
            st.caption("Exchange rate was supplied manually for this local demo.")
        except Exception as exc:
            st.error(str(exc))

with tab_usage:
    summary = tracker.get_summary()
    st.subheader("Usage summary")
    a, b, c = st.columns(3)
    a.metric("Input tokens", summary["input_tokens"])
    b.metric("Output tokens", summary["output_tokens"])
    c.metric("Total tokens", summary["total_tokens"])
    st.metric("Estimated total API cost (USD)", f"${summary['estimated_cost_usd']:.8f}")
    history = tracker.read_all()
    if history:
        st.dataframe(pd.DataFrame(history), use_container_width=True, hide_index=True)
    else:
        st.info("Token usage will appear here after API requests.")
