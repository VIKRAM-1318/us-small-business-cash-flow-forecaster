# US Small Business Cash Flow Forecaster

Calculate cash runway in months, closing balances, low-balance warnings, and a 3-month projection from a simple monthly CSV — validated by an independent arithmetic gate.

- **Registry:** [agensi.io/skills/us-small-business-cash-flow-forecaster](https://agensi.io/skills/us-small-business-cash-flow-forecaster) — **$15 one-time**
- **Version:** `1.0.0` · **License:** [LICENSE](LICENSE) (MIT)

---

## Project Overview

Before hiring, signing a lease, or taking on recurring spend, small business owners and founders need one clear number: how many months of cash remain at the current burn rate.

This repository provides a deterministic, stdlib-only Python pipeline (`scripts/main_pipeline.py`) and an independent cross-check validator (`scripts/validate_output.py`). It reads a local monthly CSV (`month`, `cash_in`, `cash_out`, `opening_balance`), computes monthly net cash flow and closing balances, calculates runway over the last 3 months, flags low-balance months, and projects the next 3 months.

---

## Key Features

- **Runway calculation** — `closing_balance / |avg_net|` when burning cash, or `"no burn — balance is growing"` when cash-flow positive.
- **Configurable low-balance warnings** — flags months closing below `--low-threshold` (default `$5,000`).
- **3-month straight-line projection** — projects the next 3 months at the trailing 3-month average and identifies the exact month cash goes negative if nothing changes.
- **Independent validation gate** — `scripts/validate_output.py` cross-checks Markdown tables against JSON totals, closing-balance chaining, runway math, and projection chaining (`Validation passed: 0 errors`).
- **Local-only, stdlib-only** — zero external dependencies, zero bank/API connections, and the input CSV is never modified.

---

## Architecture

```mermaid
flowchart LR
    A["Monthly CSV (month, cash_in, cash_out, opening_balance)"] --> B["Stage 1: Intake & Finite-Number Check"]
    B --> C["Stage 2: main_pipeline.py (Runway & 3-Mo Projection)"]
    C --> D["forecast.md + forecast.json"]
    D --> E["Stage 3: validate_output.py (Cross-Check Gate)"]
    E -->|"0 errors"| F["Verified Forecast Report"]
    E -->|"Mismatch"| X["Halt with Validation Errors"]
```

---

## Cash Flow & Runway Console Preview

```text
┌──────────────────────────────────────────────────────────────────────────────┐
│ US SMALL BUSINESS CASH FLOW FORECASTER              Sample: Example Bakery   │
│ Closing Balance: $4,400.00  |  Avg Net (3M): -$2,800.00  |  Runway: 1.6 mos  │
│ Low-Balance Months (< $5,000): 2026-11  |  Cash Runs Out: 2027-01            │
├─────────┬────────────┬────────────┬─────────────┬─────────────────┬──────────┤
│ Month   │ Cash In    │ Cash Out   │ Net         │ Closing Balance │ Warning  │
├─────────┼────────────┼────────────┼─────────────┼─────────────────┼──────────┤
│ 2026-06 │ $12,400.00 │ $13,800.00 │  -$1,400.00 │      $16,600.00 │          │
│ 2026-07 │ $11,800.00 │ $14,200.00 │  -$2,400.00 │      $14,200.00 │          │
│ 2026-08 │ $13,100.00 │ $14,500.00 │  -$1,400.00 │      $12,800.00 │          │
│ 2026-09 │ $10,900.00 │ $13,900.00 │  -$3,000.00 │       $9,800.00 │          │
│ 2026-10 │ $12,200.00 │ $14,100.00 │  -$1,900.00 │       $7,900.00 │          │
│ 2026-11 │ $11,500.00 │ $15,000.00 │  -$3,500.00 │       $4,400.00 │ LOW BAL  │
└─────────┴────────────┴────────────┴─────────────┴─────────────────┴──────────┘
  Validator: Validation passed: 0 errors
```

---

## Repository Structure

```text
us-small-business-cash-flow-forecaster/
├── SKILL.md                        # Gated workflow & [ASSUMPTION] rules
├── README.md                       # Project documentation
├── CHANGELOG.md                    # Version history
├── LICENSE                         # MIT License
├── .gitignore
├── scripts/
│   ├── main_pipeline.py            # Stdlib-only cash-flow & runway CLI
│   └── validate_output.py          # Independent Markdown/JSON cross-check validator
├── tests/
│   └── test_cashflow_pipeline.py   # Automated unit & end-to-end tests (pytest)
├── sample_data/
│   ├── sample_input.csv            # Fictional Austin bakery (Jun–Nov 2026)
│   ├── sample_output.md            # Generated Markdown report
│   └── sample_output.json          # Generated JSON report
├── references/
│   ├── decision_matrix.md
│   └── failure_modes.md
├── templates/
│   └── output_template.md
└── assets/
    ├── proof-1-cashflow-run.png
    ├── proof-2-cashflow-report.png
    └── proof-3-validation.png
```

---

## Setup & Usage

Requires **Python 3.10+** (standard library only; `pytest` optional for running tests).

```bash
python scripts/main_pipeline.py \
  --input sample_data/sample_input.csv \
  --output forecast.md \
  --json forecast.json \
  --low-threshold 5000

python scripts/validate_output.py --markdown forecast.md --json forecast.json
```

---

## Testing

```bash
python -m py_compile scripts/main_pipeline.py scripts/validate_output.py tests/test_cashflow_pipeline.py
pytest -v
```

All 5 tests in `tests/test_cashflow_pipeline.py` verify end-to-end execution + validation on `sample_input.csv`, growing-cash ("no burn") handling, fractional average-net rounding consistency, rejection of `NaN` / missing `opening_balance`, and clean error reporting when Markdown headings are missing.

---

## Screenshots

![Real terminal run: 6 months audited, $4,400.00 closing balance, 1.6 months runway](assets/proof-1-cashflow-run.png)

![Real report table: monthly history and projection to January 2027](assets/proof-2-cashflow-report.png)

![Real validator output: Validation passed, 0 errors](assets/proof-3-validation.png)

---

## Security & Limits

- **Local CSV only:** no network access, no credentials, no `eval`/`exec`, and input files are never modified.
- **Straight-line extrapolation:** assumes the last 3 months repeat; not tax advice or accounting certification.

---

## License

MIT — see [LICENSE](LICENSE).
