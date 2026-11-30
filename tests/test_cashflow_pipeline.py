"""Unit and end-to-end tests for the US Small Business Cash Flow Forecaster."""

from __future__ import annotations

import json
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import main_pipeline  # noqa: E402
import validate_output  # noqa: E402


def test_sample_input_end_to_end_and_validation(tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]) -> None:
    md_out = tmp_path / "forecast.md"
    json_out = tmp_path / "forecast.json"

    monkeypatch.setattr(
        sys,
        "argv",
        ["main_pipeline.py", "--input", str(ROOT / "sample_data" / "sample_input.csv"), "--output", str(md_out), "--json", str(json_out)],
    )
    assert main_pipeline.main() == 0
    data = json.loads(json_out.read_text(encoding="utf-8"))
    assert data["months_audited"] == 6
    assert data["closing_balance"] == 4400.0
    assert data["runway_months"] == 1.6
    assert data["projected_goes_negative_month"] == "2027-01"

    monkeypatch.setattr(
        sys,
        "argv",
        ["validate_output.py", "--markdown", str(md_out), "--json", str(json_out)],
    )
    assert validate_output.main() == 0
    captured = capsys.readouterr()
    assert "Validation passed: 0 errors" in captured.out


def test_growing_cash_reports_no_burn(tmp_path: Path) -> None:
    csv_path = tmp_path / "growing.csv"
    csv_path.write_text(
        "month,cash_in,cash_out,opening_balance\n"
        "2026-01,15000,10000,20000\n"
        "2026-02,16000,11000,\n"
        "2026-03,17000,12000,\n",
        encoding="utf-8",
    )
    rows = main_pipeline.read_rows(str(csv_path))
    result = main_pipeline.forecast(rows, low_threshold=5000.0)
    assert result["burning_cash"] is False
    assert result["runway_months"] is None
    assert result["closing_balance"] == 35000.0


def test_fractional_avg_net_projection_passes_validator(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    csv_path = tmp_path / "frac.csv"
    csv_path.write_text(
        "month,cash_in,cash_out,opening_balance\n"
        "2026-01,1000,1100,1000\n"
        "2026-02,1000,1101,\n"
        "2026-03,1000,1100,\n",
        encoding="utf-8",
    )
    md_out = tmp_path / "frac.md"
    json_out = tmp_path / "frac.json"
    monkeypatch.setattr(
        sys,
        "argv",
        ["main_pipeline.py", "--input", str(csv_path), "--output", str(md_out), "--json", str(json_out)],
    )
    assert main_pipeline.main() == 0
    monkeypatch.setattr(
        sys,
        "argv",
        ["validate_output.py", "--markdown", str(md_out), "--json", str(json_out)],
    )
    assert validate_output.main() == 0


def test_rejects_nan_and_missing_opening_balance(tmp_path: Path) -> None:
    bad_nan = tmp_path / "nan.csv"
    bad_nan.write_text("month,cash_in,cash_out,opening_balance\n2026-01,nan,100,500\n", encoding="utf-8")
    with pytest.raises(ValueError, match="finite"):
        main_pipeline.read_rows(str(bad_nan))

    no_open = tmp_path / "no_open.csv"
    no_open.write_text("month,cash_in,cash_out,opening_balance\n2026-01,100,50,\n", encoding="utf-8")
    with pytest.raises(ValueError, match="opening_balance"):
        main_pipeline.read_rows(str(no_open))


def test_validator_handles_missing_history_heading_cleanly(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    md_out = tmp_path / "bad.md"
    md_out.write_text("# Broken Report\n", encoding="utf-8")
    json_out = tmp_path / "ok.json"
    json_out.write_text((ROOT / "sample_data" / "sample_output.json").read_text(encoding="utf-8"), encoding="utf-8")

    monkeypatch.setattr(
        sys,
        "argv",
        ["validate_output.py", "--markdown", str(md_out), "--json", str(json_out)],
    )
    assert validate_output.main() == 1
