# CivicPulse – Public Demonstration

This is a **separate public-demo application**. It is not the actual VUVL analysis environment.

## Data protection
- `data/synthetic_dockets.csv` contains 1,800 entirely synthetic demonstration rows.
- Docket identifiers use the `DEMO-` prefix.
- Service-area and category names are fictional.
- No actual VUVL CSV/Parquet files, DuckDB databases, consumer details, or real operational metrics are included.
- The dashboard displays a persistent synthetic-data disclaimer.

## Run locally (Windows PowerShell)

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
streamlit run app.py
```

## Regenerate the synthetic dataset

```powershell
python generate_synthetic_data.py
```

## Deploy
Deploy this folder as its own Streamlit Community Cloud app. Select `app.py` as the entry point and use this folder's `requirements.txt`. Do not deploy the original VUVL project root or copy any actual project data into this folder.

**Publishing condition:** obtain LogicVeda confirmation that a synthetic-data public demonstration is acceptable before making this app publicly available.
