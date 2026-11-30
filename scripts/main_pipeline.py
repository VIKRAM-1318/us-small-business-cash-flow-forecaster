#!/usr/bin/env python3
"""US Small Business Cash Flow Forecaster — main pipeline.

Reads a simple monthly cash-flow CSV and writes a forecast report
(Markdown + JSON). Stdlib only. No network, no credentials, no writes
to the input file.

Input CSV columns (header row required):
    month            YYYY-MM, e.g. 2026-06
    cash_in          dollars received that month
    cash_out         dollars spent that month
    opening_balance  dollars in the bank at the start of the FIRST month
                     only (leave blank on later rows)

What it computes, per month: net cash flow, closing balance.
From the last 3 months: average monthly net, average cash in/out.
Runway: if the average net is negative, closing_balance / |avg net|,
i.e. how many months until the balance hits zero at the current burn.
Low-balance warnings: any month whose closing balance is below the
--low-threshold (default $5,000).
Projection: the next 3 months, assuming cash in/out continue at their
last-3-months average. The projection is a straight-line extrapolation,
not a prediction — it shows what happens if nothing changes.

Usage:
    python3 scripts/main_pipeline.py --input <input.csv> \
        --output <report.md> --json <report.json> \
        [--low-threshold 5000]
"""
import argparse
import csv
import json
import math
import sys
from datetime import date
from pathlib import Path


def parse_args():
    p = argparse.ArgumentParser(description="Forecast cash flow from a monthly CSV.")
    p.add_argument("--input", required=True, help="Input CSV file")
    p.add_argument("--output", required=True, help="Markdown report to write")
    p.add_argument("--json", required=True, help="JSON report to write")
    p.add_argument("--low-threshold", type=float, default=5000.0,
                   help="Closing balance below this triggers a warning (default 5000)")
    return p.parse_args()


def money(x):
    return f"${x:,.2f}"


def _parse_finite_float(value, field_name, row_num):
    try:
        parsed = float(value)
    except (TypeError, ValueError):
        raise ValueError(f"Row {row_num}: {field_name} must be a number")
    if not math.isfinite(parsed):
        raise ValueError(f"Row {row_num}: {field_name} must be finite")
    return parsed


def read_rows(path):
    with open(path, newline="", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        required = {"month", "cash_in", "cash_out"}
        missing = required - set(reader.fieldnames or [])
        if missing:
            raise ValueError(f"Missing required column(s): {', '.join(sorted(missing))}")
        rows = []
        for i, raw in enumerate(reader, start=2):
            month = (raw.get("month") or "").strip()
            try:
                y, m = month.split("-")
                date(int(y), int(m), 1)
            except Exception:
                raise ValueError(f"Row {i}: month '{month}' is not YYYY-MM")
            cash_in = _parse_finite_float(raw.get("cash_in"), "cash_in", i)
            cash_out = _parse_finite_float(raw.get("cash_out"), "cash_out", i)
            opening = (raw.get("opening_balance") or "").strip()
            opening_balance = _parse_finite_float(opening, "opening_balance", i) if opening else None
            if i == 2 and opening_balance is None:
                raise ValueError("Row 2: opening_balance is required on the first data row")
            rows.append({"month": month, "cash_in": cash_in,
                         "cash_out": cash_out, "opening_balance": opening_balance})
    if not rows:
        raise ValueError("Input CSV has no data rows")
    return rows


def forecast(rows, low_threshold):
    balance = rows[0]["opening_balance"]
    months = []
    for r in rows:
        net = r["cash_in"] - r["cash_out"]
        closing = balance + net
        months.append({"month": r["month"], "cash_in": r["cash_in"],
                       "cash_out": r["cash_out"], "net": round(net, 2),
                       "closing_balance": round(closing, 2),
                       "low_balance": closing < low_threshold})
        balance = closing
    last3 = months[-3:]
    avg_net = sum(m["net"] for m in last3) / len(last3)
    avg_in = sum(m["cash_in"] for m in last3) / len(last3)
    avg_out = sum(m["cash_out"] for m in last3) / len(last3)
    closing = months[-1]["closing_balance"]
    if avg_net < 0:
        runway_months = closing / abs(avg_net) if closing > 0 else 0.0
    else:
        runway_months = None  # balance growing; no runway limit
    warnings = [m["month"] for m in months if m["low_balance"]]
    # Next-3-month projection at the last-3-months average.
    projection = []
    y, m = map(int, months[-1]["month"].split("-"))
    rounded_avg_net = round(avg_net, 2)
    bal = closing
    for _ in range(3):
        m += 1
        if m == 13:
            m, y = 1, y + 1
        bal = round(bal + rounded_avg_net, 2)
        projection.append({"month": f"{y:04d}-{m:02d}",
                           "projected_cash_in": round(avg_in, 2),
                           "projected_cash_out": round(avg_out, 2),
                           "projected_net": rounded_avg_net,
                           "projected_closing_balance": round(bal, 2),
                           "low_balance": bal < low_threshold})
    goes_negative = next((p["month"] for p in projection
                          if p["projected_closing_balance"] < 0), None)
    return {
        "months_audited": len(months),
        "months": months,
        "last_month": months[-1]["month"],
        "closing_balance": closing,
        "avg_monthly_net_last_3": round(avg_net, 2),
        "avg_cash_in_last_3": round(avg_in, 2),
        "avg_cash_out_last_3": round(avg_out, 2),
        "runway_months": round(runway_months, 1) if runway_months is not None else None,
        "burning_cash": avg_net < 0,
        "low_balance_months": warnings,
        "low_threshold": low_threshold,
        "projection_next_3_months": projection,
        "projected_goes_negative_month": goes_negative,
    }


def render_markdown(result):
    lines = ["# Cash Flow Forecast Report", ""]
    lines.append(f"Months audited: **{result['months_audited']}** "
                 f"(through {result['last_month']}).")
    lines.append(f"Closing balance: **{money(result['closing_balance'])}**.")
    lines.append(f"Average monthly net (last 3 months): "
                 f"**{money(result['avg_monthly_net_last_3'])}** "
                 f"(in {money(result['avg_cash_in_last_3'])}, "
                 f"out {money(result['avg_cash_out_last_3'])}).")
    if result["burning_cash"]:
        lines.append(f"Runway: **{result['runway_months']} months** "
                     f"at the current burn rate.")
    else:
        lines.append("Runway: **no burn — balance is growing**.")
    lines.append("")
    lines.append("## Monthly history")
    lines.append("")
    lines.append("| Month | Cash in | Cash out | Net | Closing balance | Warning |")
    lines.append("|---|---|---|---|---|---|")
    for m in result["months"]:
        warn = "LOW BALANCE" if m["low_balance"] else ""
        lines.append(f"| {m['month']} | {money(m['cash_in'])} | {money(m['cash_out'])} "
                     f"| {money(m['net'])} | {money(m['closing_balance'])} | {warn} |")
    lines.append("")
    lines.append("## Next 3 months (projection)")
    lines.append("")
    lines.append("Straight-line projection: cash in/out continue at their "
                 "last-3-months average. This shows what happens if nothing changes.")
    lines.append("")
    lines.append("| Month | Projected in | Projected out | Projected net | Projected balance | Warning |")
    lines.append("|---|---|---|---|---|---|")
    for p in result["projection_next_3_months"]:
        warn = "LOW BALANCE" if p["low_balance"] else ""
        lines.append(f"| {p['month']} | {money(p['projected_cash_in'])} | "
                     f"{money(p['projected_cash_out'])} | {money(p['projected_net'])} | "
                     f"{money(p['projected_closing_balance'])} | {warn} |")
    lines.append("")
    if result["projected_goes_negative_month"]:
        lines.append(f"**Cash runs out in {result['projected_goes_negative_month']} "
                     f"if nothing changes.**")
    if result["low_balance_months"]:
        lines.append("Low-balance months in history: "
                     + ", ".join(result["low_balance_months"]) + ".")
    lines.append("")
    lines.append("## Limits")
    lines.append("")
    lines.append("- Projection assumes the last 3 months repeat; a big sale, a "
                 "seasonal swing, or a new expense breaks it.")
    lines.append("- Not tax advice and not an accounting certification. "
                 "Have a CPA review before making tax or payroll decisions.")
    return "\n".join(lines) + "\n"


def main():
    args = parse_args()
    if not math.isfinite(args.low_threshold):
        print("Error: --low-threshold must be finite", file=sys.stderr)
        return 1
    try:
        rows = read_rows(args.input)
    except (OSError, ValueError) as e:
        print(f"Error: {e}", file=sys.stderr)
        return 1
    result = forecast(rows, args.low_threshold)
    out_path = Path(args.output)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(render_markdown(result), encoding="utf-8")
    json_path = Path(args.json)
    json_path.parent.mkdir(parents=True, exist_ok=True)
    json_path.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(f"Months audited: {result['months_audited']}")
    print(f"Closing balance: {money(result['closing_balance'])}")
    print(f"Average monthly net (last 3): {money(result['avg_monthly_net_last_3'])}")
    if result["burning_cash"]:
        print(f"Runway: {result['runway_months']} months")
    else:
        print("Runway: no burn — balance is growing")
    print(f"Low-balance months: {', '.join(result['low_balance_months']) or 'none'}")
    if result["projected_goes_negative_month"]:
        print(f"Projected to go negative: {result['projected_goes_negative_month']}")
    print(f"Report written: {args.output}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
