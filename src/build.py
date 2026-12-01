# The Platata website (Monti, 1 Dec 2026: "We need to start ... building the website online. Just leave it behind our coming soon ...
# the home page, and then it breaks to our business types, and then it breaks to the sub-business types, all of them ... each one has to
# be very simple and explain to them why they should use Platata ... we should let them drill down"). And: "our website is their website
# ... we should simplify it so we are essentially a partner."
#
# ONE website for everyone: every site is a partner in src/data/partners.json. Platata is partner #1 (root: true, door "download"): its
# pages are /preview/... . Every other partner gets the same pages at /preview/p/<slug>/..., with "powered by <name>" under the logo and
# an Apply door instead of Download. The words come from src/data/catalog.json, the app's own data (ready menus per restaurant kind, ready
# service lists per trade). Nothing else differs.
#
# Behind "Coming soon": platata.app/ stays the coming-soon page; this builds platata.app/preview/ (noindex, and robots.txt keeps search
# engines out). Moving it to the front later is one step.
#   python3 -I -X utf8 src/build.py          writes preview/
#   python3 -I -X utf8 src/build.py --check  fails if preview/ differs from a fresh build
import html, io, json, os, shutil, sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(HERE, "preview")
DATA = os.path.join(HERE, "src", "data")
BASE = "/preview"
CATALOG = json.load(io.open(os.path.join(DATA, "catalog.json"), encoding="utf-8"))["types"]
PARTNERS = json.load(io.open(os.path.join(DATA, "partners.json"), encoding="utf-8"))["partners"]
PLAY = "https://play.google.com/store/apps/details?id=tata.fijando.su.plata"

TYPE = {  # the four business types: the word for one business, a short line, the three real screens, the features worth showing
    "restaurants": {"noun": "restaurant", "title": "Restaurants", "line": "Take orders at the table or the counter, send them to the kitchen, and get paid.",
                    "shots": ["restaurants-till", "restaurants-kitchen", "restaurants-tables"],
                    "features": [["Take the order", "Each item, how many, and who took it.", "restaurants-till"],
                                 ["Tables", "Pick the table; its ticket stays open until it pays.", "restaurants-tables"],
                                 ["The kitchen screen", "Orders go to the kitchen the moment they're taken.", "restaurants-kitchen"]]},
    "services": {"noun": "business", "title": "Services", "line": "Your agenda, your clients and your prices, and get paid when the job is done.",
                 "shots": ["services-agenda", "services-booking", "features-cards"],
                 "features": [["Your agenda", "Every appointment for today and tomorrow, with the client and the price.", "services-agenda"],
                              ["Each booking", "Charge it, move it, or cancel it.", "services-booking"],
                              ["Take cards", "Customers tap their card on your phone.", "features-cards"]]},
    "grocery": {"noun": "store", "title": "Grocery & corner stores", "line": "Scan, weigh and sell, and know what's on the shelf.",
                "shots": ["grocery-scanner", "grocery-shelf", "grocery-weighed"],
                "features": [["Scan to sell", "The phone's camera reads the barcode.", "grocery-scanner"],
                             ["Sold by weight", "Fruit, meat and cheese by the pound.", "grocery-weighed"],
                             ["What's on the shelf", "See what you have and what's running low.", "grocery-shelf"]]},
    "platito": {"noun": "food truck", "title": "Food trucks", "line": "Sell from your truck, your cart or your stand, with only your phone.",
                "shots": ["features-platito", "features-cards", "features-selling"],
                "features": [["Sell from your phone", "Your menu on your phone; tap and sell.", "features-platito"],
                             ["Take cards", "Customers tap their card on your phone.", "features-cards"],
                             ["Your menu on the register", "Every item with its price, ready to tap.", "features-selling"]]},
}
GENERAL = [["Your team", "Who works when, and what each one sold.", "features-team"], ["Your numbers", "Today's sales, the week, the month.", "features-reports"]]
WHY = [["Nothing to buy", "Platata runs on the phone you already have. No register to buy."],
       ["Take cards on your phone", "Customers tap their card on your phone, once your card company approves you."],
       ["Ready for your business", "Your menu or your list of services comes ready, made for your kind of business."]]


def e(x):
    return html.escape(str(x), quote=True)


def plural(n, one, many):
    return "%d %s" % (n, one if n == 1 else many)


class Site:
    """One partner's copy of the website."""
    def __init__(self, p):
        self.p = p
        self.root = BASE if p.get("root") else BASE + "/p/" + p["slug"]

    def url(self, *parts):
        return self.root + "/" + "".join(x + "/" for x in parts)

    def door(self):
        if self.p.get("door") == "apply":
            return '<a class="btn" href="%s">Apply</a>' % self.url("apply")
        return '<a class="btn" href="%s">Download the app</a>' % self.url("download")

    def page(self, path, title, desc, body, crumbs=()):
        p = self.p
        powered = '<small>powered by %s</small>' % e(p["name"]) if not p.get("root") else ""
        nav = "".join('<a href="%s">%s</a>' % (self.url(k), e(TYPE[k]["title"])) for k in TYPE)
        if p.get("root"):
            nav += '<a href="%s">Partners</a>' % self.url("partners")
        cr = ""
        if crumbs:
            cr = '<nav class="crumbs" aria-label="Where you are"><a href="%s">Home</a>%s</nav>' % (self.root + "/", "".join(
                ' <span aria-hidden="true">›</span> ' + ('<a href="%s">%s</a>' % (u, e(n)) if u else '<span>%s</span>' % e(n)) for n, u in crumbs))
        help_line = ""
        if not p.get("root") and (p.get("phone") or p.get("help")):
            help_line = "<span>%s</span>" % " · ".join(e(x) for x in (p.get("phone"), p.get("help")) if x)
        doc = TEMPLATE
        for k, v in dict(title=e(title), desc=e(desc), home=self.root + "/", logo_extra=powered, nav=nav, door=self.door(), crumbs=cr,
                         body=body, name=e(p["name"]), help=help_line, privacy="/en/privacy/").items():
            doc = doc.replace("@@%s@@" % k, v)
        f = os.path.join(OUT, *self.root[len(BASE):].strip("/").split("/"), *path, "index.html") if self.root != BASE else os.path.join(OUT, *path, "index.html")
        os.makedirs(os.path.dirname(f), exist_ok=True)
        io.open(f, "w", encoding="utf-8", newline="\n").write(doc)

    # ── the pieces ──────────────────────────────────────────────────────────────────
    def why(self, noun):
        items = "".join('<div class="why"><b>%s</b><span>%s</span></div>' % (e(a), e(b.replace("your business", "your " + noun))) for a, b in WHY)
        return '<section class="whys" aria-label="Why Platata">%s</section>' % items

    def phones(self, shots):
        return '<div class="phones">%s</div>' % "".join(
            '<figure class="phone"><img src="%s/img/%s.png" alt="" loading="lazy" width="640" height="900"></figure>' % (BASE, s) for s in shots)

    def cards(self, items):
        return '<div class="cards">%s</div>' % "".join(
            '<a class="card" href="%s"><b>%s</b>%s<span class="go" aria-hidden="true">›</span></a>' % (u, e(n), '<span>%s</span>' % e(d) if d else "")
            for n, d, u in items)

    def cta(self, line):
        what = "Apply, and once you're approved, download Platata and start." if self.p.get("door") == "apply" else "Download Platata and start today."
        return '<section class="cta"><div><h2>%s</h2><p>%s</p></div>%s</section>' % (e(line), e(what), self.door())

    def features_link(self, tk):
        return '<p class="more"><a href="%s">See every feature for %s ›</a></p>' % (self.url(tk, "features"), e(TYPE[tk]["title"].lower()))

    # ── the pages ───────────────────────────────────────────────────────────────────
    def home(self):
        lead = "Run your business from your phone." if self.p.get("root") else "Run your business from your phone, with %s." % self.p["name"]
        body = ('<section class="hero"><div class="left"><h1>%s</h1><p class="say">The register on your counter. The business in your pocket.</p>'
                '<div class="row">%s</div></div><div class="stage" aria-hidden="true"><div class="reg"><img src="/img/coming/register.webp" alt=""></div>'
                '<div class="ph"><img class="light" src="/img/coming/workspace-light.webp" alt=""><img class="dark" src="/img/coming/workspace-dark.webp" alt=""></div></div></section>'
                % (e(lead), self.door()))
        body += '<h2 class="sec">What kind of business is yours?</h2>' + self.cards([(TYPE[k]["title"], TYPE[k]["line"], self.url(k)) for k in TYPE])
        body += self.why("business") + self.cta("Start your business on Platata.")
        self.page([], "Platata", "Run your business from your phone.", body)

    def type_page(self, t):
        tk = t["k"]; T = TYPE[tk]
        body = '<section class="top"><div><h1>Platata for %s</h1><p class="say">%s</p>%s</div></section>' % (e(T["title"].lower()), e(T["line"]), self.door())
        body += self.phones(T["shots"]) + self.why(T["noun"])
        if t["s"]:
            items = []
            for k in t["s"]:
                d = ("%s, %s ready" % (plural(k["items"], "menu item", "menu items"), plural(k["categories"], "category", "categories"))) if tk == "restaurants" else \
                    (", ".join(x["n"] for x in k["s"][:4]) + ("…" if len(k["s"]) > 4 else "") if tk == "services" else "")
                items.append((k["n"], d, self.url(tk, k["k"])))
            body += '<h2 class="sec">%s</h2>' % ("What kind of restaurant?" if tk == "restaurants" else "What do you do?" if tk == "services" else "What kind of store?")
            body += self.cards(items)
        body += self.features_link(tk) + self.cta("Start your %s on Platata." % T["noun"])
        self.page([tk], "Platata for " + T["title"].lower(), T["line"], body, [(T["title"], None)])

    def kind_page(self, t, k):
        tk = t["k"]; T = TYPE[tk]
        if tk == "restaurants":
            say = "The menu comes ready: %s in %s, with sizes, sides and combos." % (plural(k["items"], "item", "items"), plural(k["categories"], "category", "categories"))
        elif tk == "services":
            say = "Pick what you do. Your list of services comes ready, with prices you can change."
        else:
            say = T["line"]
        body = '<section class="top"><div><p class="eyebrow">Platata for</p><h1>%s</h1><p class="say">%s</p>%s</div></section>' % (e(k["n"]), e(say), self.door())
        if k["s"]:
            items = [(x["n"], x.get("d") or (", ".join(x.get("cats", [])[:3])), self.url(tk, k["k"], x["k"])) for x in k["s"]]
            body += '<h2 class="sec">%s</h2>' % ("Which one is yours?") + self.cards(items)
        body += self.phones(T["shots"]) + self.why(T["noun"]) + self.features_link(tk) + self.cta("Start your %s on Platata." % T["noun"])
        self.page([tk, k["k"]], k["n"] + " · Platata", say, body, [(T["title"], self.url(tk)), (k["n"], None)])

    def sub_page(self, t, k, x):
        tk = t["k"]; T = TYPE[tk]
        if tk == "restaurants":
            say = x["d"]
            ready = "Your menu comes ready: %s in %s from Platata's %s menu. Change anything, add your own." % (plural(k["items"], "item", "items"), plural(k["categories"], "category", "categories"), k["n"])
        else:
            say = "Your list of services comes ready%s." % (": " + ", ".join(x["cats"][:5]) if x.get("cats") else "")
            ready = "%s ready to sell, each with a price you set." % plural(x.get("services", 0), "service", "services") if x.get("services") else ""
        body = '<section class="top"><div><p class="eyebrow">Platata for</p><h1>%s</h1><p class="say">%s</p>%s</div></section>' % (e(x["n"]), e(say), self.door())
        if ready:
            body += '<p class="ready">%s</p>' % e(ready)
        body += self.phones(T["shots"]) + self.why(T["noun"]) + self.features_link(tk) + self.cta("Open yours with Platata.")
        self.page([tk, k["k"], x["k"]], x["n"] + " · Platata", say, body, [(T["title"], self.url(tk)), (k["n"], self.url(tk, k["k"])), (x["n"], None)])

    def features_page(self, tk):
        T = TYPE[tk]
        rows = "".join('<div class="feat"><figure class="phone"><img src="%s/img/%s.png" alt="" loading="lazy" width="640" height="900"></figure><div><h3>%s</h3><p>%s</p></div></div>'
                       % (BASE, s, e(a), e(b)) for a, b, s in T["features"] + GENERAL)
        body = '<section class="top"><div><h1>Every feature for %s</h1><p class="say">Real screens from the app.</p></div></section><div class="feats">%s</div>' % (e(T["title"].lower()), rows)
        body += self.cta("Start your %s on Platata." % T["noun"])
        self.page([tk, "features"], "Platata features for " + T["title"].lower(), "Real screens from the app.", body, [(T["title"], self.url(tk)), ("Features", None)])

    def download(self):
        body = ('<section class="top"><div><h1>Get Platata</h1><p class="say">On Android phones today. The iPhone app isn\'t out yet.</p>'
                '<a class="btn" href="%s">Get it on Google Play</a></div></section>' % PLAY) + self.why("business")
        self.page(["download"], "Get Platata", "Download Platata.", body, [("Get Platata", None)])

    def apply(self):
        p = self.p
        fields = "".join('<label class="field"><span>%s</span><input type="%s" name="%s" autocomplete="%s"></label>' % (e(a), t, n, ac) for a, t, n, ac in (
            ("Business name", "text", "business", "organization"), ("Your name", "text", "name", "name"), ("Mobile", "tel", "mobile", "tel"),
            ("Email", "email", "email", "email"), ("Card sales a month (about)", "text", "volume", "off")))
        body = ('<section class="top"><div><h1>Apply with %s</h1><p class="say">%s reviews your application. Once you\'re approved, you get a code by text: '
                'download Platata, type the code, and take cards on your phone.</p></div></section>'
                '<form class="apply" onsubmit="return false"><label class="field"><span>Your business</span><select name="type">%s</select></label>%s'
                '<button class="btn" type="submit" disabled>Send application</button><p class="note">Applications open when %s goes live.</p></form>'
                % (e(p["name"]), e(p["name"]), "".join('<option>%s</option>' % e(TYPE[k]["title"]) for k in TYPE), fields, e(p["name"])))
        self.page(["apply"], "Apply with " + p["name"], "Apply for card payments.", body, [("Apply", None)])

    def partners(self):
        body = ('<section class="top"><div><h1>Platata for card companies</h1><p class="say">Your own copy of this website, with "powered by" you. '
                'Shops apply with you, you approve them in your own system, and they run their business on Platata.</p>'
                '<a class="btn" href="https://partners.platata.app/">Partner sign in</a></div></section>'
                '<section class="whys"><div class="why"><b>Your website</b><span>Every page of this site, at your own address, with your Apply button.</span></div>'
                '<div class="why"><b>Your campaigns</b><span>Point a campaign at one kind of business, and advertise it on YouTube.</span></div>'
                '<div class="why"><b>Your 25%</b><span>Of what your shops pay Platata for services, for as long as they keep paying.</span></div></section>')
        self.page(["partners"], "Platata for card companies", "Partners.", body, [("Partners", None)])

    def build(self):
        self.home()
        for t in CATALOG:
            self.type_page(t); self.features_page(t["k"])
            for k in t["s"]:
                self.kind_page(t, k)
                for x in k["s"]:
                    self.sub_page(t, k, x)
        if self.p.get("root"):
            self.download(); self.partners()
        else:
            self.apply()


TEMPLATE = io.open(os.path.join(HERE, "src", "page.html"), encoding="utf-8").read()


def build(out=OUT, partners=None):
    global OUT
    OUT = out
    for d in os.listdir(out) if os.path.isdir(out) else []:
        if d != "img":
            shutil.rmtree(os.path.join(out, d)) if os.path.isdir(os.path.join(out, d)) else os.remove(os.path.join(out, d))
    for p in (partners if partners is not None else PARTNERS):
        Site(p).build()


if __name__ == "__main__":
    if "--check" in sys.argv:
        import filecmp, tempfile
        tmp = tempfile.mkdtemp(); shutil.copytree(os.path.join(HERE, "preview", "img"), os.path.join(tmp, "img")); build(tmp)
        cmp = filecmp.dircmp(os.path.join(HERE, "preview"), tmp)
        def diff(c):
            return c.left_only + c.right_only + c.diff_files + [x for s in c.subdirs.values() for x in diff(s)]
        bad = diff(cmp); shutil.rmtree(tmp)
        if bad:
            raise SystemExit("preview/ is not a fresh build: %s" % bad[:5])
        print("SITE-CHECK OK")
    else:
        build()
        n = sum(len(f) for _, _, f in os.walk(OUT))
        print("SITE-BUILT %d files in preview/" % n)
