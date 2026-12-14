"""Refresh the source pages in data/source/ (run on your own computer; the snapshots used for the published numbers are
already in the repository, dated 2026-12-14).

    python src/fetch.py

Each page is saved as text: tables become '| a | b |' rows (the format src/data.py reads) and the rest becomes plain lines.
Websites change their layout; if a parse fails after a refresh, compare the new file with the committed snapshot.
"""
from __future__ import annotations

import datetime as dt
import html
import re
import time
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "data" / "source"
SA = "https://stockanalysis.com"
PAGES = {}
for t in ("ECOPETROL", "ISA", "GEB", "CIBEST"):
    for kind in ("income-statement", "balance-sheet", "cash-flow-statement"):
        PAGES[f"{t}_{kind}.md"] = f"{SA}/quote/bvc/{t}/financials/{kind}/"
    PAGES[f"{t}_statistics.md"] = f"{SA}/quote/bvc/{t}/statistics/"
PAGES["CELSIA_statistics.md"] = f"{SA}/quote/bvc/CELSIA/statistics/"
for t in ("PBR", "XOM", "CVX", "SHEL", "BP", "TTE", "AVAL", "BAP", "ITUB", "NU", "ENIC", "CIG"):
    PAGES[f"{t}_statistics.md"] = f"{SA}/stocks/{t.lower()}/statistics/"
PAGES["damodaran_ctryprem.md"] = "https://pages.stern.nyu.edu/~adamodar/New_Home_Page/datafile/ctryprem.html"
PAGES["damodaran_betas_us.md"] = "https://pages.stern.nyu.edu/~adamodar/New_Home_Page/datafile/Betas.html"
PAGES["tradingeconomics_colombia_10y.md"] = "https://tradingeconomics.com/colombia/government-bond-yield"
PAGES["tradingeconomics_colombia_inflation.md"] = "https://tradingeconomics.com/colombia/inflation-cpi"


def to_text(page):
    page = re.sub(r"(?is)<(script|style).*?</\1>", " ", page)

    def table(m):
        rows = []
        for r in re.findall(r"(?is)<tr.*?</tr>", m.group(0)):
            cells = [re.sub(r"\s+", " ", html.unescape(re.sub(r"(?s)<[^>]+>", " ", c))).strip()
                     for c in re.findall(r"(?is)<t[hd][^>]*>(.*?)</t[hd]>", r)]
            if cells:
                rows.append("| " + " | ".join(cells) + " |")
        return "\n" + "\n".join(rows) + "\n"
    page = re.sub(r"(?is)<table.*?</table>", table, page)
    page = re.sub(r"(?i)<br\s*/?>|</p>|</div>|</h\d>|</li>", "\n", page)
    text = html.unescape(re.sub(r"(?s)<[^>]+>", " ", page))
    return "\n".join(re.sub(r"[ \t]+", " ", l).strip() for l in text.splitlines() if l.strip())


if __name__ == "__main__":
    SRC.mkdir(parents=True, exist_ok=True)
    today = dt.date.today().isoformat()
    for name, url in PAGES.items():
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (research script)"})
        with urllib.request.urlopen(req, timeout=60) as r:
            page = r.read().decode("utf-8", errors="replace")
        (SRC / name).write_text(f"<!-- source: {url} | retrieved {today} -->\n" + to_text(page), encoding="utf-8")
        print("saved", name)
        time.sleep(1.0)
