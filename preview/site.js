/* The Platata website's one script (WEBSITE-A-1). Built by src/build.py into preview/site.js. Every word and every tab's text is already
   in the page (Google reads tab text only if it is there without a tap); this only shows and hides: the tabs, the part a tab points at
   (its real screens), light or dark, and the three steps of Apply. */
(function () {
  "use strict";
  var root = document.documentElement;
  function each(sel, fn, from) { Array.prototype.forEach.call((from || document).querySelectorAll(sel), fn); }

  // light or dark, kept for the visitor (the same key the head script reads before the first paint)
  each("[data-mode]", function (b) {
    b.addEventListener("click", function () {
      var t = root.getAttribute("data-theme") === "dark" ? "light" : "dark";
      root.setAttribute("data-theme", t);
      try { localStorage.setItem("platataTheme", t); } catch (e) {}
    });
  });

  // tabs: one row of buttons, one panel each; arrows move along the row
  each("[role=tablist]", function (list) {
    var tabs = list.querySelectorAll("[role=tab]");
    function pick(tab, focus) {
      Array.prototype.forEach.call(tabs, function (t) {
        var on = t === tab, panel = document.getElementById(t.getAttribute("aria-controls"));
        t.setAttribute("aria-selected", on ? "true" : "false");
        t.tabIndex = on ? 0 : -1;
        if (panel) panel.hidden = !on;
      });
      if (focus) tab.focus();
    }
    Array.prototype.forEach.call(tabs, function (t, i) {
      t.addEventListener("click", function () { pick(t); });
      t.addEventListener("keydown", function (e) {
        var n = e.key === "ArrowRight" ? i + 1 : e.key === "ArrowLeft" ? i - 1 : -1;
        if (n < 0 && e.key !== "ArrowLeft") return;
        e.preventDefault();
        pick(tabs[(n + tabs.length) % tabs.length], true);
      });
    });
  });

  // a part of a tab: its real screens in the box beside it
  function img(s, alt) {
    var base = "/img/site/s/" + s[1], h = '<img class="lt' + (s[4] ? " hd" : "") + '" src="' + base + '-L.webp" alt="' + alt + '" width="' + s[2] + '" height="' + s[3] + '">';
    return h + (s[4] ? '<img class="dk" src="' + base + '-D.webp" alt="" width="' + s[2] + '" height="' + s[3] + '">' : "");
  }
  function device(s, alt) {
    return '<div class="' + (s[0] === "t" ? "tab" : "phone") + '"><div class="s" style="aspect-ratio:' + s[2] + " / " + s[3] + '">' + img(s, alt) + "</div></div>";
  }
  function esc(s) { return String(s).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;"); }
  each(".a-item[data-s]", function (b) {
    b.addEventListener("click", function () {
      var panel = b.closest(".a-body"), show = panel && panel.querySelector(".a-show"), s;
      try { s = JSON.parse(b.getAttribute("data-s")); } catch (e) { return; }
      each(".a-item", function (x) { x.setAttribute("aria-pressed", x === b ? "true" : "false"); }, panel);
      if (!show) return;
      var alt = esc((b.querySelector("b") || b).textContent), t = s.filter(function (x) { return x[0] === "t"; }), p = s.filter(function (x) { return x[0] === "p"; });
      show.className = "a-show " + (t.length && p.length ? "duo" : t.length ? "wide" : p.length > 1 ? "pair" : "solo");
      show.innerHTML = s.map(function (x) { return device(x, alt); }).join("");
    });
  });

  // Apply (a partner's copy): three short steps
  each("form.ap", function (f) {
    function step(n) {
      f.setAttribute("data-step", n);
      each(".ap-steps span", function (s, i) { s.className = i + 1 < n ? "done" : i + 1 === n ? "on" : ""; }, f);
      each(".ap-row", function (r, i) { r.hidden = i + 1 !== n; }, f);
      var first = f.querySelector(".ap-row:not([hidden]) input, .ap-row:not([hidden]) select");
      if (first && n > 1) first.focus();
    }
    f.addEventListener("submit", function (e) { e.preventDefault(); });
    each("[data-next]", function (b) { b.addEventListener("click", function () { step(Number(f.getAttribute("data-step") || 1) + 1); }); }, f);
    step(1);
  });
  each("[data-apfocus]", function (a) {
    a.addEventListener("click", function (e) {
      var f = document.querySelector("form.ap input");
      if (f) { e.preventDefault(); f.focus(); }
    });
  });
})();
