"""README charts: PNG (kaleido) and interactive HTML."""
from __future__ import annotations

from pathlib import Path

import plotly.graph_objects as go
from plotly.subplots import make_subplots

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "outputs" / "charts"
INK, MUTED, GRID = "#1F2430", "#5B6475", "#E3E7EE"
TEAL, ORANGE, RED, LIGHT = "#00798C", "#D9822B", "#B3412E", "#7FB8C2"
SHORT = {"ECOPETROL": "Ecopetrol", "ISA": "ISA", "GEB": "GEB", "CIBEST": "Cibest (Bancolombia)"}


def style(fig, title, subtitle=None, h=560, w=1000):
    t = f"<b>{title}</b>" + (f"<br><span style='font-size:13px;color:{MUTED}'>{subtitle}</span>" if subtitle else "")
    fig.update_layout(title=dict(text=t, x=0.01, xanchor="left", y=0.96), font=dict(family="Calibri, Carlito, Arial", size=14, color=INK),
                      paper_bgcolor="white", plot_bgcolor="white", height=h, width=w, margin=dict(l=70, r=30, t=100, b=60))
    fig.update_xaxes(gridcolor=GRID, zerolinecolor=GRID, linecolor=GRID)
    fig.update_yaxes(gridcolor=GRID, zerolinecolor=GRID, linecolor=GRID)
    return fig


def save(fig, name):
    OUT.mkdir(parents=True, exist_ok=True)
    fig.write_html(OUT / f"{name}.html", include_plotlyjs="cdn")
    fig.write_image(OUT / f"{name}.png", scale=2)


def football(m):
    C = m["companies"]
    fig = make_subplots(2, 2, subplot_titles=[f"{SHORT[t]}: price COP {C[t]['price']:,.0f}" for t in C], horizontal_spacing=0.22, vertical_spacing=0.2)
    for k, (t, r) in enumerate(C.items()):
        row, col = k // 2 + 1, k % 2 + 1
        bars = [("Model, bear to bull", r["scenarios"]["bear"]["value_per_share"], r["scenarios"]["bull"]["value_per_share"])]
        bars += [(f"Peers {n}", v * 0.9, v * 1.1) for n, v in r["comps"]["implied"].items()]
        bars = bars[::-1]
        fig.add_bar(y=[b[0] for b in bars], x=[b[2] - b[1] for b in bars], base=[b[1] for b in bars], orientation="h", marker_color=LIGHT,
                    showlegend=False, row=row, col=col)
        fig.add_scatter(y=["Model, bear to bull"], x=[r["scenarios"]["base"]["value_per_share"]], mode="markers",
                        marker=dict(color=TEAL, size=12, symbol="diamond"), showlegend=False, row=row, col=col)
        fig.add_vline(x=r["price"], line=dict(color=RED, width=3), row=row, col=col)
    style(fig, "Valuation ranges against today's price", "COP per share; diamond = base case; red line = price; peers shown +/-10% around their median multiple", h=720, w=1200)
    save(fig, "football_field")


def implied(m):
    C = m["companies"]
    names = [SHORT[t] for t in C]
    need = [r["cost_of_capital"].get("wacc", r["cost_of_capital"]["cost_of_equity"]) * 100 for r in C.values()]
    imp = [(r["reverse"].get("implied_wacc") or r["reverse"].get("implied_cost_of_equity")) * 100 for r in C.values()]
    fig = go.Figure()
    fig.add_bar(x=names, y=need, name="Required: from the COP bond market (TES) and Damodaran's risk premium", marker_color=INK,
                text=[f"{v:.1f}%" for v in need], textposition="outside")
    fig.add_bar(x=names, y=imp, name="Implied by today's price (reverse DCF)", marker_color=TEAL, text=[f"{v:.1f}%" for v in imp], textposition="outside")
    style(fig, "The market discounts these companies at less than the bond market says it should",
          "Discount rate in COP: WACC for the three non-financials, cost of equity for the bank", h=500)
    fig.update_layout(barmode="group", legend=dict(orientation="h", y=-0.15))
    fig.update_yaxes(title="%")
    save(fig, "implied_discount_rates")


def surface(m):
    r = m["companies"]["ECOPETROL"]
    s = r["sensitivity"]
    Z = [[v if v is not None else None for v in row] for row in s["values"]]
    fig = go.Figure(go.Surface(x=[x * 100 for x in s["rates"]], y=[g * 100 for g in s["growth"]], z=Z, colorscale=[[0, RED], [0.5, "#EDE6DD"], [1, TEAL]],
                               cmid=r["price"], colorbar=dict(title="COP/share"), hovertemplate="WACC %{x:.1f}%<br>g %{y:.1f}%<br>COP %{z:,.0f}<extra></extra>"))
    fig.add_surface(x=[x * 100 for x in s["rates"]], y=[g * 100 for g in s["growth"]], z=[[r["price"]] * len(s["rates"]) for _ in s["growth"]],
                    showscale=False, opacity=0.35, colorscale=[[0, INK], [1, INK]], hoverinfo="skip")
    style(fig, "Ecopetrol: value per share across WACC and terminal growth", "Base-case operations; the flat grey plane is today's price", h=680)
    fig.update_layout(scene=dict(xaxis_title="WACC (%)", yaxis_title="Terminal growth (%)", zaxis_title="COP per share",
                                 camera=dict(eye=dict(x=1.6, y=-1.6, z=0.8))), margin=dict(t=90, b=10))
    save(fig, "ecopetrol_sensitivity_3d")


def history(m):
    C = m["companies"]
    fig = make_subplots(2, 2, subplot_titles=[SHORT[t] for t in C], specs=[[{"secondary_y": True}] * 2] * 2, vertical_spacing=0.18)
    for k, (t, r) in enumerate(C.items()):
        h = r["history"]
        row, col = k // 2 + 1, k % 2 + 1
        fig.add_bar(x=h["years"], y=[v / 1e6 for v in h["revenue"]], marker_color=LIGHT, name="Revenue (trillion COP)", showlegend=k == 0, row=row, col=col)
        y2 = h.get("ebit_margin") or h.get("roe")
        fig.add_scatter(x=h["years"], y=[v * 100 for v in y2], mode="lines+markers", line=dict(color=ORANGE if "roe" in h else TEAL, width=3),
                        name="EBIT margin (%)" if "ebit_margin" in h else "ROE (%)", showlegend=k in (0, 3), row=row, col=col, secondary_y=True)
    style(fig, "Five years of results", "Revenue (bars, trillion COP) and EBIT margin or, for the bank, return on equity (line, %)", h=680, w=1150)
    fig.update_layout(legend=dict(orientation="h", y=-0.1))
    save(fig, "history")


def make(m):
    football(m)
    implied(m)
    surface(m)
    history(m)
