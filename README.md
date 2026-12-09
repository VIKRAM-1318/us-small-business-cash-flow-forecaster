# US Small Business Cash Flow Forecaster

How long does the cash last? Give it a simple monthly CSV and get back a runway in months, low-balance warnings, and a 3-month projection that names the month the money runs out if nothing changes.

- **Agensi:** https://agensi.io/skills/us-small-business-cash-flow-forecaster — **$15 one-time** (live since 30 Nov 2026; v1.1.0 update pending Agensi review)
- **Version:** 1.1.0
- **License:** MIT — see [LICENSE](LICENSE)
- **Uses / reviews on Agensi (checked 30 Nov 2026):** 0 uses, 0 reviews — no results are claimed here.

## Project Overview

A US small business owner, freelancer, or founder wants one number before hiring, signing a lease, or taking on an expense: how many months of cash are left. Accounting software is heavy for that question, and hand-waving a forecast is how businesses get surprised. This skill answers it deterministically: it reads a monthly cash-in / cash-out CSV, runs a small Python pipeline, and produces a forecast report — closing balance, average burn over the last 3 months, runway in months, low-balance warnings, and a next-3-months projection. The scripts are the forecast; the agent runs them, reads the output, and presents it. Nothing is estimated by hand.

## Key Features

- **Runway in months** at the current burn rate, or "no burn" when cash is growing.
- **Closing balance** at the end of the last month in the input.
- **Low-balance warnings** — months closing below $5,000 by default (configurable with `--low-threshold`).
- **3-month projection** at the last-3-months average, naming the month cash goes negative if it does.
- **Validation gate** — a separate validator script must print `Validation passed: 0 errors` before output is presented as final.
- **Local only** — reads a CSV on the machine; no bank, QuickBooks, Stripe, API, or service connection, and no credentials needed.
- **Input file never modified** — the pipeline only reads the CSV and writes new report files.

## Architecture

The skill is script-first, in five gated stages defined in `SKILL.md`:

1. **Collect input** — locate the monthly CSV (`month`, `cash_in`, `cash_out`, `opening_balance` on the first row). Gate: file exists, has a header, at least one data row, and an opening balance — otherwise report exactly what is missing and stop.
2. **Run the forecast pipeline** — `scripts/main_pipeline.py` computes closing balances, average net, runway, low-balance months, and the projection. Gate: exit code 0 and both output files exist.
3. **Validate the output** — `scripts/validate_output.py` cross-checks the Markdown report against the JSON. Gate: `Validation passed: 0 errors`.
4. **Present the forecast** — runway first, then closing balance, monthly table, then projection, in that order, with every figure traceable to the JSON.
5. **Hand over the report** — the generated `.md` and `.json` files.

Anything the skill could not verify is tagged `[ASSUMPTION]`; it never invents revenue, expenses, or balances.

## Technology Stack

- **Python 3** — stdlib only, no third-party dependencies. `scripts/main_pipeline.py` and `scripts/validate_output.py` use only the standard library.
- **Input:** CSV (`month` YYYY-MM, `cash_in`, `cash_out`, `opening_balance`).
- **Output:** Markdown report + JSON (`templates/output_template.md` defines the report shape).
- **Skill format:** Agensi skill (`SKILL.md`), runnable by any tool-using AI agent (Claude Code, Cursor, ChatGPT, etc.) — the instructions are explicit steps, not model-specific suggestions.

## Repository Structure

```text
us-small-business-cash-flow-forecaster/
├── SKILL.md                  # The Agensi skill: rules, workflow, gates
├── README.md                 # This file
├── LICENSE                   # MIT
├── CHANGELOG.md              # Version history
├── scripts/
│   ├── main_pipeline.py      # Forecast pipeline (stdlib-only Python)
│   └── validate_output.py    # Output validator
├── sample_data/
│   ├── sample_input.csv      # Demo input: fictional Austin bakery, Jun–Nov 2026
│   ├── sample_output.md      # Report produced from the demo input
│   └── sample_output.json    # Machine-readable output for the demo input
├── references/
│   ├── decision_matrix.md    # When this skill is / is not the right tool
│   └── failure_modes.md      # Known failure modes and how each is handled
├── templates/
│   └── output_template.md    # Shape of the generated forecast report
└── assets/
    ├── proof-1-cashflow-run.png       # Real terminal run (see Screenshots)
    ├── proof-2-cashflow-report.png    # Real report table
    └── proof-3-validation.png         # Real validator output
```

## Installation and Configuration

No installation beyond Python 3 — there are no dependencies to install and no environment variables, API keys, or accounts.

```bash
git clone https://github.com/VIKRAM-1318/us-small-business-cash-flow-forecaster.git
cd us-small-business-cash-flow-forecaster
python3 --version   # Python 3 required; scripts are stdlib-only
```

No `.env` file exists or is needed. No credentials are read anywhere in the code.

## Usage

Run the pipeline on your own CSV, then validate the output:

```bash
python3 scripts/main_pipeline.py --input <input.csv> --output forecast.md --json forecast.json
python3 scripts/validate_output.py --markdown forecast.md --json forecast.json
```

Optional: `--low-threshold <dollars>` sets the low-balance warning line (default 5000).

Try it immediately with the bundled demo input (fictional data — a made-up Austin, TX bakery, Example Bakery LLC, June–November 2026):

```bash
python3 scripts/main_pipeline.py --input sample_data/sample_input.csv --output forecast.md --json forecast.json
python3 scripts/validate_output.py --markdown forecast.md --json forecast.json
```

### Verified sample run

Re-run 30 Nov 2026 from `sample_data/sample_input.csv` (fictional data only):

- 6 months audited, closing balance **$4,400.00**
- Average monthly net (last 3 months): **−$2,800.00**
- Runway: **1.6 months**
- Low-balance month: **2026-11**
- Projection: December 2026 $1,600.00, then **cash runs out in January 2027** if nothing changes
- Validator: `Validation passed: 0 errors`

| Month | Cash in | Cash out | Net | Closing balance |
|---|---|---|---|---|
| 2026-06 | $12,400.00 | $13,800.00 | −$1,400.00 | $16,600.00 |
| 2026-07 | $11,800.00 | $14,200.00 | −$2,400.00 | $14,200.00 |
| 2026-08 | $13,100.00 | $14,500.00 | −$1,400.00 | $12,800.00 |
| 2026-09 | $10,900.00 | $13,900.00 | −$3,000.00 | $9,800.00 |
| 2026-10 | $12,200.00 | $14,100.00 | −$1,900.00 | $7,900.00 |
| 2026-11 | $11,500.00 | $15,000.00 | −$3,500.00 | $4,400.00 |

## Screenshots / Visuals

All three images are real output from the verified run on 30 Nov 2026 — not mockups.

![Real terminal run: 6 months audited, $4,400.00 closing balance, 1.6 months runway](assets/proof-1-cashflow-run.png)

![Real report table: monthly history and the projection to January 2027](assets/proof-2-cashflow-report.png)

![Real validator output: Validation passed, 0 errors](assets/proof-3-validation.png)

## Testing

There is no test suite with mocks — the verification is the real pipeline run plus the validator:

```bash
python3 -m py_compile scripts/main_pipeline.py scripts/validate_output.py
python3 scripts/main_pipeline.py --input sample_data/sample_input.csv --output /tmp/cf.md --json /tmp/cf.json
python3 scripts/validate_output.py --markdown /tmp/cf.md --json /tmp/cf.json
# Expected: "Months audited: 6", "Closing balance: $4,400.00", "Runway: 1.6 months",
#           then "Validation passed: 0 errors"
```

Two extra checks verified during development: a growing-cash business correctly reports "no burn", and a CSV missing `opening_balance` fails cleanly with exit code 1. One real bug found and fixed during testing: a projection rounding drift in the growing-cash case (see `CHANGELOG.md`).

## Security

- No network access, no credentials, no API keys. The scripts read one local CSV and write two local report files.
- No `eval`/`exec` on untrusted input — CSV cell values are parsed as numbers/dates only, never executed, and no shell commands are constructed from CSV content.
- No CSV content leaves the machine. The input file is never modified.

## Limitations and Future Development

- The projection is a straight-line extrapolation — it assumes the last 3 months repeat. A big sale, a seasonal swing, or a new expense breaks it.
- Not tax advice, not bookkeeping, not an accounting certification. Have a CPA review before tax, payroll, or loan decisions.
- It forecasts cash, not profit: no invoices owed, bills due, depreciation, or non-cash items.
- No live bank, QuickBooks, or Stripe connection — local CSV only, by design.
- Future work: seasonal adjustment, per-category cash-in/out breakdown, and a plain-English "what changes the runway most" sensitivity note. None of these exist yet — do not treat them as features.

## License

MIT — see [LICENSE](LICENSE).

