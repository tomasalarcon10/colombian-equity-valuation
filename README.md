# Colombian Equity Valuation: Ecopetrol, ISA, GEB and Bancolombia

How much are Colombia's flagship listed companies worth, and are they cheap or expensive? This is a full valuation of **Ecopetrol**, **ISA** (Interconexión Eléctrica), **Grupo Energía Bogotá** and **Bancolombia** (since 2025 listed as **Grupo Cibest**). For each company it builds:

- five years of the three financial statements;
- a discounted cash flow valuation (an excess-return model for the bank, because a bank's cash flows cannot be separated from its funding);
- a reverse DCF;
- comparable companies;
- bear, base and bull scenarios;
- a written thesis.

The interactive app lets anyone move the assumptions.

All numbers come from `outputs/metrics.json`, which `src/report.py` writes. Prices and market data are as of 2026-12-14.

Demo video: [outputs/demo.mp4](outputs/demo.mp4)

![Football field](outputs/charts/football_field.png)

## Summary (COP per share)

| Company | Price | Bear | Base | Bull | Base vs price | Peers' median multiples | Verdict |
|---|---|---|---|---|---|---|---|
| Ecopetrol | 2,235 | 474 | **1,965** | 3,867 | -12% | P/E 3,903 / P/B 3,330 / EV/EBITDA 2,731 | **about fair** |
| ISA (Interconexión Eléctrica) | 24,991 | 2,022 | **14,538** | 31,021 | -42% | P/E 20,686 / P/B 17,998 / EV/EBITDA 24,969 | **expensive** |
| Grupo Energía Bogotá | 2,641 | 417 | **2,191** | 2,667 | -17% | P/E 3,294 / P/B 2,334 / EV/EBITDA 1,893 | **expensive** |
| Grupo Cibest (Bancolombia) | 78,017 | 26,779 | **40,021** | 61,621 | -49% | P/E 51,298 / P/B 87,037 | **expensive** |

"Cheap" means the price is more than 15% below the base value; "expensive" means it is more than 15% above.

## The thesis

**The market is paying more than Colombia's own bond market says these companies are worth.**

With the 10-year TES at 13.19%, a peso investor can earn more than 11% risk-free. Add Damodaran's equity risk premium for Colombia (7.08%, rating Baa3) and the required returns land at 11.6% to 15.6%.

The reverse DCF asks what discount rate today's prices assume. For all four companies the answer is lower than what is required, by 0.5 to 4.3 percentage points.

![Implied discount rates](outputs/charts/implied_discount_rates.png)

What the four verdicts mean:

- **Ecopetrol** is the exception that proves the rule. It sits about 12% above the base value, within the "about fair" band. Against global oil majors it is cheap on every multiple (P/E 6 against a peer median of 10.5). The discount to peers is the price of Colombian state control and country risk. Measured against the bond market it is fair.
- **ISA and GEB** are regulated, inflation-linked infrastructure, priced like bonds with growth. The market pays for that safety with a discount rate about 2 points lower than the TES-based one.
- **ISA's** price requires either a 52% EBIT margin (today 44%) or about 15% annual growth.
- **GEB's** value rests on the stakes it does not control.
- **Cibest (Bancolombia)** is the most stretched. At 1.9 times book, the price needs a long-run ROE of about 25%; the bank earned 11% in the latest twelve months and 14-17% in 2022-2024.

The view would flip if TES yields fell. A 2-point lower discount rate raises the base values by 20% (GEB, whose stakes are valued separately), 31% (Cibest), 56% (Ecopetrol) and 100% (ISA, the most leveraged). The sensitivity is below and in the app.

![History](outputs/charts/history.png)

## Company by company

### Ecopetrol

**Ecopetrol: about fair on fundamentals, cheap against peers.** The base case gives COP 1,965 per share against a price of COP 2,235 (-12%). The price implies a long-run EBIT margin of 26% (today 28%), or a WACC of 12.1% against the 12.6% the COP bond market justifies. At the peers' median multiples it would be worth about COP 3,330. The main risks are the oil price, government policy on new exploration, and the dividend the state, its 88.5% owner, decides to take; consolidating 51.4% of ISA adds a regulated cushion.

Revenue follows oil prices and a slowly declining reserve base: nominal COP growth near inflation, so no real growth. Base EBIT margin 25% sits between 2025 (22%) and the 2021-2025 average (30%). Terminal growth 4% = inflation, zero real growth. Terminal value is 40% of enterprise value in the base case. Terminal growth: 4.0%.

| Scenario | Revenue growth, years 1-5 | EBIT margin from year 5 | Sales to capital | WACC |
|---|---|---|---|---|
| bear | 2.0% | 20% | 1.30 | +1 pts |
| base | 4.5% | 25% | 1.50 | +0 pts |
| bull | 6.5% | 29% | 1.70 | -1 pts |

### ISA (Interconexión Eléctrica)

**ISA (Interconexión Eléctrica): expensive on fundamentals, expensive against peers.** The base case gives COP 14,538 per share against a price of COP 24,991 (-42%). The price implies a long-run EBIT margin of 52% (today 44%), or a WACC of 10.1% against the 11.6% the COP bond market justifies. At the peers' median multiples it would be worth about COP 20,686. The main risks are regulatory resets of transmission tariffs in four countries, refinancing a balance sheet with debt above its market value, and Ecopetrol's control.

Regulated, inflation-linked transmission revenue in Colombia, Brazil, Chile and Peru; 2021-2025 revenue grew 9% a year. Margin held at today's 44%. Low sales-to-capital: each peso of growth needs about two pesos of grid. Tax 30%, the blend of its countries. Terminal growth 5.5% = 4% inflation + 1.5% real (grid expansion). Terminal value is 56% of enterprise value in the base case. Terminal growth: 5.5%.

| Scenario | Revenue growth, years 1-5 | EBIT margin from year 5 | Sales to capital | WACC |
|---|---|---|---|---|
| bear | 5.0% | 40% | 0.45 | +1 pts |
| base | 7.5% | 44% | 0.50 | +0 pts |
| bull | 9.5% | 47% | 0.55 | -1 pts |

### Grupo Energía Bogotá

**Grupo Energía Bogotá: expensive on fundamentals, in line against peers.** The base case gives COP 2,191 per share against a price of COP 2,641 (-17%). The price implies a long-run EBIT margin of 41% (today 32%), or a WACC of 10.3% against the 12.3% the COP bond market justifies. At the peers' median multiples it would be worth about COP 2,334. More than half of GEB's profit comes from stakes it does not run (Enel Colombia, Vanti and others), so the main risks are those companies' dividends and Bogotá's decisions as majority owner.

Consolidated gas transport and power grids valued by DCF. GEB's stakes in Enel Colombia, Vanti and others earn about 2.3 trillion COP a year (equity-method income, more than its own operating profit), so they are valued on those earnings at the cost of equity in the base and bull cases and at book value in the bear case. Terminal growth 5% = 4% inflation + 1% real. Terminal value is 48% of enterprise value in the base case. Terminal growth: 5.0%.

| Scenario | Revenue growth, years 1-5 | EBIT margin from year 5 | Sales to capital | WACC |
|---|---|---|---|---|
| bear | 3.0% | 30% | 0.60 | +1 pts |
| base | 5.5% | 33% | 0.70 | +0 pts |
| bull | 7.0% | 35% | 0.80 | -1 pts |

### Grupo Cibest (Bancolombia)

**Grupo Cibest (Bancolombia): expensive on fundamentals, in line against peers.** The base case gives COP 40,021 per share against a price of COP 78,017 (-49%). The price implies a long-run ROE of 25% (latest twelve months 11%), or a cost of equity of 11.3% against 15.6%. At the peers' median multiples it would be worth about COP 87,037. The main risks are the credit cycle (provisions doubled in 2023), Colombian rates staying high, and the 2025 holding restructuring, which cut reported profit.

Banks are valued on equity, not free cash flow. ROE moves from the latest twelve months (11%) to a long-run level by year 5; book value grows with retained earnings. Base long-run ROE 16% is the 2021-2024 average before the 2025 restructuring into Grupo Cibest. Terminal growth 6% = 4% inflation + 2% real credit growth. Book value per share is COP 41,055; the latest twelve months' ROE is 11%. Terminal growth: 6.0%.

| Scenario | Long-run ROE | Book growth, years 1-5 | Cost of equity |
|---|---|---|---|
| bear | 13% | 5.0% | +1 pts |
| base | 16% | 8.0% | +0 pts |
| bull | 19% | 10.0% | -1 pts |

## Method

- **Discount rate in COP.** The risk-free rate is the 10-year TES yield (13.19%, December 11, 2026, Trading Economics) minus Colombia's default spread (1.87%, Damodaran). That gives 11.32%. The equity risk premium is Damodaran's total for Colombia (7.08%: mature-market premium plus country risk premium).
- **Betas.** Damodaran's January 2026 industry unlevered betas, corrected for cash and blended by business (weights in `data/assumptions.json`), relevered at each company's market debt to equity with the 35% Colombian tax rate.
- **Cost of debt.** The risk-free rate plus a 2-2.5% spread, after tax.

| Company | Unlevered beta | Debt / equity | Levered beta | Cost of equity | Cost of debt | WACC | Implied by price |
|---|---|---|---|---|---|---|---|
| Ecopetrol | 0.47 | 1.30 | 0.86 | 17.4% | 13.8% | 12.6% | 12.1% |
| ISA (Interconexión Eléctrica) | 0.31 | 1.27 | 0.57 | 15.3% | 13.3% | 11.6% | 10.1% |
| Grupo Energía Bogotá | 0.37 | 0.87 | 0.59 | 15.5% | 13.3% | 12.3% | 10.3% |
| Grupo Cibest (Bancolombia) | - | - | 0.60 | 15.6% | - | - | 11.3% (cost of equity) |

- **DCF (Ecopetrol, ISA, GEB).**
  - Free cash flow to the firm over 10 years from the latest twelve months.
  - Revenue growth holds for 5 years, then fades to terminal growth.
  - EBIT margin moves linearly from today's to the target by year 5.
  - Reinvestment is the change in revenue divided by sales-to-capital.
  - The terminal value assumes a return on new capital equal to the WACC (growth creates no extra value).
  - Equity = enterprise value + cash + long-term investments − debt − minority interests (book value).
- **Excess-return model (Cibest).** Equity = book value + the present value of (ROE − cost of equity) × book value. ROE moves from the latest twelve months to a long-run level by year 5.
- **Reverse DCF.** Bisection on the same model for the EBIT margin (or ROE), the growth, and the discount rate that make the value equal to the price.
- **Comparables.**
  - Peers' current P/E, P/B and EV/EBITDA, with the median applied to the company's latest twelve months.
  - Peers from my 85-stock universe where they exist: Petrobras, ExxonMobil, Chevron, Shell, BP and TotalEnergies for Ecopetrol; Grupo Aval and Nu for Cibest.
  - Added because the universe has no Latin American utilities or regional banks: Celsia, Enel Chile and Cemig for ISA and GEB; Credicorp and Itaú for Cibest. ISA and GEB also serve as each other's peers.
- **Inflation.** Colombian CPI ran at 6.6% in November 2026. Long-run nominal growth is anchored at 4% inflation plus each business's real growth.

![Sensitivity](outputs/charts/ecopetrol_sensitivity_3d.png)

## The app

`outputs/valuation.html` is one self-contained page with a tab per company. Each tab shows:

- the verdict and the thesis;
- the valuation range against the price;
- sliders for every main assumption, with the value per share and what the price implies recalculated live;
- the projected cash flows (or excess returns for the bank);
- the comparables table;
- the three statements for 2021-2025 and the latest twelve months.

The page runs `app/engine.js`, a port of `src/valuation.py`. `tests/parity_test.js` compares the two on 96 cases (the scenarios and random inputs around them): every value, every projected year and every reverse-DCF solution. It then opens the page in Chromium.

## Data

The brief named BVC, Supersociedades, Superfinanciera and annual reports as sources. This build uses the same audited IFRS filings as compiled by stockanalysis.com: five fiscal years and the twelve months to September 2026, in millions of COP. That source was chosen because the regulators' portals do not offer a machine-readable download. Every page used is saved in `data/source/` with its URL and retrieval date, so each number can be traced and checked against the annual reports.

The market inputs come from:

- Trading Economics: the TES yield and inflation;
- Damodaran (NYU Stern): country risk premiums and industry betas, January 2026.

## Limits

- **Consolidation.** Ecopetrol consolidates 51.4% of ISA, so their values are linked. Minority interests are taken at book value, not market value.
- **GEB's stakes.** GEB's associates are valued on their earnings at the cost of equity, which sets aside the timing of their dividends.
- **Scenarios, not forecasts.** Oil prices, regulation and the peso drive results more than any model input. The bear, base and bull cases are the range to argue about.
- **Not investment advice.** This is a portfolio project.

## Run it

```
pip install -r requirements.txt
python src/report.py     # valuation, metrics, app, charts (seconds)
pytest -q tests
node tests/parity_test.js        # needs: npm install playwright
python src/video.py              # demo video, needs ffmpeg
python src/fetch.py              # optional: refresh data/source from the web
```

## Files

- `src/data.py` reads the saved sources.
- `src/valuation.py` holds the DCF, residual income, reverse DCF and comps.
- `data/assumptions.json` holds every judgment, with its reason.
- `src/report.py` writes the outputs.
- `app/engine.js`, `app/index.html`, `src/build_app.py`, `src/parity.py` make the app and its parity cases.
- `src/charts.py`, `src/video.py` make the charts and the demo.

## Development process and use of AI

I built this with Claude (Anthropic) as a pair programmer. I chose the companies, the method and the judgment calls, which are all written down with reasons in `data/assumptions.json`. Claude helped collect the sources, write the models, the JavaScript port and the tests. The models are checked against closed-form cases in `tests/`. The app is checked value by value against Python. Every input is a saved, dated page, so the valuation can be audited and rerun.

## Sources

- Financial statements and market data: stockanalysis.com pages for BVC:ECOPETROL, BVC:ISA, BVC:GEB, BVC:CIBEST, BVC:CELSIA and the US-listed peers (saved in `data/source/`).
- Colombia 10-year government bond yield and inflation: https://tradingeconomics.com/colombia/government-bond-yield, https://tradingeconomics.com/colombia/inflation-cpi
- Damodaran, A. Country default spreads and risk premiums: https://pages.stern.nyu.edu/~adamodar/New_Home_Page/datafile/ctryprem.html
- Damodaran, A. Betas by sector (US), January 2026: https://pages.stern.nyu.edu/~adamodar/New_Home_Page/datafile/Betas.html
- Damodaran, A. (2012). Investment Valuation, 3rd ed. Wiley.
- Koller, T., Goedhart, M. and Wessels, D. (2020). Valuation: Measuring and Managing the Value of Companies, 7th ed. McKinsey & Company / Wiley.
