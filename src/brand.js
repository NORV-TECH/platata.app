/* Which partner's copy of the website is this? (WEBSITE-ONE-1, Monti 1 Dec 2026: "It has to become one website on the Firebase";
   "one website rules them all, even for our partners ... powered by ... the only difference".)
   ONE set of pages. On platata.app they are Platata's: Download, no "powered by". On <name>.platata.app they are that partner's copy:
   the partner is read from the database (GET /api/brand?site=<name>, Platata_partners), and the page shows "powered by <name>", its
   phone and help line, and Apply instead of Download. No partner list lives in the website.
   On a preview address (Firebase's *.web.app, or this computer) ?partner=<name> shows that partner's copy; ?partner= clears it.
   Every page also shows the card rate for its kind of business (data-industry), from the partner's "Your rates" in the partner portal,
   or Platata Processing's on platata.app (INDUSTRY-RATES-1); the page already carries Platata's recommended rate, in its own language.
   A partner's copy never goes into Google (the SEO plan, Monti 2 Dec 2026): noindex, added here before anything else.
   Loaded in <head> on purpose: on a partner's address the Download button is hidden before the first paint, never flashed. */
(function () {
  "use strict";
  var RESERVED = { www: 1, partners: 1, api: 1, app: 1, shops: 1, store: 1, hq: 1, admin: 1, mail: 1, help: 1, status: 1, docs: 1, dev: 1, preview: 1, platata: 1 };
  var NAME = /^[a-z0-9]([a-z0-9-]{0,28}[a-z0-9])?$/;
  var KEY = "platataPartner";
  // the rate sheet's line names, in the page's language (src/words.py RATE_WORDS says the same)
  var LINES = {
    en: { "In person": "in person", "Sales under $15": "for sales under $15", "Invoices and keyed": "for invoices and keyed", "Recurring and online": "for recurring and online", "Cards": "for cards", "Bank payments": "for bank payments" },
    es: { "In person": "en persona", "Sales under $15": "en ventas de menos de $15", "Invoices and keyed": "en facturas y tecleadas", "Recurring and online": "en pagos recurrentes y en línea", "Cards": "con tarjeta", "Bank payments": "en pagos por banco" }
  };
  var POWERED = { en: "powered by ", es: "con " };

  function ok(s) { return !!s && NAME.test(s) && !RESERVED[s]; }
  function langOf(doc) { var l = doc.documentElement && doc.documentElement.getAttribute ? doc.documentElement.getAttribute("lang") : "en"; return l === "es" ? "es" : "en"; }

  /** The partner's site name for this address, or null for Platata itself. `stored` is the preview choice kept for the visit. */
  function siteFor(host, search, stored) {
    host = String(host || "").toLowerCase();
    var m = /^([a-z0-9-]+)\.platata\.app$/.exec(host);
    if (m) return ok(m[1]) ? m[1] : null;
    if (!(/\.web\.app$/.test(host) || /\.firebaseapp\.com$/.test(host) || host === "localhost" || host === "127.0.0.1")) return null;
    var q = /[?&]partner=([^&#]*)/.exec(search || "");
    var s = q ? decodeURIComponent(q[1]).toLowerCase() : (stored || "");
    return ok(s) ? s : null;
  }

  /** INDUSTRY-RATES-1: the rate lines for this page's kind of business: [["2.5% + 15¢", "in person"], ...]. */
  function rateParts(rates, slug, lang) {
    if (!rates || !rates.plans || !rates.assign) return [];
    var plan = rates.assign[slug] || rates.assign.restaurant, lines = rates.plans[plan] || [], words = LINES[lang] || LINES.en;
    return lines.map(function (l) {
      var label = String(l[0]), text = String(l[1]);
      if (lang === "es") text = text.replace(/ each$/, " cada uno");
      return [text, words[label] || (lang === "es" ? label.toLowerCase() : "for " + label.toLowerCase())];
    });
  }
  function rateLine(rates, slug, lang) {
    return rateParts(rates, slug, lang || "en").map(function (p) { return p[0] + " " + p[1]; }).join(" · ");
  }
  function showRate(doc, rates) {
    var lang = langOf(doc), parts = rateParts(rates, doc.documentElement.getAttribute("data-industry"), lang);
    if (!parts.length) return;
    each(doc, "[data-rate]", function (e) {
      var pre = (e.getAttribute && e.getAttribute("data-pre")) || (lang === "es" ? "Tarifa con tarjeta:" : "Card rate:");
      if (!doc.createElement) { e.textContent = pre + " " + rateLine(rates, doc.documentElement.getAttribute("data-industry"), lang); e.hidden = false; return; }
      while (e.firstChild) e.removeChild(e.firstChild);
      e.appendChild(doc.createTextNode(pre + " "));
      parts.forEach(function (p, i) {
        if (i) e.appendChild(doc.createTextNode(" · "));
        var b = doc.createElement("b"); b.textContent = p[0]; e.appendChild(b);
        e.appendChild(doc.createTextNode(" " + p[1]));
      });
      e.hidden = false;
    });
  }

  function each(doc, sel, fn) { var list = doc.querySelectorAll(sel); for (var i = 0; i < list.length; i++) fn(list[i]); }

  /** Turn Platata's page into the partner's copy. */
  function fill(doc, b) {
    var name = String(b.name || ""), lang = langOf(doc);
    each(doc, '[data-door="download"],[data-root-only]', function (e) { e.hidden = true; });
    each(doc, '[data-door="apply"]', function (e) { e.hidden = false; });
    each(doc, '[data-brand="powered"]', function (e) { e.textContent = POWERED[lang] + name; e.hidden = false; });
    each(doc, '[data-brand="with"]', function (e) { e.textContent = (lang === "es" ? ", con " : ", with ") + name; e.hidden = false; });
    each(doc, '[data-brand="name"]', function (e) { e.textContent = name; });
    var help = [b.phone, b.help].filter(function (x) { return !!x; }).join(" · ");
    each(doc, '[data-brand="help"]', function (e) { e.textContent = help; e.hidden = !help; });
    if (b.rates) showRate(doc, b.rates);
  }

  /** A partner's copy stays out of Google (it is Platata's page at another address). */
  function noindex(doc) {
    if (!doc.head || doc.querySelector('meta[name="robots"][data-partner]')) return;
    var m = doc.createElement("meta");
    m.setAttribute("name", "robots"); m.setAttribute("content", "noindex, nofollow"); m.setAttribute("data-partner", "");
    doc.head.appendChild(m);
  }

  if (typeof window !== "undefined") window.PlatataBrand = { siteFor: siteFor, fill: fill, rateLine: rateLine, rateParts: rateParts, showRate: showRate, noindex: noindex };
  if (typeof document === "undefined" || typeof location === "undefined") return;

  var stored = "";
  try {
    stored = sessionStorage.getItem(KEY) || "";
    var q = /[?&]partner=([^&#]*)/.exec(location.search);
    if (q) { stored = decodeURIComponent(q[1]).toLowerCase(); if (ok(stored)) sessionStorage.setItem(KEY, stored); else sessionStorage.removeItem(KEY); }
  } catch (e) {}
  var site = siteFor(location.hostname, location.search, stored);
  function whenReady(fn) { if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", fn); else fn(); }
  if (!site) {
    // platata.app itself: Platata Processing's live rates (INDUSTRY-RATES-1); a page with no /api (a local file) keeps the rate it was built with
    fetch("/api/brand?site=platata").then(function (r) { return r.ok ? r.json() : null; })
      .then(function (b) { if (b && b.rates) whenReady(function () { showRate(document, b.rates); }); }, function () {});
    return;
  }

  var root = document.documentElement;
  noindex(document);
  root.classList.add("partner-host");
  function done() { root.classList.remove("partner-host"); }
  fetch("/api/brand?site=" + encodeURIComponent(site))
    .then(function (r) { return r.ok ? r.json() : null; })
    .then(function (b) { whenReady(function () { if (b && b.name) fill(document, b); done(); }); },
          function () { whenReady(done); });
})();
