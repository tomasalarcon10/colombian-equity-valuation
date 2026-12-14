"""Inlines app/engine.js, the model inputs and the results into one page: outputs/valuation.html."""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def build(model, metrics):
    keep = {t: {k: v for k, v in r.items() if k not in ("base_rows", "sensitivity", "base_inputs")} for t, r in metrics["companies"].items()}
    payload = {"model": model, "metrics": {"as_of": metrics["as_of"], "companies": keep}}
    html = (ROOT / "app" / "index.html").read_text(encoding="utf-8")
    js = (ROOT / "app" / "engine.js").read_text(encoding="utf-8")
    html = html.replace("/*ENGINE_JS*/", js).replace("/*DATA*/null", json.dumps(payload, separators=(",", ":")).replace("</", "<\\/"))
    (ROOT / "outputs" / "valuation.html").write_text(html, encoding="utf-8")
