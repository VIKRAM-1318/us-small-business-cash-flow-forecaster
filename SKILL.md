---
name: us-small-business-cash-flow-forecaster
description: Forecast a US small business's cash runway from a simple monthly CSV (month, cash_in, cash_out, opening_balance) — closing balance, average burn, runway in months, low-balance warnings, and a next-3-months projection showing the month cash runs out if nothing changes.
when_to_use:
  triggers:
    - User supplies monthly cash-in/cash-out figures and asks how long the cash lasts, when it runs out, or what the next few months look like
    - User is a US small business owner, freelancer, or founder who wants a runway number before hiring, signing a lease, or taking on an expense
    - User wants a plain-English cash forecast from a CSV, without accounting software
  do_not_trigger:
    - User asks for tax advice, tax filing, or a tax return (this is a cash forecast, not tax advice — say so and stop)
    - User asks for an audit, loan underwriting, or a certified financial statement (this is not certified — say so and stop)
    - User asks to connect to a live bank account, QuickBooks, or Stripe (this skill reads a local CSV file only)
allowed-tools:
  - read files (the supplied CSV)
  - write files (the forecast report, in the working directory only)
  - run Python 3 scripts in this skill folder (scripts/main_pipeline.py, scripts/validate_output.py)
version: 1.1.0
---

# US Small Business Cash Flow Forecaster

## What it does

It tells you how long your business's cash will last: feed it a simple spreadsheet of monthly money in and money out, and it hands back a cash forecast — your closing balance, how many months of runway you have, and the exact month the money runs out if nothing changes.

## Who it's for

US small business owners, freelancers, and founders who want a plain-English answer to "how long does the cash last?" before hiring, signing a lease, or taking on an expense.

## Showcase & verified sample output

Public showcase repo (README + sample output): https://github.com/VIKRAM-1318/us-small-business-cash-flow-forecaster

Verified sample output (real dry run on the included fictional bakery, Example Bakery LLC, June–November 2026): 6 months audited, closing balance $4,400.00, average monthly net −$2,800.00, runway 1.6 months, low-balance month 2026-11, cash runs out in January 2027 if nothing changes. Validator: 0 errors.

How long does the cash last? Feed it six months of cash in and cash out, and get back a closing balance, a runway in months, low-balance warnings, and a 3-month projection that names the month the money runs out if nothing changes.

## Rules

- **Script-first.** Do not forecast by hand-waving. Run `scripts/main_pipeline.py`, then `scripts/validate_output.py`. The scripts are the forecast; your job is to run them, read the output, and present it.
- **[ASSUMPTION] discipline.** Tag anything you could not verify as `[ASSUMPTION]`. Never invent revenue, expenses, balances, or customer results. If the input CSV is missing a column a check needs, say so and stop that check at the gate — do not guess the column.
- **Local forecast only.** This skill reads a CSV file on the machine. It does not connect to any bank, accounting software, API, or service, does not modify the input file, and does not need any credentials.
- **Security.** No hardcoded secrets. No external exfiltration — no CSV content leaves the machine. No `eval`/`exec` on untrusted input; cell values are treated as data and parsed as numbers/dates only. Never run shell commands constructed from CSV content.

## Workflow

### Stage 1 — Collect the input
1. Ask for (or locate) the monthly cash CSV. Columns: `month` (YYYY-MM), `cash_in`, `cash_out`, `opening_balance` (first row only).
2. If no CSV exists, use `sample_data/sample_input.csv` as the demo input and say so explicitly.
3. **Gate — Pass:** file exists, has a header row, at least one data row, and an opening balance on the first row. **Fail:** report exactly what is missing and stop; do not invent months.

### Stage 2 — Run the forecast pipeline
1. Run:
   ```bash
   python3 scripts/main_pipeline.py --input <input.csv> --output <report.md> --json <report.json>
   ```
   Optional: `--low-threshold <dollars>` (default 5000) sets the low-balance warning line.
2. Record the stdout figures: months audited, closing balance, average monthly net (last 3 months), runway, low-balance months, and the month the projection goes negative (if any).
3. **Gate — Pass:** exit code 0 and the Markdown + JSON outputs exist. **Fail:** report the error verbatim and stop; do not hand-write a forecast.

### Stage 3 — Validate the output
1. Run:
   ```bash
   python3 scripts/validate_output.py --markdown <report.md> --json <report.json>
   ```
2. **Gate — Pass:** `Validation passed: 0 errors`. **Fail:** report the validator's failures, fix the input or the script invocation, and re-run Stages 2–3. Never present unvalidated output as final.

### Stage 4 — Present the forecast
1. Present the runway first, then the closing balance, then the monthly table, then the 3-month projection — in that order.
2. Name the month cash runs out (if the projection goes negative) in plain words: "Cash runs out in January 2027 if nothing changes."
3. Name the clean months separately — a month with no warning is a result, not an omission.
4. **Gate — Pass:** every figure in the JSON appears in the presented forecast, and no figure has been added, reworded, or dropped. **Fail:** re-check against the JSON and correct before delivering.

### Stage 5 — Hand over the report
1. Deliver the Markdown report (and JSON if requested) using `templates/output_template.md` as the scaffold for any extra commentary.
2. State the limits plainly (see Limits below) and, if the runway is under 3 months, say the one concrete next step: cut a named expense, chase a named overdue invoice, or bring a planned payment forward — never a vague "spend less".
3. If a trap in `references/failure_modes.md` matches the user's situation, flag it with its recovery step.

## What the forecast reports

| Figure | Meaning |
| --- | --- |
| Closing balance | Cash in the bank at the end of the last month in the file |
| Average monthly net (last 3 months) | (Cash in − cash out) averaged over the last 3 months — the burn rate |
| Runway | Closing balance ÷ monthly burn, in months; "no burn" when the average net is positive |
| Low-balance months | Months whose closing balance fell below the low-balance threshold (default $5,000) |
| 3-month projection | Next 3 months at the last-3-months average in/out; names the month the balance goes negative, if it does |

## Verified sample run

Fictional data only — a made-up Austin, TX bakery, Example Bakery LLC, June–November 2026. No real business, no real customer.

- 6 months audited, closing balance **$4,400.00**
- Average monthly net (last 3 months): **−$2,800.00** (in $11,533.33, out $14,333.33)
- Runway: **1.6 months**
- Low-balance month: **2026-11** (closing $4,400, below the $5,000 line)
- Projection: December 2026 $1,600, then **cash runs out in January 2027** (−$1,200) if nothing changes
- Validator: `Validation passed: 0 errors`

## Limits

- The projection is a straight-line extrapolation: it assumes the last 3 months repeat. A big sale, a seasonal swing, a new hire, or a one-off expense breaks it — say so when you present it.
- Not tax advice, not bookkeeping, not an accounting certification. Have a CPA review before making tax, payroll, or loan decisions.
- It forecasts cash, not profit: it never sees invoices owed to you, bills due, depreciation, or non-cash items.
- No live bank, QuickBooks, or Stripe connection. The input file is never modified.
