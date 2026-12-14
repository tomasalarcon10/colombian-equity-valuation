"""Builds the valuation of the four companies: python src/report.py

Writes outputs/metrics.json (every number in the README), outputs/model.json (inputs for the app), the app, the parity
cases and the charts."""
from __future__ import annotations

import json
import math
from pathlib import Path

import numpy as np

import data as D
import valuation as V

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "outputs"
STATEMENT_LINES = {
    "income-statement": ["Revenue", "Revenues Before Loan Losses", "Net Interest Income", "Provision for Loan Losses", "Gross Profit",
                         "Operating Income", "Interest Expense", "Earnings From Equity Investments", "Income (Loss) on Equity Investments",
                         "Pretax Income", "Income Tax Expense", "Minority Interest in Earnings", "Net Income", "EPS (Basic)"],
    "balance-sheet": ["Cash & Equivalents", "Net Loans", "Total Current Assets", "Property, Plant & Equipment", "Long-Term Investments",
                      "Total Assets", "Total Deposits", "Total Debt", "Total Liabilities", "Minority Interest", "Total Common Equity"],
    "cash-flow-statement": ["Operating Cash Flow", "Capital Expenditures", "Depreciation & Amortization", "Investing Cash Flow",
                            "Common Dividends Paid", "Net Debt Issued (Repaid)", "Financing Cash Flow", "Free Cash Flow"],
}


def clean(o):
    if isinstance(o, dict):
        return {str(k): clean(v) for k, v in o.items()}
    if isinstance(o, (list, tuple)):
        return [clean(v) for v in o]
    if isinstance(o, (float, np.floating)):
        return None if (math.isnan(o) or math.isinf(o)) else float(o)
    if isinstance(o, np.integer):
        return int(o)
    return o


def statements(co):
    out = {}
    for kind, lines in STATEMENT_LINES.items():
        df = co[kind]
        cols = [c for c in ["2021", "2022", "2023", "2024", "2025", "TTM"] if c in df.columns]
        out[kind] = {"columns": cols, "rows": {l: [df.loc[l, c] for c in cols] for l in lines if l in df.index}}
    return out


def history(co, t):
    i, c = co["income-statement"], co["cash-flow-statement"]
    yrs = ["2021", "2022", "2023", "2024", "2025"]
    h = {"years": yrs, "net_income": [V.row(i, "Net Income", y) for y in yrs]}
    if t == "CIBEST":
        b = co["balance-sheet"]
        h["roe"] = [V.row(i, "Net Income", y) / V.row(b, "Total Common Equity", y) for y in yrs]
        h["revenue"] = [V.row(i, "Revenue", y) for y in yrs]
    else:
        h["revenue"] = [V.row(i, "Revenue", y) for y in yrs]
        h["ebit_margin"] = [V.row(i, "Operating Income", y) / V.row(i, "Revenue", y) for y in yrs]
        h["fcf"] = [(V.row(c, "Operating Cash Flow", y) or 0) + (V.row(c, "Capital Expenditures", y) or 0) for y in yrs]
    return h


RISKS = {
    "ECOPETROL": "The main risks are the oil price, government policy on new exploration, and the dividend the state, its 88.5% owner, decides to take; consolidating 51.4% of ISA adds a regulated cushion.",
    "ISA": "The main risks are regulatory resets of transmission tariffs in four countries, refinancing a balance sheet with debt above its market value, and Ecopetrol's control.",
    "GEB": "More than half of GEB's profit comes from stakes it does not run (Enel Colombia, Vanti and others), so the main risks are those companies' dividends and Bogotá's decisions as majority owner.",
    "CIBEST": "The main risks are the credit cycle (provisions doubled in 2023), Colombian rates staying high, and the 2025 holding restructuring, which cut reported profit.",
}


def thesis(t, r):
    p, b = r["price"], r["scenarios"]["base"]["value_per_share"]
    rv, cc = r["reverse"], r["cost_of_capital"]
    comps = r["comps"]["implied"]
    med = sorted(comps.values())[len(comps) // 2]
    if r["model"] == "dcf":
        imp = (f"The price implies a long-run EBIT margin of {rv['implied_ebit_margin'] * 100:.0f}% (today {rv['current_ebit_margin'] * 100:.0f}%), "
               f"or a WACC of {rv['implied_wacc'] * 100:.1f}% against the {rv['wacc'] * 100:.1f}% the COP bond market justifies.")
    else:
        imp = (f"The price implies a long-run ROE of {rv['implied_roe'] * 100:.0f}% (latest twelve months {rv['current_roe'] * 100:.0f}%), "
               f"or a cost of equity of {rv['implied_cost_of_equity'] * 100:.1f}% against {rv['cost_of_equity'] * 100:.1f}%.")
    rel = "cheap" if p < 0.85 * med else "expensive" if p > 1.15 * med else "in line"
    return (f"<b>{r['name']}: {r['verdict']} on fundamentals, {rel} against peers.</b> The base case gives COP {b:,.0f} per share against a price of "
            f"COP {p:,.0f} ({(b / p - 1) * 100:+.0f}%). {imp} At the peers' median multiples it would be worth about COP {med:,.0f}. {RISKS[t]}")


def run():
    co, peers, macro = D.load()
    A = json.loads((ROOT / "data" / "assumptions.json").read_text())
    res, model = {}, {"macro": {k: v for k, v in macro.items() if k != "betas"}, "companies": {}}
    for t, name in D.COMPANIES.items():
        a = dict(A[t])
        a["spread"] = A["common"]["cost_of_debt_spread"].get(t)
        base = V.base_inputs(t, co[t])
        cc = V.cost_of_capital(macro, a, base, t)
        scen, detail = {}, None
        for s, sc in a["scenarios"].items():
            if a["model"] == "dcf":
                p = V.dcf_params(base, a, cc, sc)
                r = V.dcf(p)
            else:
                p = V.ri_params(base, a, cc, sc)
                r = V.residual_income(p)
            scen[s] = {"value_per_share": r["value_per_share"], "upside": r["value_per_share"] / base["price"] - 1, "params": p}
            if s == "base":
                detail = r
        comps = V.comps(t, base, peers, D.PEERS[t])
        rev = V.reverse(base, a, cc)
        # sensitivity grid for the base case: discount rate x terminal growth
        key = "wacc" if a["model"] == "dcf" else "cost_of_equity"
        p0 = scen["base"]["params"]
        rates = [p0[key] + d for d in np.linspace(-0.03, 0.03, 13)]
        gs = [p0["terminal_growth"] + d for d in np.linspace(-0.02, 0.02, 9)]
        fn = V.dcf if a["model"] == "dcf" else V.residual_income
        grid = [[fn({**p0, key: r, "terminal_growth": g})["value_per_share"] if r - g > 0.01 else None for r in rates] for g in gs]
        values = [scen[s]["value_per_share"] for s in ("bear", "base", "bull")] + list(comps["implied"].values())
        base_v = scen["base"]["value_per_share"]
        verdict = "cheap" if base["price"] < 0.85 * base_v else "expensive" if base["price"] > 1.15 * base_v else "about fair"
        res[t] = {"name": name, "model": a["model"], "price": base["price"], "market_cap": base["market_cap"], "base_inputs": base,
                  "cost_of_capital": cc, "scenarios": {s: {k: v for k, v in x.items() if k != "params"} for s, x in scen.items()},
                  "base_detail": {k: v for k, v in detail.items() if k != "rows"}, "base_rows": detail["rows"], "reverse": rev, "comps": comps,
                  "sensitivity": {"rates": rates, "growth": gs, "values": grid, "rate_name": key}, "verdict": verdict,
                  "statements": statements(co[t]), "history": history(co[t], t), "assumptions": A[t],
                  "range": [min(values), max(values)]}
        res[t]["thesis"] = thesis(t, res[t])
        model["companies"][t] = {"name": name, "model": a["model"], "price": base["price"], "base": base, "cost_of_capital": cc,
                                 "scenarios": {s: x["params"] for s, x in scen.items()}, "comps_implied": comps["implied"],
                                 "assumptions_text": A[t]["why"]}
    metrics = {"as_of": "2026-12-14", "macro": model["macro"], "betas_used": {k: macro["betas"][k] for k in sorted({b for t in D.COMPANIES if "industry_betas" in A[t] for b in A[t]["industry_betas"]})},
               "assumptions_common": A["common"], "companies": res}
    return clean(metrics), clean(model)


if __name__ == "__main__":
    import build_app
    import charts
    import parity
    OUT.mkdir(exist_ok=True)
    m, model = run()
    (OUT / "metrics.json").write_text(json.dumps(m, indent=1))
    (OUT / "model.json").write_text(json.dumps(model, indent=1))
    parity.write(model)
    build_app.build(model, m)
    charts.make(m)
    for t, r in m["companies"].items():
        print(t, round(r["price"]), {s: round(v["value_per_share"]) for s, v in r["scenarios"].items()}, r["verdict"],
              {k: round(v) for k, v in r["comps"]["implied"].items()})
