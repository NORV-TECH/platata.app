// WEBSITE-ONE-1: brand.js decides whose copy of the website a visitor sees. Run: node src/test_brand.mjs
//   platata.app = Platata (no partner); <name>.platata.app = that partner; reserved names (www, partners, ...) are never a partner;
//   ?partner= works only on a preview address (*.web.app, this computer), never on platata.app; fill() swaps Download for Apply.
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { createContext, runInContext } from "node:vm";

const src = readFileSync(new URL("./brand.js", import.meta.url), "utf8");
const ctx = { window: {} };
createContext(ctx);
runInContext(src, ctx);
const { siteFor, fill } = ctx.window.PlatataBrand;

assert.equal(siteFor("platata.app", ""), null);
assert.equal(siteFor("platata.app", "?partner=example"), null, "never on platata.app itself");
assert.equal(siteFor("www.platata.app", ""), null);
assert.equal(siteFor("partners.platata.app", ""), null);
assert.equal(siteFor("example.platata.app", ""), "example");
assert.equal(siteFor("EXAMPLE.platata.app", ""), "example");
assert.equal(siteFor("a.b.platata.app", ""), null);
assert.equal(siteFor("platata-web.web.app", "?partner=example"), "example");
assert.equal(siteFor("platata-web.web.app", "", "example"), "example", "the preview choice lasts the visit");
assert.equal(siteFor("platata-web.web.app", "?partner=", "example"), null, "?partner= clears it");
assert.equal(siteFor("localhost", "?partner=www"), null);
assert.equal(siteFor("evil.example.com", "?partner=example"), null, "an unknown address is never a partner");

function el(attrs) { return Object.assign({ hidden: false, textContent: "" }, attrs); }
const dl = el({}), ap = el({ hidden: true }), root = el({}), pw = el({ hidden: true }), wi = el({ hidden: true }), nm = el({ textContent: "Platata" }), hp = el({ hidden: true });
const map = { "[data-rate]": [], '[data-door="download"],[data-root-only]': [dl, root], '[data-door="apply"]': [ap], '[data-brand="powered"]': [pw], '[data-brand="with"]': [wi],
  '[data-brand="name"]': [nm], '[data-brand="help"]': [hp] };
const doc = { querySelectorAll: (s) => { assert.ok(map[s], "unknown selector " + s); return map[s]; } };
fill(doc, { name: "Example", phone: "(555) 010-0000", help: "" });
assert.equal(dl.hidden, true); assert.equal(root.hidden, true); assert.equal(ap.hidden, false);
assert.equal(pw.textContent, "powered by Example"); assert.equal(pw.hidden, false);
assert.equal(wi.textContent, ", with Example"); assert.equal(nm.textContent, "Example");
assert.equal(hp.textContent, "(555) 010-0000"); assert.equal(hp.hidden, false);
// INDUSTRY-RATES-1: the page shows the rate of the plan its kind of business is on
const { rateLine, showRate } = ctx.window.PlatataBrand;
const RATES = { plans: { counter: [["In person", "2.5% + 15\u00a2"]], bigjobs: [["In person", "2.7% + 15\u00a2"], ["Invoices and keyed", "2.9% + 30\u00a2"]], small: [["Sales under $15", "2.75% + 8\u00a2"]] },
  assign: { restaurant: "counter", barberia: "counter", plomeria: "bigjobs", coffee: "small" } };
assert.equal(rateLine(RATES, "barberia"), "2.5% + 15\u00a2 in person");
assert.equal(rateLine(RATES, "plomeria"), "2.7% + 15\u00a2 in person \u00b7 2.9% + 30\u00a2 for invoices and keyed");
assert.equal(rateLine(RATES, "coffee"), "2.75% + 8\u00a2 for sales under $15");
assert.equal(rateLine(RATES, "nobody"), "2.5% + 15\u00a2 in person", "an unknown kind falls back to the restaurant plan");
assert.equal(rateLine(null, "barberia"), "");
const slot = el({ hidden: true });
showRate({ documentElement: { getAttribute: () => "plomeria" }, querySelectorAll: (s) => (s === "[data-rate]" ? [slot] : []) }, RATES);
assert.equal(slot.hidden, false);
assert.equal(slot.textContent, "Card rate: 2.7% + 15\u00a2 in person \u00b7 2.9% + 30\u00a2 for invoices and keyed");
console.log("BRAND-TESTS OK");
