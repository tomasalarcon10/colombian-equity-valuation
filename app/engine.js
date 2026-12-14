// Twin of src/valuation.py (dcf, residual_income, solve, reverse). tests/parity_test.js checks they agree.
(function () {
  "use strict";
  function dcf(p) {
    const n = p.years, k = p.explicit_years;
    let rev = p.revenue, prev = p.revenue, pv = 0.0;
    const rows = [];
    for (let y = 1; y <= n; y++) {
      const g = y <= k ? p.growth : p.growth + (p.terminal_growth - p.growth) * (y - k) / (n - k);
      const m = p.ebit_margin0 + (p.ebit_margin - p.ebit_margin0) * Math.min(y, k) / k;
      rev = prev * (1 + g);
      const ebit = rev * m, nopat = ebit * (1 - p.tax_rate), reinv = (rev - prev) / p.sales_to_capital, fcff = nopat - reinv;
      const df = Math.pow(1 + p.wacc, -y);
      pv += fcff * df;
      rows.push([y, g, rev, m, ebit, nopat, reinv, fcff, df]);
      prev = rev;
    }
    const gt = p.terminal_growth;
    const nopatT = rows[rows.length - 1][4] * (1 + gt) * (1 - p.tax_rate);
    const fcffT = nopatT * (1 - gt / p.wacc);
    const tv = fcffT / (p.wacc - gt);
    const pvTv = tv * Math.pow(1 + p.wacc, -n);
    const ev = pv + pvTv;
    const equity = ev + p.cash + p.investments - p.debt - p.minority;
    return { value_per_share: equity / p.shares, ev, equity, pv_fcff: pv, pv_terminal: pvTv, terminal_share: pvTv / ev, rows };
  }
  function residualIncome(p) {
    const n = p.years, k = p.explicit_years, coe = p.cost_of_equity;
    let bv = p.book_equity, pv = 0.0;
    const rows = [];
    for (let y = 1; y <= n; y++) {
      const roe = p.roe0 + (p.roe - p.roe0) * Math.min(y, k) / k;
      const g = y <= k ? p.growth : p.growth + (p.terminal_growth - p.growth) * (y - k) / (n - k);
      const excess = (roe - coe) * bv, df = Math.pow(1 + coe, -y);
      pv += excess * df;
      rows.push([y, roe, bv, excess, df]);
      bv = bv * (1 + g);
    }
    const gt = p.terminal_growth;
    const tv = (p.roe - coe) * bv / (coe - gt);
    const pvTv = tv * Math.pow(1 + coe, -n);
    const equity = p.book_equity + pv + pvTv;
    return { value_per_share: equity / p.shares, equity, pv_excess: pv, pv_terminal: pvTv, rows };
  }
  function solve(f, lo, hi, target, iters = 100) {
    const flo = f(lo) - target, fhi = f(hi) - target;
    if (flo > 0 || fhi < 0) return null;
    for (let i = 0; i < iters; i++) { const mid = (lo + hi) / 2; if (f(mid) - target < 0) lo = mid; else hi = mid; }
    return (lo + hi) / 2;
  }
  function reverse(model, p, price) {
    if (model === "dcf") {
      return { implied_ebit_margin: solve(m => dcf({ ...p, ebit_margin: m }).value_per_share, -0.2, 0.9, price),
        implied_growth: solve(x => dcf({ ...p, growth: x }).value_per_share, -0.1, 0.4, price),
        implied_wacc: solve(x => -dcf({ ...p, wacc: x }).value_per_share, p.terminal_growth + 0.005, 0.40, -price) };
    }
    return { implied_roe: solve(r => residualIncome({ ...p, roe: r }).value_per_share, 0.0, 0.6, price),
      implied_cost_of_equity: solve(x => -residualIncome({ ...p, cost_of_equity: x }).value_per_share, p.terminal_growth + 0.005, 0.40, -price) };
  }
  window.Valuation = { dcf, residualIncome, solve, reverse };
})();
