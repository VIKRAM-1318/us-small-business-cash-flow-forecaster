# US Small Business Cash Flow Forecaster

How long does the cash last? Give it a simple monthly CSV and get back a runway in months, low-balance warnings, and a 3-month projection that names the month the money runs out if nothing changes.

**Agensi:** https://agensi.io/skills/us-small-business-cash-flow-forecaster — $15 one-time
**GitHub:** https://github.com/VIKRAM-1318/us-small-business-cash-flow-forecaster

## What it does

Reads a CSV with `month`, `cash_in`, `cash_out`, `opening_balance` and reports:

- Closing balance at the end of the last month
- Average monthly net over the last 3 months (the burn rate)
- Runway in months at the current burn (or "no burn" when cash is growing)
- Low-balance months (closing balance below $5,000 by default, configurable)
- A next-3-months projection at the last-3-months average, naming the month cash goes negative

Script-first, stdlib-only Python. No network, no credentials, nothing leaves your machine, input file never modified.

## Quick start

```bash
python3 scripts/main_pipeline.py --input sample_data/sample_input.csv \
  --output forecast.md --json forecast.json
python3 scripts/validate_output.py --markdown forecast.md --json forecast.json
```

## Verified sample run

Fictional data only — a made-up Austin, TX bakery, Example Bakery LLC, June–November 2026.

- 6 months audited, closing balance **$4,400.00**
- Average monthly net (last 3 months): **−$2,800.00**
- Runway: **1.6 months**
- Low-balance month: **2026-11**
- Projection: December 2026 $1,600, then **cash runs out in January 2027** if nothing changes
- Validator: `Validation passed: 0 errors`

## Limits

- The projection is a straight-line extrapolation — it assumes the last 3 months repeat. A big sale, a seasonal swing, or a new expense breaks it.
- Not tax advice, not bookkeeping, not an accounting certification. Have a CPA review before tax, payroll, or loan decisions.
- It forecasts cash, not profit: no invoices owed, bills due, depreciation, or non-cash items.
- No live bank, QuickBooks, or Stripe connection.

## License

MIT — see LICENSE.
