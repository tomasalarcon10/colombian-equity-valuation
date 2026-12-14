import json
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
import data as D  # noqa: E402
import valuation as V  # noqa: E402

P = {"revenue": 100.0, "ebit_margin0": 0.2, "growth": 0.05, "terminal_growth": 0.03, "ebit_margin": 0.2, "sales_to_capital": 2.0,
     "tax_rate": 0.3, "wacc": 0.1, "years": 10, "explicit_years": 5, "cash": 10.0, "investments": 0.0, "debt": 30.0, "minority": 0.0, "shares": 1.0}


def test_number_parsing():
    assert D.num("91.90T") == 91.9e12 and D.num("17.01%") == pytest.approx(0.1701) and D.num("-1,234") == -1234 and D.num("n/a") is None


def test_dcf_matches_closed_form_with_no_growth():
    p = {**P, "growth": 0.0, "terminal_growth": 0.0}
    r = V.dcf(p)
    assert r["ev"] == pytest.approx(100 * 0.2 * 0.7 / 0.1, rel=1e-9)
    assert r["value_per_share"] == pytest.approx(r["ev"] + 10 - 30)


def test_dcf_monotone():
    a = V.dcf(P)["value_per_share"]
    assert V.dcf({**P, "wacc": 0.12})["value_per_share"] < a < V.dcf({**P, "ebit_margin": 0.25})["value_per_share"]


def test_growth_at_roic_equal_wacc_adds_nothing_in_the_terminal_value():
    r1 = V.dcf({**P, "terminal_growth": 0.0})
    r2 = V.dcf({**P, "terminal_growth": 0.04})
    nopat11 = r1["rows"][-1][4] * (1 - 0.3)
    assert r1["pv_terminal"] == pytest.approx(nopat11 / 0.1 * 1.1 ** -10, rel=1e-9)
    assert r2["pv_terminal"] == pytest.approx(r2["rows"][-1][4] * (1 - 0.3) * 1.04 * (1 - 0.4) / 0.06 * 1.1 ** -10, rel=1e-9)


def test_residual_income_equals_book_when_roe_is_cost_of_equity():
    p = {"book_equity": 50.0, "roe0": 0.12, "roe": 0.12, "growth": 0.05, "terminal_growth": 0.04, "cost_of_equity": 0.12, "years": 10,
         "explicit_years": 5, "shares": 1.0}
    assert V.residual_income(p)["value_per_share"] == pytest.approx(50.0)


def test_solver_inverts_the_model():
    target = V.dcf({**P, "ebit_margin": 0.31})["value_per_share"]
    m = V.solve(lambda x: V.dcf({**P, "ebit_margin": x})["value_per_share"], 0.0, 0.9, target)
    assert m == pytest.approx(0.31, abs=1e-9)


@pytest.mark.skipif(not (ROOT / "outputs" / "metrics.json").exists(), reason="run src/report.py first")
def test_reported_numbers_are_consistent():
    m = json.loads((ROOT / "outputs" / "metrics.json").read_text())
    for t, r in m["companies"].items():
        s = r["scenarios"]
        assert s["bear"]["value_per_share"] < s["base"]["value_per_share"] < s["bull"]["value_per_share"]
        assert r["price"] == pytest.approx(r["market_cap"] * 1e6 / (r["base_inputs"]["shares"] * 1e6), rel=1e-9)
    mac = m["macro"]
    assert 0.05 < mac["tes_10y"] < 0.25 and mac["rating"] == "Baa3"
