# AI Personal Finance Manager

This repository contains a Streamlit-based AI Personal Finance Manager project skeleton.
It includes Google Sheets integration, LLM categorization placeholder, recurring detection,
Prophet-based prediction, savings projection, and an assistant wrapper.

**Important**: Replace credentials in `.streamlit/secrets.toml` before running.

## Quick start (local)

1. Create and activate a Python virtual environment.
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
3. Put your Google service account JSON path in `.streamlit/secrets.toml` and set `sheets_id`.
4. Run the Streamlit app:
   ```bash
   streamlit run src/app.py
   ```

## Project structure
See the provided file layout. The `data/simulated_transactions.csv` contains example transactions.
