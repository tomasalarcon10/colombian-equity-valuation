"""DCF, residual income, reverse DCF and comparables. app/engine.js repeats dcf(), residual_income() and the solvers;
tests/parity_test.js checks they agree."""
from __future__ import annotations

import statistics

TAX_CO = 0.35


def row(df, name, col="TTM"):
    try:
        v = df.loc[name, col]
        return None if v != v else float(v)
    except KeyError:
        return None


def base_inputs(t, co):
    """The numbers each model starts from (millions of COP, shares in millions)."""
    i, b, c, s = co["income-statement"], co["balance-sheet"], co["cash-flow-statement"], co["stats"]
    shares = s["Shares Outstanding"] / 1e6
    out = {"shares": shares, "price": s["Market Cap"] / s["Shares Outstanding"], "market_cap": s["Market Cap"] / 1e6,
           "net_income": row(i, "Net Income"), "book_equity": row(b, "Total Common Equity"),
           "minority": row(b, "Minority Interest") or 0.0, "total_debt": row(b, "Total Debt") or 0.0}
    if t != "CIBEST":
        da = row(c, "Depreciation & Amortization") or 0.0
        out.update({"revenue": row(i, "Revenue"), "ebit": row(i, "Operating Income"), "ebitda": row(i, "Operating Income") + da,
                    "cash": (row(b, "Cash & Equivalents") or 0.0) + (row(b, "Short-Term Investments") or 0.0),
                    "investments": row(b, "Long-Term Investments") or 0.0,
                    "equity_income": row(i, "Earnings From Equity Investments") or row(i, "Income (Loss) on Equity Investments") or 0.0})
        out["ebit_margin"] = out["ebit"] / out["revenue"]
    else:
        out["roe"] = out["net_income"] / out["book_equity"]
    return out


def cost_of_capital(macro, a, base, t, shift=0.0):
    rf = macro["tes_10y"] - macro["default_spread"]
    erp = macro["equity_risk_premium"]
    if a["model"] == "residual_income":
        coe = rf + a["equity_beta"] * erp + shift
        return {"rf": rf, "erp": erp, "beta": a["equity_beta"], "cost_of_equity": coe}
    bu = sum(macro["betas"][k]["unlevered_cash_corrected"] * w for k, w in a["industry_betas"].items())
    de = base["total_debt"] / base["market_cap"]
    bl = bu * (1 + (1 - TAX_CO) * de)
    coe = rf + bl * erp
    kd = rf + a["spread"]
    we = 1 / (1 + de)
    wacc = we * coe + (1 - we) * kd * (1 - TAX_CO) + shift
    return {"rf": rf, "erp": erp, "beta_unlevered": bu, "debt_to_equity": de, "beta": bl, "cost_of_equity": coe, "cost_of_debt": kd,
            "equity_weight": we, "wacc": wacc}


def dcf(p):
    """FCFF DCF. p: revenue, ebit_margin0, growth, terminal_growth, ebit_margin, sales_to_capital, tax_rate, wacc, years,
    explicit_years, cash, investments, debt, minority, shares. Returns value per share and the yearly table."""
    n, k = p["years"], p["explicit_years"]
    rev, prev = p["revenue"], p["revenue"]
    pv, rows = 0.0, []
    for y in range(1, n + 1):
        g = p["growth"] if y <= k else p["growth"] + (p["terminal_growth"] - p["growth"]) * (y - k) / (n - k)
        m = p["ebit_margin0"] + (p["ebit_margin"] - p["ebit_margin0"]) * min(y, k) / k
        rev = prev * (1 + g)
        ebit = rev * m
        nopat = ebit * (1 - p["tax_rate"])
        reinv = (rev - prev) / p["sales_to_capital"]
        fcff = nopat - reinv
        df = (1 + p["wacc"]) ** -y
        pv += fcff * df
        rows.append([y, g, rev, m, ebit, nopat, reinv, fcff, df])
        prev = rev
    gt = p["terminal_growth"]
    nopat_t = rows[-1][4] * (1 + gt) * (1 - p["tax_rate"])
    fcff_t = nopat_t * (1 - gt / p["wacc"])
    tv = fcff_t / (p["wacc"] - gt)
    pv_tv = tv * (1 + p["wacc"]) ** -n
    ev = pv + pv_tv
    equity = ev + p["cash"] + p["investments"] - p["debt"] - p["minority"]
    return {"value_per_share": equity / p["shares"], "ev": ev, "equity": equity, "pv_fcff": pv, "pv_terminal": pv_tv,
            "terminal_share": pv_tv / ev, "rows": rows}


def residual_income(p):
    """Excess return model. p: book_equity, roe0, roe, growth, terminal_growth, cost_of_equity, years, explicit_years, shares."""
    n, k = p["years"], p["explicit_years"]
    bv, pv, rows = p["book_equity"], 0.0, []
    coe = p["cost_of_equity"]
    for y in range(1, n + 1):
        roe = p["roe0"] + (p["roe"] - p["roe0"]) * min(y, k) / k
        g = p["growth"] if y <= k else p["growth"] + (p["terminal_growth"] - p["growth"]) * (y - k) / (n - k)
        excess = (roe - coe) * bv
        df = (1 + coe) ** -y
        pv += excess * df
        rows.append([y, roe, bv, excess, df])
        bv = bv * (1 + g)
    gt = p["terminal_growth"]
    tv = (p["roe"] - coe) * bv / (coe - gt)
    pv_tv = tv * (1 + coe) ** -n
    equity = p["book_equity"] + pv + pv_tv
    return {"value_per_share": equity / p["shares"], "equity": equity, "pv_excess": pv, "pv_terminal": pv_tv, "rows": rows}


def solve(f, lo, hi, target, iters=100):
    """Bisection for f(x) = target, f increasing on [lo, hi]."""
    flo, fhi = f(lo) - target, f(hi) - target
    if flo > 0 or fhi < 0:
        return None
    for _ in range(iters):
        mid = (lo + hi) / 2
        if f(mid) - target < 0:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


def dcf_params(base, a, cc, sc):
    v = {"revenue": base["revenue"], "ebit_margin0": base["ebit_margin"], "growth": sc["growth"], "terminal_growth": a["terminal_growth"],
         "ebit_margin": sc["ebit_margin"], "sales_to_capital": sc["sales_to_capital"], "tax_rate": a["tax_rate"],
         "wacc": cc["wacc"] + sc.get("wacc_shift", 0.0), "years": 10, "explicit_years": 5, "cash": base["cash"],
         "investments": base["investments"], "debt": base["total_debt"], "minority": base["minority"], "shares": base["shares"]}
    if sc.get("associates") == "capitalized":
        g = a["terminal_growth"]
        v["investments"] = max(base["investments"], base["equity_income"] * (1 + g) / (cc["cost_of_equity"] - g))
    return v


def ri_params(base, a, cc, sc):
    return {"book_equity": base["book_equity"], "roe0": base["roe"], "roe": sc["roe"], "growth": sc["growth"],
            "terminal_growth": a["terminal_growth"], "cost_of_equity": cc["cost_of_equity"] + sc.get("coe_shift", 0.0), "years": 10,
            "explicit_years": 5, "shares": base["shares"]}


def reverse(base, a, cc):
    """What the price assumes, holding every other base-case input."""
    sc = a["scenarios"]["base"]
    if a["model"] == "dcf":
        p = dcf_params(base, a, cc, sc)
        f = lambda m: dcf({**p, "ebit_margin": m})["value_per_share"]
        g = lambda x: dcf({**p, "growth": x})["value_per_share"]
        w = lambda x: -dcf({**p, "wacc": x})["value_per_share"]
        iw = solve(w, p["terminal_growth"] + 0.005, 0.40, -base["price"])
        return {"implied_ebit_margin": solve(f, -0.2, 0.9, base["price"]), "implied_growth": solve(g, -0.1, 0.4, base["price"]),
                "implied_wacc": iw, "wacc": p["wacc"], "current_ebit_margin": base["ebit_margin"]}
    p = ri_params(base, a, cc, sc)
    f = lambda r: residual_income({**p, "roe": r})["value_per_share"]
    c = lambda x: -residual_income({**p, "cost_of_equity": x})["value_per_share"]
    ic = solve(c, p["terminal_growth"] + 0.005, 0.40, -base["price"])
    return {"implied_roe": solve(f, 0.0, 0.6, base["price"]), "implied_cost_of_equity": ic, "current_roe": base["roe"],
            "cost_of_equity": p["cost_of_equity"]}


def comps(t, base, peers, peer_list):
    """Value per share at the peers' median multiples."""
    bank = t == "CIBEST"
    keys = ["PE Ratio", "PB Ratio"] + ([] if bank else ["EV / EBITDA"])
    table = {p: {k: peers[p].get(k) for k in keys + ["Return on Equity (ROE)", "Market Cap"]} for p in peer_list}
    med = {k: statistics.median([v[k] for v in table.values() if v[k] is not None and v[k] > 0]) for k in keys}
    out = {"peers": table, "median": med, "implied": {}}
    out["implied"]["P/E"] = med["PE Ratio"] * base["net_income"] / base["shares"]
    out["implied"]["P/B"] = med["PB Ratio"] * base["book_equity"] / base["shares"]
    if not bank:
        ev = med["EV / EBITDA"] * base["ebitda"]
        out["implied"]["EV/EBITDA"] = (ev + base["cash"] + base["investments"] - base["total_debt"] - base["minority"]) / base["shares"]
    return out
