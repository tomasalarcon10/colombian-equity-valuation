// app/engine.js against src/valuation.py on outputs/parity_cases.json, then the page in Chromium.
const fs = require("fs"), path = require("path");
const root = path.resolve(__dirname, "..");
global.window = {};
eval(fs.readFileSync(path.join(root, "app/engine.js"), "utf8"));
const V = window.Valuation;
const cases = JSON.parse(fs.readFileSync(path.join(root, "outputs/parity_cases.json"), "utf8"));
const model = JSON.parse(fs.readFileSync(path.join(root, "outputs/model.json"), "utf8"));
let n = 0, bad = 0, worst = 0;
const near = (a, b, what) => { n++; if (a === null || b === null) { if (a !== b) { bad++; console.log("null", what, a, b); } return; }
  const d = Math.abs(a - b) / Math.max(1, Math.abs(b)); if (d > worst) worst = d; if (d > 1e-9) { bad++; if (bad < 6) console.log("mismatch", what, a, b); } };
for (const c of cases) {
  const r = c.model === "dcf" ? V.dcf(c.params) : V.residualIncome(c.params);
  near(r.value_per_share, c.value, "value");
  r.rows.forEach((row, i) => row.forEach((x, j) => near(x, c.rows[i][j], "row")));
  const rv = V.reverse(c.model, c.params, model.companies[c.company].price);
  for (const k of Object.keys(c.reverse)) near(rv[k], c.reverse[k], "reverse " + k);
}
console.log(`engine parity: ${cases.length} cases, ${n} values, worst relative gap ${worst.toExponential(2)}, ${bad} mismatches`);
(async () => {
  const { chromium } = require("playwright");
  const b = await chromium.launch(process.env.BP ? { executablePath: process.env.BP } : {});
  const p = await b.newPage({ viewport: { width: 1500, height: 1000 } });
  const errs = []; p.on("pageerror", e => errs.push(String(e)));
  if (process.env.PLOTLY_JS) await p.route(/cdnjs/, r => r.fulfill({ path: process.env.PLOTLY_JS, contentType: "text/javascript" }));
  await p.goto("file://" + path.join(root, "outputs/valuation.html"));
  await p.waitForTimeout(1000);
  let ui = 0;
  for (const t of Object.keys(model.companies)) {
    await p.click(`#tabs button[data-t="${t}"]`);
    await p.waitForTimeout(200);
    const shown = await p.$eval("#liveval", e => e.textContent);
    const base = cases.find(c => c.company === t && JSON.stringify(c.params) === JSON.stringify(model.companies[t].scenarios.base));
    if (shown !== Math.round(base.value).toLocaleString("en-US")) { ui++; console.log("ui", t, shown, base.value); }
  }
  console.log(`browser: 4 companies, ${ui} mismatches, ${errs.length} page errors`);
  if (errs.length) console.log(errs.slice(0, 3));
  await b.close();
  const ok = bad === 0 && ui === 0 && errs.length === 0;
  console.log(ok ? "PASS" : "FAIL"); process.exit(ok ? 0 : 1);
})();
