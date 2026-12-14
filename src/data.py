"""Reads the saved source pages in data/source/ (financial statements and statistics from stockanalysis.com, the Colombia
10-year TES yield from Trading Economics, Damodaran's country risk premiums and industry betas) into numbers.
src/fetch.py re-downloads them."""
from __future__ import annotations

import re
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "data" / "source"
SCALE = {"T": 1e12, "B": 1e9, "M": 1e6, "K": 1e3}


def num(s):
    s = s.strip().replace(",", "")
    if s in ("", "-", "n/a", "NA", "Upgrade"):
        return None
    m = re.fullmatch(r"(-?[\d.]+)\s*([TBMK%])?", s)
    if not m:
        return None
    v = float(m.group(1))
    u = m.group(2)
    if u == "%":
        return v / 100
    return v * SCALE[u] if u else v


def label(cell):
    return re.sub(r"\[([^\]]+)\]\([^)]*\)", r"\1", cell).strip()


def statement(ticker, kind):
    """One statement as a DataFrame: rows are line items, columns are 'TTM' and fiscal years (millions of COP)."""
    text = (SRC / f"{ticker}_{kind}.md").read_text(encoding="utf-8")
    cols, rows = None, {}
    for line in text.splitlines():
        if not line.startswith("|"):
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if cells[0] == "Fiscal Year":
            cols = [c.replace("FY ", "") for c in cells[1:]]
            continue
        if cols is None or cells[0] in ("---", "Period Ending") or set(cells[0]) <= {"-", " "}:
            continue
        name = label(cells[0])
        if name in rows or len(cells) - 1 != len(cols):
            continue
        rows[name] = [num(c) for c in cells[1:]]
    df = pd.DataFrame(rows, index=cols).T
    return df


def stats(ticker):
    """The statistics page as {label: value}; T/B/M suffixes and percentages converted."""
    text = (SRC / f"{ticker}_statistics.md").read_text(encoding="utf-8")
    out = {}
    for line in text.splitlines():
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) == 2 and cells[0] and not set(cells[0]) <= {"-", " "}:
            k = label(cells[0])
            if k not in out:
                out[k] = num(cells[1])
    return out


def macro():
    te = (SRC / "tradingeconomics_colombia_10y.md").read_text(encoding="utf-8")
    m = re.search(r"Colombia 10Y Bond Yield (?:rose|fell|was|edged|increased|decreased)[^0-9]*([\d.]+)%", te)
    tes = float(m.group(1)) / 100
    date = re.search(r"on ([A-Z][a-z]+ \d{1,2}, \d{4})", te[m.start():]).group(1)
    dm = (SRC / "damodaran_ctryprem.md").read_text(encoding="utf-8")

    def row(country):
        for line in dm.splitlines():
            cells = [c.strip() for c in line.strip().strip("|").split("|")]
            if cells and cells[0] == country:
                return cells
        raise KeyError(country)
    co, us = row("Colombia"), row("United States")
    betas = {}
    for line in (SRC / "damodaran_betas_us.md").read_text(encoding="utf-8").splitlines():
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) >= 8 and cells[0] not in ("Industry Name",) and num(cells[2]) is not None:
            betas[re.sub(r"<br>\s*", " ", cells[0])] = {"beta": num(cells[2]), "unlevered_cash_corrected": num(cells[7])}
    return {"tes_10y": tes, "tes_date": date, "rating": co[1], "default_spread": num(co[2]), "country_risk_premium": num(co[3]),
            "equity_risk_premium": num(co[4]), "tax_rate": num(co[5]), "us_erp": num(us[4]), "betas": betas}


COMPANIES = {"ECOPETROL": "Ecopetrol", "ISA": "ISA (Interconexión Eléctrica)", "GEB": "Grupo Energía Bogotá", "CIBEST": "Grupo Cibest (Bancolombia)"}
PEERS = {"ECOPETROL": ["PBR", "XOM", "CVX", "SHEL", "BP", "TTE"], "ISA": ["CELSIA", "ENIC", "CIG", "GEB"],
         "GEB": ["CELSIA", "ENIC", "CIG", "ISA"], "CIBEST": ["AVAL", "BAP", "ITUB", "NU"]}


def load():
    out = {}
    for t in COMPANIES:
        out[t] = {k: statement(t, k) for k in ("income-statement", "balance-sheet", "cash-flow-statement")}
        out[t]["stats"] = stats(t)
    peers = {p: stats(p) for p in sorted({x for v in PEERS.values() for x in v})}
    return out, peers, macro()
