# OpenFinance Toolkit

A lightweight, open-source Python toolkit for repeatable finance calculations, transparent schedules and ledger reconciliation. The project is an early-stage implementation intended for learning and prototyping, not a production accounting system.

## Features

| Module | What it does |
| --- | --- |
| Loan calculator | Fixed-rate EMI, extra principal, total interest and monthly amortization |
| Lease accounting | Fixed contractual payments, scheduled rent escalation, advance/arrears timing, liability and ROU roll-forwards |
| Refundable deposit | Present value and effective-interest accretion to face value |
| Reconciliation | CSV/XLSX imports, exact reference matching, amount tolerance, missing references and duplicate review |
| Financial ratios | Ten liquidity, leverage, profitability and efficiency measures |
| Streamlit UI | Interactive inputs, charts and Excel exports |

## Run locally

Python 3.10–3.12 recommended. From the project root:

```bash
python -m venv .venv
# macOS/Linux:
source .venv/bin/activate
# Windows PowerShell (instead):
# .venv\Scripts\Activate.ps1

python -m pip install -r requirements.txt
python -m unittest -v
python -m streamlit run app.py
```

Open the local URL shown in the terminal. The app works with synthetic sample data immediately and does not require API keys. It does not intentionally transmit files to external services; if deployed on a server, uploads are processed on that server. Do not upload confidential ledgers to a public deployment.

## Use the Python API

```python
from loan_calculator import loan_schedule
from lease_accounting import lease_schedule

loan = loan_schedule(100000, 12, 12)
print(round(loan["emi"], 2))  # 8884.88
print(loan["schedule"].head())

lease = lease_schedule(50000, 36, 9, escalation_pct=5)
print(lease["initial_liability"])
print(lease["schedule"].tail())
```

Rates are annual percentages (12 means 12%, not 0.12). All inputs and outputs use consistent currency units; selecting a currency label does not convert amounts.

## Sample reconciliation

Use the included synthetic `sample_ledger.csv` and `sample_bank.csv`, or download their XLSX equivalents from the reconciliation page. The app accepts first-sheet XLSX tables or CSV files, with headers in row 1. Select a reference and an amount column per file, using comparable sign conventions and currency. Blank references and invalid amounts produce explicit validation errors.

The expected result includes two matched references, one amount mismatch, one duplicate review, one ledger-only and one statement-only reference. Left less right totals -399. Duplicate reference amounts are grouped to make totals traceable, not treated as individually matched.

## Repository contents

- `app.py` — Streamlit application
- `loan_calculator.py` — EMI and amortization functions
- `lease_accounting.py` — lessee schedule and refundable deposit functions
- `reconciliation.py` — input, matching and XLSX export
- `financial_ratios.py` — ratio functions
- `sample_ledger.csv`, `sample_bank.csv` — fictitious input examples
- `test_toolkit.py`, `test_app.py` — automated standard-library unittest suite
- `METHODS.md` — formulas, examples and limitations
- `CONTRIBUTING.md` — contribution guide
- `MOBILE_UPLOAD.md` — upload and run instructions
- `LICENSE` — MIT license

## Roadmap

- Lease modifications, remeasurements and dated irregular payments
- Transaction-level duplicate matching and multi-sheet comparisons
- More reconciliation diagnostics and audit-friendly export controls
- Additional tests and examples for accounting edge cases

## Status and limitations

This is an initial prototype, not an audited financial product. Calculations use floating-point numbers internally; displayed/exported values are rounded. Read METHODS.md and review calculations against the relevant agreement and applicable accounting framework before use. No tax, FX, changing interest rates, credit losses, journal posting or statutory reporting are performed. No adoption, download counts, external contributions, or user impact are asserted.

Contributions and issues are welcome. See CONTRIBUTING.md.
