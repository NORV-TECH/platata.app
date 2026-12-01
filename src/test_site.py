# Guards for the website behind "Coming soon" (Monti, 1 Dec 2026). Run: python3 -I -X utf8 src/test_site.py
#   - preview/ is a fresh build of src/ (src/build.py --check);
#   - every page is kept out of search engines (noindex, and robots.txt disallows /preview/); the front page stays "Coming soon";
#   - every partner (Platata included) gets every page; a partner's pages carry "powered by" and Apply, Platata's carry Download;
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
partners = json.load(io.open(os.path.join(HERE, "src", "data", "partners.json"), encoding="utf-8"))["partners"]
leaf = 0
for t in cat:
    for k in t["s"]:
        leaf += len(k["s"]) or 0
for p in partners:
    root = "/preview" if p.get("root") else "/preview/p/" + p["slug"]
    must = [root + "/index.html"] + [root + "/%s/index.html" % t["k"] for t in cat] + [root + "/%s/features/index.html" % t["k"] for t in cat]
    must += [root + "/%s/%s/index.html" % (t["k"], k["k"]) for t in cat for k in t["s"]]
    must += [root + "/%s/%s/%s/index.html" % (t["k"], k["k"], x["k"]) for t in cat for k in t["s"] for x in k["s"]]
    missing = [m for m in must if m not in pages]
    assert not missing, (p["slug"], missing[:5])
    mine = {u: h for u, h in pages.items() if u.startswith(root + "/") and (p.get("root") is not True or not u.startswith("/preview/p/"))}
    for u, h in mine.items():
        if p.get("root"):
            assert "<small>powered by" not in h and ">Download the app<" in h and ">Apply<" not in h, u
        else:
            assert ("<small>powered by " + p["name"]) in h and ">Apply<" in h and ">Download the app<" not in h and ">Partners<" not in h, u
assert len(must) == 1 + 4 + 4 + sum(len(t["s"]) for t in cat) + leaf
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
# Platata Processing is Platata: one partner, the root, no copies (Monti, 1 Dec 2026)
assert [p["slug"] for p in partners] == ["platata", "example"] and partners[0]["root"] and partners[0]["door"] == "download" and partners[0]["portal"] == "Platata Processing"
assert partners[1]["demo"] is True and partners[1]["door"] == "apply", "example is the pretend partner every partner follows (Monti, 1 Dec 2026)"
assert sorted({u.split("/")[3] for u in pages if u.startswith("/preview/p/")}) == ["example"], "the only partner copy is example's"
# ...but the copy for another partner still works: built into a scratch folder, never published
import shutil, tempfile
sys.path.insert(0, os.path.join(HERE, "src"))
import build as B
tmp = tempfile.mkdtemp()
try:
    os.makedirs(os.path.join(tmp, "img"))
    B.build(tmp, [{"slug": "northline", "name": "Northline Payments", "door": "apply", "phone": "(888) 555-0110", "help": ""}])
    h = io.open(os.path.join(tmp, "p", "northline", "services", "beauty", "barberia", "index.html"), encoding="utf-8").read()
    assert "<small>powered by Northline Payments" in h and ">Apply<" in h and ">Download the app<" not in h and "(888) 555-0110" in h
    assert os.path.exists(os.path.join(tmp, "p", "northline", "apply", "index.html"))
finally:
    shutil.rmtree(tmp, ignore_errors=True)
print("SITE-TESTS OK: %d pages, %d partners" % (len(pages), len(partners)))
