# Smart Receipt & Expense Triage Assistant

AI-based receipt processing and expense automation using a multimodal LLM, structured output, Python validation and local tools.

## Features
- Receipt/invoice image and text expense extraction
- Pydantic-validated structured data
- Review-before-save Streamlit workflow
- Local Python tools for expense logging and currency conversion
- JSON and CSV expense ledger
- Streaming confirmation response (Responses API)
- Per-request token and estimated cost tracking

## Setup (Windows / VS Code)
1. Create and activate a virtual environment:
   ```bash
   python -m venv venv
   venv\Scripts\activate
   ```
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
3. Copy `.env.example` to `.env` and set `OPENAI_API_KEY`.
4. Review model and token pricing values in `.env`.
5. Run:
   ```bash
   streamlit run app.py
   ```

## Run tests
```bash
pytest -q
```

## Notes
- The currency converter uses an explicitly supplied exchange rate; it does not fetch live rates.
- Model pricing is configurable. Update it to match the selected model's current provider pricing.
- A user reviews extracted fields before saving. This reduces incorrect financial records.
- RAG, embeddings and a vector database are intentionally not part of the core receipt-processing requirement.
