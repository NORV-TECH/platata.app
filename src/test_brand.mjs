// WEBSITE-ONE-1 / WEBSITE-A-1: brand.js decides whose copy of the website a visitor sees. Run: node src/test_brand.mjs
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

function el(attrs) { return Object.assign({ hidden: false, textContent: "", getAttribute(k) { return this.attrs && this.attrs[k]; } }, attrs); }
function docOf(lang, industry, map) {
  return { documentElement: { getAttribute: (k) => (k === "lang" ? lang : industry) }, querySelectorAll: (s) => { assert.ok(map[s], "unknown selector " + s); return map[s]; } };
}
for (const [lang, powered] of [["en", "powered by Example"], ["es", "con Example"]]) {
  const dl = el({}), ap = el({ hidden: true }), root = el({}), pw = el({ hidden: true }), wi = el({ hidden: true }), nm = el({ textContent: "Platata" }), hp = el({ hidden: true });
  const map = { "[data-rate]": [], '[data-door="download"],[data-root-only]': [dl, root], '[data-door="apply"]': [ap], '[data-brand="powered"]': [pw], '[data-brand="with"]': [wi],
    '[data-brand="name"]': [nm], '[data-brand="help"]': [hp] };
  fill(docOf(lang, "restaurant", map), { name: "Example", phone: "(555) 010-0000", help: "" });
  assert.equal(dl.hidden, true); assert.equal(root.hidden, true); assert.equal(ap.hidden, false);
  assert.equal(pw.textContent, powered, "the partner's name under the logo, in the page's language"); assert.equal(pw.hidden, false);
  assert.equal(nm.textContent, "Example");
  assert.equal(hp.textContent, "(555) 010-0000"); assert.equal(hp.hidden, false);
}
// INDUSTRY-RATES-1: the page shows the rate of the plan its kind of business is on, in the page's language
const { rateLine, showRate } = ctx.window.PlatataBrand;
const RATES = { plans: { counter: [["In person", "2.5% + 15¢"]], bigjobs: [["In person", "2.7% + 15¢"], ["Invoices and keyed", "2.9% + 30¢"]], small: [["Sales under $15", "2.75% + 8¢"]],
  rent: [["Cards", "2.9% + 30¢"], ["Bank payments", "$1.00 each"]] }, assign: { restaurant: "counter", barberia: "counter", plomeria: "bigjobs", coffee: "small", buildings: "rent" } };
assert.equal(rateLine(RATES, "barberia"), "2.5% + 15¢ in person");
assert.equal(rateLine(RATES, "plomeria"), "2.7% + 15¢ in person · 2.9% + 30¢ for invoices and keyed");
assert.equal(rateLine(RATES, "coffee"), "2.75% + 8¢ for sales under $15");
assert.equal(rateLine(RATES, "coffee", "es"), "2.75% + 8¢ en ventas de menos de $15");
assert.equal(rateLine(RATES, "buildings", "es"), "2.9% + 30¢ con tarjeta · $1.00 cada uno en pagos por banco");
assert.equal(rateLine(RATES, "nobody"), "2.5% + 15¢ in person", "an unknown kind falls back to the restaurant plan");
assert.equal(rateLine(null, "barberia"), "");
const slot = el({ hidden: true, attrs: { "data-pre": "Card rate · Plumbing:" } });
showRate(docOf("en", "plomeria", { "[data-rate]": [slot] }), RATES);
assert.equal(slot.hidden, false);
assert.equal(slot.textContent, "Card rate · Plumbing: 2.7% + 15¢ in person · 2.9% + 30¢ for invoices and keyed");
// the words brand.js uses for the rate lines are the website's own (src/words.py RATE_WORDS)
const words = readFileSync(new URL("./words.py", import.meta.url), "utf8");
for (const [label, en, es] of [["In person", "in person", "en persona"], ["Sales under $15", "for sales under $15", "en ventas de menos de $15"], ["Invoices and keyed", "for invoices and keyed", "en facturas y tecleadas"],
  ["Recurring and online", "for recurring and online", "en pagos recurrentes y en línea"], ["Cards", "for cards", "con tarjeta"], ["Bank payments", "for bank payments", "en pagos por banco"]]) {
  assert.ok(words.includes(`"${label}": ["${en}", "${es}"]`), label);
  assert.equal(rateLine({ plans: { x: [[label, "1%"]] }, assign: { restaurant: "x" } }, "k"), "1% " + en);
  assert.equal(rateLine({ plans: { x: [[label, "1%"]] }, assign: { restaurant: "x" } }, "k", "es"), "1% " + es);
}
console.log("BRAND-TESTS OK");
