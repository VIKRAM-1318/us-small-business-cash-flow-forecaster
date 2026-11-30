#!/usr/bin/env python3
"""Validate a cash-flow forecast report.

Checks that the Markdown report and the JSON report agree with each other
and with the arithmetic: month counts, closing balances, average net,
runway, and the 3-month projection. Prints
"Validation passed: 0 errors" on success, or lists every failure and
exits non-zero.

Usage:
    python3 scripts/validate_output.py --markdown <report.md> --json <report.json>
"""
import argparse
import json
import re
import sys


def main():
    p = argparse.ArgumentParser(description="Validate a cash-flow forecast report.")
    p.add_argument("--markdown", required=True)
    p.add_argument("--json", required=True)
    args = p.parse_args()
    errors = []
    try:
        with open(args.json, encoding="utf-8") as jf:
            data = json.load(jf)
    except (OSError, ValueError) as e:
        print(f"Validation failed: cannot read JSON: {e}")
        return 1
    try:
        with open(args.markdown, encoding="utf-8") as mf:
            md = mf.read()
    except OSError as e:
        print(f"Validation failed: cannot read Markdown: {e}")
        return 1

    # 1. Month rows in the history table match the JSON.
    #    Only count rows inside the "Monthly history" section, not the
    #    projection table below it.
    if "## Monthly history" not in md:
        print("Validation failed: Markdown is missing '## Monthly history' section")
        return 1
    hist_section = md.split("## Monthly history", 1)[1].split("## Next 3 months", 1)[0]
    hist_rows = re.findall(r"^\| (\d{4}-\d{2}) \|", hist_section, re.M)
    if len(hist_rows) != data["months_audited"]:
        errors.append(f"history rows in Markdown ({len(hist_rows)}) != "
                      f"months_audited in JSON ({data['months_audited']})")
    if hist_rows != [m["month"] for m in data["months"]]:
        errors.append("history months in Markdown do not match JSON month order")

    # 2. Closing balance arithmetic: each closing = previous closing + net.
    balance = None
    for i, m in enumerate(data["months"]):
        expected = m["closing_balance"]
        if i == 0:
            # First row: opening balance is not in the JSON; check net only.
            if abs((m["cash_in"] - m["cash_out"]) - m["net"]) > 0.01:
                errors.append(f"{m['month']}: net does not equal cash_in - cash_out")
        else:
            if abs((balance + m["net"]) - expected) > 0.01:
                errors.append(f"{m['month']}: closing balance does not follow "
                              f"previous closing + net")
        balance = expected
    if abs(balance - data["closing_balance"]) > 0.01:
        errors.append("final closing balance in JSON does not match last month")

    # 3. Average net over the last 3 months.
    last3 = data["months"][-3:]
    avg = sum(m["net"] for m in last3) / len(last3)
    if abs(avg - data["avg_monthly_net_last_3"]) > 0.01:
        errors.append("avg_monthly_net_last_3 does not match the last 3 months")

    # 4. Runway: closing / |avg net| when burning cash, else None.
    if data["burning_cash"]:
        expected = round(data["closing_balance"] / abs(avg), 1) \
            if data["closing_balance"] > 0 else 0.0
        if data["runway_months"] != expected:
            errors.append(f"runway_months ({data['runway_months']}) != "
                          f"closing / |avg net| ({expected})")
    elif data["runway_months"] is not None:
        errors.append("runway_months should be null when not burning cash")

    # 5. Projection: exactly 3 months, each projected net equals avg net,
    #    balances chain correctly, and the goes-negative month (if any)
    #    is the first projected month below zero.
    proj = data["projection_next_3_months"]
    if len(proj) != 3:
        errors.append(f"projection has {len(proj)} months, expected 3")
    bal = data["closing_balance"]
    first_negative = None
    for pr in proj:
        if abs(pr["projected_net"] - data["avg_monthly_net_last_3"]) > 0.01:
            errors.append(f"{pr['month']}: projected net != avg monthly net")
        bal = round(bal + pr["projected_net"], 2)
        if abs(bal - pr["projected_closing_balance"]) > 0.01:
            errors.append(f"{pr['month']}: projected balance does not chain")
        if first_negative is None and pr["projected_closing_balance"] < 0:
            first_negative = pr["month"]
    if first_negative != data["projected_goes_negative_month"]:
        errors.append("projected_goes_negative_month does not match projection")

    # 6. Key figures appear in the Markdown report.
    for needle in (f"${data['closing_balance']:,.2f}",
                   str(data["months_audited"])):
        if needle not in md:
            errors.append(f"Markdown is missing expected figure: {needle}")

    if errors:
        print(f"Validation failed: {len(errors)} error(s)")
        for e in errors:
            print(f"  - {e}")
        return 1
    print("Validation passed: 0 errors")
    return 0


if __name__ == "__main__":
    sys.exit(main())
