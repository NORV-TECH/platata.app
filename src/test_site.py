# Guards for the website behind "Coming soon" (Monti, 1 Dec 2026). Run: python3 -I -X utf8 src/test_site.py
#   - preview/ is a fresh build of src/ (src/build.py --check);
#   - every page is kept out of search engines (noindex, and robots.txt disallows /preview/); the front page stays "Coming soon";
#   - ONE set of pages (WEBSITE-ONE-1): Platata's, with Download shown and Apply / "powered by" as empty hidden slots that brand.js fills
#     on a partner's address from the database; no partner list and no partner copy is built here (src/test_brand.mjs tests brand.js);
#   - the site is hosted on Firebase (firebase.json: site platata-web, /api/brand -> siteBrand, src/ never published);
#   - every link inside the site resolves to a built page or a real file;
#   - Monti's words rules: nothing says "coming soon" or "free", no other company is named, no Facebook / Instagram / Meta;
#   - only clean screens are used (the ones in Spanish or pesos were removed).
import io, json, os, re, subprocess, sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(HERE, "preview")
r = subprocess.run([sys.executable, "-I", "-X", "utf8", os.path.join(HERE, "src", "build.py"), "--check"], capture_output=True, text=True)
assert r.returncode == 0 and "SITE-CHECK OK" in r.stdout, r.stdout + r.stderr
robots = io.open(os.path.join(HERE, "robots.txt"), encoding="utf-8").read()
assert "Disallow: /preview/" in robots, "search engines stay out of the new site until it moves to the front"
assert "Coming soon" in io.open(os.path.join(HERE, "index.html"), encoding="utf-8").read(), "platata.app itself stays Coming soon"

pages = {}
for root, _, files in os.walk(OUT):
    for f in files:
        if f.endswith(".html"):
            path = os.path.join(root, f)
            pages["/" + os.path.relpath(path, HERE).replace(os.sep, "/")] = io.open(path, encoding="utf-8").read()
cat = json.load(io.open(os.path.join(HERE, "src", "data", "catalog.json"), encoding="utf-8"))["types"]
leaf = 0
for t in cat:
    for k in t["s"]:
        leaf += len(k["s"]) or 0
root = "/preview"
must = [root + "/index.html"] + [root + "/%s/index.html" % t["k"] for t in cat] + [root + "/%s/features/index.html" % t["k"] for t in cat]
must += [root + "/%s/%s/index.html" % (t["k"], k["k"]) for t in cat for k in t["s"]]
must += [root + "/%s/%s/%s/index.html" % (t["k"], k["k"], x["k"]) for t in cat for k in t["s"] for x in k["s"]]
missing = [m for m in must if m not in pages]
assert not missing, missing[:5]
for u, h in pages.items():
    head = h.split("</head>")[0]
    assert '<script src="/preview/brand.js"></script>' in head, (u, "brand.js loads in <head>, before the first paint")
    assert '<small data-brand="powered" hidden></small>' in h and "<small>powered by" not in h, (u, "Platata's pages never say powered by under the logo")
    assert re.search(r'<a class="btn" data-door="download" href="/preview/download/">Download the app</a><a class="btn" data-door="apply" href="/preview/apply/" hidden>Apply</a>', h), u
    assert '<a data-root-only href="/preview/partners/">Partners</a>' in h, u
assert len(must) == 1 + 4 + 4 + sum(len(t["s"]) for t in cat) + leaf
assert os.path.exists(os.path.join(OUT, "brand.js")) and not os.path.exists(os.path.join(OUT, "p")), "one set of pages; no partner copies"
assert not os.path.exists(os.path.join(HERE, "src", "data", "partners.json")), "the partner list is the database (Platata_partners), not a file"
for u, h in pages.items():
    assert '<meta name="robots" content="noindex, nofollow">' in h, u
    text = re.sub(r"<(script|style)[^>]*>[\s\S]*?</\1>", " ", h)
    text = re.sub(r"<[^>]+>", " ", text).lower()
    for bad in ("coming soon", "free", "facebook", "instagram", "meta", "whatsapp"):
        assert not re.search(r"\b%s\b" % re.escape(bad), text), (u, bad)
    plain = re.sub(r"<[^>]+>", " ", re.sub(r"<(script|style)[^>]*>[\s\S]*?</\1>", " ", h))
    for brand in (r"\bClover\b", r"\bSquare\b", r"\bToast (POS|Inc)", r"\bFiserv\b"):  # brands, not food (avocado toast)
        assert not re.search(brand, plain), (u, brand)
    for href in set(re.findall(r'(?:href|src)="(/[^"#?]*)', h)):
        if href.endswith("/"):
            assert href + "index.html" in pages or os.path.exists(os.path.join(HERE, href.strip("/"), "index.html")), (u, href)
        else:
            assert os.path.exists(os.path.join(HERE, href.strip("/"))), (u, href)
for bad in ("services-prices", "services-clients", "restaurants-waiter", "restaurants-addons", "features-online"):
    assert not any(bad in h for h in pages.values()), "a screen in Spanish or pesos, or one that names Meta, is not on the site: " + bad
# INDUSTRY-RATES-1: every page names a kind the partner portal sets rates for; every homepage has the rate line under its button
kinds = set(json.load(io.open(os.path.join(HERE, "src", "data", "industry-kinds.json"), encoding="utf-8"))["kinds"])
for u, h in pages.items():
    m = re.search(r'<html lang="en" data-industry="([a-z0-9-]+)">', h)
    assert m and m.group(1) in kinds, (u, "names a kind from the portal's sheet")
for u in [m for m in must if not m.endswith("/features/index.html")]:
    assert '<p class="rate" data-rate hidden></p>' in pages[u], (u, "the rate line under the button")
assert re.search(r'data-industry="barberia"', pages["/preview/services/beauty/barberia/index.html"])
assert re.search(r'data-industry="food-truck"', pages["/preview/platito/index.html"])
# Firebase hosts it (Monti, 1 Dec 2026: "Everything has to go to Firebase")
fb = json.load(io.open(os.path.join(HERE, "firebase.json"), encoding="utf-8"))["hosting"]
assert fb["site"] == "platata-web" and fb["public"] == "." and "src/**" in fb["ignore"]
assert {"source": "/api/brand", "function": {"functionId": "siteBrand", "region": "us-central1"}} in fb["rewrites"]
assert json.load(io.open(os.path.join(HERE, ".firebaserc"), encoding="utf-8"))["projects"]["default"] == "platata-app"
import shutil
if shutil.which("node"):
    rb = subprocess.run(["node", os.path.join(HERE, "src", "test_brand.mjs")], capture_output=True, text=True)
    assert rb.returncode == 0 and "BRAND-TESTS OK" in rb.stdout, rb.stdout + rb.stderr
print("SITE-TESTS OK: %d pages, one website" % len(pages))
