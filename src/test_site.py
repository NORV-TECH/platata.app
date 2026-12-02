# Guards for the website, design A (WEBSITE-A-1, Monti 2 Dec 2026). Run: python3 -I -X utf8 src/test_site.py
#   - preview/ is a fresh build of src/ (src/build.py --check); every page exists in English AND Spanish (Monti: "you got to keep
#     languages, Spanish, English"), for every business type, kind, food style and trade, plus Hardware, Compare, Switching, Themes;
#   - Google (the SEO plan, Monti 2 Dec 2026): one H1, a title and description of its own (no two pages share a title), a canonical address,
#     its twin in the other language (hreflang en / es / x-default), breadcrumbs (BreadcrumbList) below Home, every tab's text in the page
#     (one panel per tab, none empty), alt text on every screen; a style whose menu is a near-copy stays out of the sitemap;
#   - each kind, style and trade opens on its OWN ready list from the app (menu, services, shelf), in the page's language;
#   - kept out of search engines until launch (noindex, and robots.txt disallows /preview/); the front page stays "Coming soon";
#   - ONE set of pages (WEBSITE-ONE-1): Platata's, with Download shown and Apply / "powered by" as hidden slots brand.js fills on a partner's
#     address; no partner list; the card rate for the page's kind is in the page, from the partner portal's sheet (INDUSTRY-RATES-1);
#   - every old address (before the English addresses) still works and sends the visitor on;
#   - every link and every screen resolves; Monti's words rules: never "free" / "gratis", never "coming soon", no Facebook / Instagram /
#     Meta / WhatsApp; other companies (Square, Toast, Clover, SpotOn) are named only on Compare and Switching and in the door
#     "Switching from Toast or Square?" (Monti, 2 Dec 2026: "the comparison against Square ... switch from Square");
#   - hosted on Firebase (firebase.json: site platata-web, /api/brand -> siteBrand, src/ never published).
import io, json, os, re, subprocess, sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(HERE, "src"))
OUT = os.path.join(HERE, "preview")
r = subprocess.run([sys.executable, "-I", "-X", "utf8", os.path.join(HERE, "src", "build.py"), "--check"], capture_output=True, text=True)
assert r.returncode == 0 and "SITE-CHECK OK" in r.stdout, r.stdout + r.stderr
import build as B  # noqa: E402
import words as W  # noqa: E402

assert not B.LAUNCHED and B.BASE == "/preview", "the site stays behind Coming soon until Monti says launch"
robots = io.open(os.path.join(HERE, "robots.txt"), encoding="utf-8").read()
assert "Disallow: /preview/" in robots, "search engines stay out of the new site until it moves to the front"
assert "Coming soon" in io.open(os.path.join(HERE, "index.html"), encoding="utf-8").read(), "platata.app itself stays Coming soon"

pages = {}
for root, _, files in os.walk(OUT):
    for f in files:
        if f.endswith(".html"):
            path = os.path.join(root, f)
            pages["/" + os.path.relpath(path, HERE).replace(os.sep, "/")] = io.open(path, encoding="utf-8").read()
site = json.load(io.open(os.path.join(HERE, "src", "data", "site.json"), encoding="utf-8"))
kinds = set(json.load(io.open(os.path.join(HERE, "src", "data", "industry-kinds.json"), encoding="utf-8"))["kinds"])

# every page, in both languages
paths = [[], ["hardware"], ["compare"], ["switch"], ["themes"], ["download"], ["apply"], ["partners"]]
for tk in W.TYPE_ORDER:
    paths += [[W.TYPES[tk]["slug"]], [W.TYPES[tk]["slug"], "features"]]
for k in site["restaurants"]:
    paths += [["restaurants", k["k"]]] + [["restaurants", k["k"], x["k"]] for x in k["styles"]]
for k in site["services"]:
    paths += [["services", k["k"]]] + [["services", k["k"], x["k"]] for x in k["trades"]]
paths += [["grocery", k["k"]] for k in site["grocery"]]
assert len(paths) == 8 + 8 + 28 + 181 + 9 + 88 + 6 == 328, len(paths)
real = {}
for p in paths:
    for i, lang in enumerate(("en", "es")):
        u = "/preview" + ("/es" if i else "") + "/" + "".join(x + "/" for x in p) + "index.html"
        assert u in pages, ("missing", u)
        real[u] = (p, i)
titles = {}
for u, (p, i) in real.items():
    h = pages[u]
    head = h.split("</head>")[0]
    me = u[:-len("index.html")]
    en, es = "/preview/" + "".join(x + "/" for x in p), "/preview/es/" + "".join(x + "/" for x in p)
    assert '<html lang="%s" data-industry="' % ("es" if i else "en") in h, (u, "the page says its language")
    m = re.search(r'data-industry="([a-z0-9-]+)"', h)
    assert m and m.group(1) in kinds, (u, "names a kind from the partner portal's rate sheet")
    assert '<script src="/preview/brand.js"></script>' in head, (u, "brand.js loads in <head>, before the first paint")
    assert '<meta name="robots" content="noindex, nofollow">' in head, (u, "out of Google until launch")
    assert len(re.findall(r"<h1[ >]", h)) == 1, (u, "one H1")
    t = re.search(r"<title>([^<]+)</title>", head).group(1)
    assert t not in titles, (u, "a title of its own", titles.get(t))
    titles[t] = u
    assert re.search(r'<meta name="description" content="[^"]{40,}">', head), (u, "a description of its own")
    assert '<link rel="canonical" href="https://platata.app%s">' % me in head, (u, "canonical: its own clean address")
    for lang, href in (("en", en), ("es", es), ("x-default", en)):
        assert '<link rel="alternate" hreflang="%s" href="https://platata.app%s">' % (lang, href) in head, (u, "its twin", lang)
    if p:
        ld = json.loads(re.search(r'<script type="application/ld\+json">(.+?)</script>', head).group(1).replace("<\\/", "</"))
        assert ld["@type"] == "BreadcrumbList" and ld["itemListElement"][-1]["item"] == "https://platata.app" + me, (u, "breadcrumbs end at the page")
        assert '<nav class="crumbs"' in h
    # every tab's text is in the page: one panel per tab, none empty
    ntab = len(re.findall(r'role="tab" ', h))
    panels = re.findall(r'<section class="[^"]*" role="tabpanel"[^>]*>(.*?)</section>', h, re.S)
    assert ntab == len(panels), (u, "one panel per tab", ntab, len(panels))
    assert all(len(re.sub(r"<[^>]+>", "", x).strip()) > 20 for x in panels), (u, "no empty tab")
    assert len(re.findall(r'aria-selected="true"', h)) == len(re.findall(r'role="tablist"', h)), u
    for alt in re.findall(r'<img class="lt[^"]*" [^>]*?alt="([^"]*)"', h):
        assert alt.strip(), (u, "every screen has alt text")
    # one website, Platata's; the partner's slots are there and hidden
    assert '<small data-brand="powered" hidden></small>' in h, u
    assert re.search(r'<a class="btn" data-door="download" href="/preview/%sdownload/">' % ("es/" if i else ""), h), u
    assert re.search(r'<a class="btn" data-door="apply" data-apfocus href="[^"]+" hidden>', h), u
    assert '<form class="ap" data-door="apply" hidden' in h and '<div data-door="download">' in h, (u, "Download shown, Apply hidden")
    assert re.search(r'<a data-root-only href="/preview/%spartners/">' % ("es/" if i else ""), h), u
    assert re.search(r'<p class="rate" data-rate data-pre="[^"]+">[^<]+<b>[0-9.]+% \+ \d+¢</b>', h), (u, "the card rate for its kind")
    # words
    text = re.sub(r"<(script|style)[^>]*>[\s\S]*?</\1>", " ", h)
    text = re.sub(r"<[^>]+>", " ", text)
    low = text.lower()
    for bad in ("coming soon", "free", "gratis", "gratuito", "gratuita", "próximamente", "facebook", "instagram", "meta", "whatsapp"):
        # like the app's ShopFreeWordsGuardTest: a hyphenated food word ("Gluten-free", "Alcohol-free") is a property, never a price
        assert not re.search(r"(?<!-)\b%s\b" % re.escape(bad), low), (u, bad)
    if p[:1] not in (["compare"], ["switch"]):
        door = text.replace(W.U["switch"][0], " ").replace(W.U["switch"][1], " ")
        for brand in (r"\bClover\b", r"\bSquare\b", r"\bToast\b", r"\bSpotOn\b"):
            assert not re.search(brand, door), (u, "another company is named only on Compare and Switching", brand)
    assert not re.search(r"\bFiserv\b", text), u

# each kind, style and trade opens on its own ready list, in its language
diner = pages["/preview/es/restaurants/burgers/diner/index.html"]
assert "Tu menú viene listo." in diner and "Hamburguesa con queso" in diner and "$4.99" in diner, "the diner's own menu, in Spanish"
assert "Club sandwich" in pages["/preview/restaurants/burgers/diner/index.html"]
barber = pages["/preview/services/beauty/barbershop/index.html"]
assert "Your services come ready." in barber and "Haircut" in barber and 'data-industry="barberia"' in barber
assert "Corte de cabello" in pages["/preview/es/services/beauty/barbershop/index.html"]
assert "Queso fresco" in pages["/preview/grocery/bodega/index.html"] and "Pechuga de pollo" in pages["/preview/es/grocery/butcher/index.html"]
assert 'data-industry="food-truck"' in pages["/preview/food-trucks/index.html"]
assert "<b>2.5% + 15¢</b> in person" in barber and "<b>2.75% + 8¢</b> en ventas de menos de $15" in diner, "the sheet's recommended rate, in the page's language"
# a near-copy style stays out of the sitemap; every other page is in it, with its twin
smap = io.open(os.path.join(OUT, "sitemap.xml"), encoding="utf-8").read()
near = [x["k"] for k in site["restaurants"] for x in k["styles"] if x["near"]]
assert near == ["boba-cafe-and-snack-shop"], near
assert "/boba-cafe-and-snack-shop/" not in smap and "/apply/" not in smap
assert smap.count("<url>") == 2 * (328 - 1 - 1), smap.count("<url>")
assert smap.count('hreflang="es"') == smap.count("<url>")
# the old addresses still work
moved = json.load(io.open(os.path.join(HERE, "src", "data", "addresses.json"), encoding="utf-8"))
for old, new in [("services/beauty/barberia", "services/beauty/barbershop"), ("platito", "food-trucks"), ("platito/features", "food-trucks/features"),
                 ("restaurants/arepas-empanadas-and-pupusas/areperia-venezolana", "restaurants/arepas-empanadas-and-pupusas/venezuelan-arepa-bar")]:
    h = pages["/preview/%s/index.html" % old]
    assert 'location.replace("/preview/%s/" + location.search' % new in h and '<meta name="robots" content="noindex">' in h, old
n_moved = len([1 for u in pages if 'http-equiv="refresh"' in pages[u]])
assert n_moved == len(moved["trade"]) + len(moved["style"]) + 2, n_moved
# every link, every screen
for u, h in pages.items():
    for href in set(re.findall(r'(?:href|src)="(/[^"#?]*)', h)):
        if href.endswith("/"):
            assert href + "index.html" in pages or os.path.exists(os.path.join(HERE, href.strip("/"), "index.html")), (u, href)
        else:
            assert os.path.exists(os.path.join(HERE, href.strip("/"))), (u, href)
    for s in re.findall(r'data-s="([^"]+)"', h):
        for d in json.loads(s.replace("&quot;", '"')):
            assert os.path.exists(os.path.join(HERE, "img", "site", "s", d[1] + "-L.webp")), (u, d[1])
            assert not d[4] or os.path.exists(os.path.join(HERE, "img", "site", "s", d[1] + "-D.webp")), (u, d[1])
for bad in ("services-prices", "services-clients", "restaurants-waiter", "restaurants-addons", "features-online"):
    assert not any(bad in h for h in pages.values()), "a screen in Spanish or pesos, or one that names Meta, is not on the site: " + bad
assert os.path.exists(os.path.join(OUT, "brand.js")) and not os.path.exists(os.path.join(OUT, "p")), "one set of pages; no partner copies"
assert not os.path.exists(os.path.join(HERE, "src", "data", "partners.json")), "the partner list is the database (Platata_partners), not a file"
# Firebase hosts it (Monti, 1 Dec 2026: "Everything has to go to Firebase")
fb = json.load(io.open(os.path.join(HERE, "firebase.json"), encoding="utf-8"))["hosting"]
assert fb["site"] == "platata-web" and fb["public"] == "." and "src/**" in fb["ignore"]
assert {"source": "/api/brand", "function": {"functionId": "siteBrand", "region": "us-central1"}} in fb["rewrites"]
assert json.load(io.open(os.path.join(HERE, ".firebaserc"), encoding="utf-8"))["projects"]["default"] == "platata-app"
import shutil  # noqa: E402
if shutil.which("node"):
    rb = subprocess.run(["node", os.path.join(HERE, "src", "test_brand.mjs")], capture_output=True, text=True)
    assert rb.returncode == 0 and "BRAND-TESTS OK" in rb.stdout, rb.stdout + rb.stderr
print("SITE-TESTS OK: %d pages in English and Spanish, %d old addresses, one website" % (len(real), n_moved))
