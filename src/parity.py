"""Cases for tests/parity_test.js: the Python models on the scenarios and on random inputs around them."""
from __future__ import annotations

import json
import random
from pathlib import Path

import valuation as V

ROOT = Path(__file__).resolve().parents[1]


def write(model):
    rng = random.Random(3)
    cases = []
    for t, c in model["companies"].items():
        for s, p in c["scenarios"].items():
            for k in range(8):
                q = dict(p)
                if k:
                    if c["model"] == "dcf":
                        q.update(growth=p["growth"] + rng.uniform(-0.03, 0.03), ebit_margin=p["ebit_margin"] + rng.uniform(-0.05, 0.05),
                                 sales_to_capital=p["sales_to_capital"] * rng.uniform(0.7, 1.3), wacc=p["wacc"] + rng.uniform(-0.02, 0.02))
                    else:
                        q.update(roe=p["roe"] + rng.uniform(-0.04, 0.04), growth=p["growth"] + rng.uniform(-0.02, 0.02),
                                 cost_of_equity=p["cost_of_equity"] + rng.uniform(-0.02, 0.02))
                r = V.dcf(q) if c["model"] == "dcf" else V.residual_income(q)
                cases.append({"company": t, "model": c["model"], "params": q, "value": r["value_per_share"], "rows": r["rows"],
                              "reverse": reverse_py(c["model"], q, c["price"])})
    (ROOT / "outputs" / "parity_cases.json").write_text(json.dumps(cases))
    return len(cases)


def reverse_py(model, p, price):
    if model == "dcf":
        return {"implied_ebit_margin": V.solve(lambda m: V.dcf({**p, "ebit_margin": m})["value_per_share"], -0.2, 0.9, price),
                "implied_growth": V.solve(lambda x: V.dcf({**p, "growth": x})["value_per_share"], -0.1, 0.4, price),
                "implied_wacc": V.solve(lambda x: -V.dcf({**p, "wacc": x})["value_per_share"], p["terminal_growth"] + 0.005, 0.40, -price)}
    return {"implied_roe": V.solve(lambda r: V.residual_income({**p, "roe": r})["value_per_share"], 0.0, 0.6, price),
            "implied_cost_of_equity": V.solve(lambda x: -V.residual_income({**p, "cost_of_equity": x})["value_per_share"],
                                              p["terminal_growth"] + 0.005, 0.40, -price)}
