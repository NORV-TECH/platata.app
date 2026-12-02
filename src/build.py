# The Platata website (Monti, 1 Dec 2026: "We need to start ... building the website online. Just leave it behind our coming soon ...
# the home page, and then it breaks to our business types, and then it breaks to the sub-business types, all of them ... each one has to
# be very simple and explain to them why they should use Platata ... we should let them drill down"). And: "our website is their website
# ... we should simplify it so we are essentially a partner."
#
# ONE website for everyone (WEBSITE-ONE-1, Monti 1 Dec 2026: "It has to become one website on the Firebase"). These are Platata's
# pages; Platata IS Platata Processing, so they carry Download and no "powered by". A partner's copy is the SAME pages at
# <name>.platata.app: src/brand.js reads the partner from the database (GET /api/brand, Platata_partners) and shows "powered by <name>"
# and Apply instead of Download. No partner list lives here. The words come from src/data/catalog.json, the app's own data (ready menus
# per restaurant kind, ready service lists per trade). Hosted on Firebase (firebase.json, site platata-web).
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
PLAY = "https://play.google.com/store/apps/details?id=tata.fijando.su.plata"
# INDUSTRY-RATES-1 (Monti, 2 Dec 2026: "The rate always should show everywhere ... services, different rates"): every page names the
# kind of business it is about (one of the partner portal's kinds); brand.js shows that partner's rate for it (Platata Processing's
# on platata.app), read from /api/brand. A sub-kind that is a kind in the portal's sheet is itself; otherwise its kind's default.
KINDS = set(json.load(io.open(os.path.join(DATA, "industry-kinds.json"), encoding="utf-8"))["kinds"])
R_KIND = {"cafes-and-coffee-shops": "coffee", "boba-and-bubble-tea": "coffee", "ice-cream-acai-and-juices": "coffee", "desserts-and-sweets": "coffee",
          "drink-shops": "coffee", "bakeries-and-panaderias": "coffee", "bars-cantinas-and-botequins": "bar", "burgers": "quick-service",
          "hot-dogs-and-street-fast-food": "quick-service", "chicken-and-rotisserie": "quick-service", "pizza-and-italian": "quick-service",
          "tacos-and-mexican": "quick-service", "sandwiches-and-delis": "quick-service", "arepas-empanadas-and-pupusas": "quick-service"}
S_KIND = {"beauty": "peluqueria", "fitness": "gym", "kids-classes": "tutoring", "home-services": "handyman", "cleaning": "house-cleaning",
          "auto": "taller-mecanico", "repairs": "celulares", "pets": "veterinaria", "more": "gym"}
G_KIND = {"bodega": "bodega", "corner-store": "bodega", "farmers-market": "farmers-market", "bakery": "bakery", "butcher": "butcher", "deli": "deli"}


def industry_for(path):
    t = path[0] if path else ""
    kind = path[1] if len(path) > 1 else ""
    if t == "services":
        if len(path) > 2 and path[2] in KINDS:
            return path[2]
        return S_KIND.get(kind, "peluqueria")
    if t == "restaurants":
        return R_KIND.get(kind, "restaurant")
    if t == "grocery":
        return G_KIND.get(kind, "grocery")
    if t == "platito":
        return "food-truck"
    return "restaurant"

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
    """The website: Platata's pages, which every partner's address also shows (brand.js fills in the partner)."""
    def __init__(self):
        self.root = BASE

    def url(self, *parts):
        return self.root + "/" + "".join(x + "/" for x in parts)

    def door(self):
        # Platata's door is Download; on a partner's address brand.js hides it and shows Apply
        return ('<a class="btn" data-door="download" href="%s">Download the app</a><a class="btn" data-door="apply" href="%s" hidden>Apply</a>'
                % (self.url("download"), self.url("apply")))

    def page(self, path, title, desc, body, crumbs=()):
        powered = '<small data-brand="powered" hidden></small>'
        nav = "".join('<a href="%s">%s</a>' % (self.url(k), e(TYPE[k]["title"])) for k in TYPE)
        nav += '<a data-root-only href="%s">Partners</a>' % self.url("partners")
        cr = ""
        if crumbs:
            cr = '<nav class="crumbs" aria-label="Where you are"><a href="%s">Home</a>%s</nav>' % (self.root + "/", "".join(
                ' <span aria-hidden="true">›</span> ' + ('<a href="%s">%s</a>' % (u, e(n)) if u else '<span>%s</span>' % e(n)) for n, u in crumbs))
        help_line = '<span data-brand="help" hidden></span>'
        doc = TEMPLATE
        for k, v in dict(title=e(title), desc=e(desc), home=self.root + "/", logo_extra=powered, nav=nav, door=self.door(), crumbs=cr,
                         body=body, name='<span data-brand="name">Platata</span>', help=help_line, privacy="/en/privacy/", base=BASE,
                         industry=industry_for(path)).items():
            doc = doc.replace("@@%s@@" % k, v)
        f = os.path.join(OUT, *path, "index.html")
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

    def rate_slot(self):
        return '<p class="rate" data-rate hidden></p>'

    def cta(self, line):
        what = ('<span data-door="download">Download Platata and start today.</span>'
                '<span data-door="apply" hidden>Apply, and once you\'re approved, download Platata and start.</span>')
        return '<section class="cta"><div><h2>%s</h2><p>%s</p></div>%s</section>' % (e(line), what, self.door())

    def features_link(self, tk):
        return '<p class="more"><a href="%s">See every feature for %s ›</a></p>' % (self.url(tk, "features"), e(TYPE[tk]["title"].lower()))

    # ── the pages ───────────────────────────────────────────────────────────────────
    def home(self):
        lead = 'Run your business from your phone<span data-brand="with" hidden></span>.'
        body = (('<section class="hero"><div class="left"><h1>%s</h1><p class="say">The register on your counter. The business in your pocket.</p>'
                 '<div class="row">%s</div>' % (lead, self.door())) + self.rate_slot() +
                '</div><div class="stage" aria-hidden="true"><div class="reg"><img src="/img/coming/register.webp" alt=""></div>'
                '<div class="ph"><img class="light" src="/img/coming/workspace-light.webp" alt=""><img class="dark" src="/img/coming/workspace-dark.webp" alt=""></div></div></section>')
        body += '<h2 class="sec">What kind of business is yours?</h2>' + self.cards([(TYPE[k]["title"], TYPE[k]["line"], self.url(k)) for k in TYPE])
        body += self.why("business") + self.cta("Start your business on Platata.")
        self.page([], "Platata", "Run your business from your phone.", body)

    def type_page(self, t):
        tk = t["k"]; T = TYPE[tk]
        body = ('<section class="top"><div><h1>Platata for %s</h1><p class="say">%s</p>%s' + self.rate_slot() + '</div></section>') % (e(T["title"].lower()), e(T["line"]), self.door())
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
        body = ('<section class="top"><div><p class="eyebrow">Platata for</p><h1>%s</h1><p class="say">%s</p>%s' + self.rate_slot() + '</div></section>') % (e(k["n"]), e(say), self.door())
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
        body = ('<section class="top"><div><p class="eyebrow">Platata for</p><h1>%s</h1><p class="say">%s</p>%s' + self.rate_slot() + '</div></section>') % (e(x["n"]), e(say), self.door())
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
        # only a partner's address links here; the partner's name is filled in by brand.js
        who = '<span data-brand="name">your card company</span>'
        fields = "".join('<label class="field"><span>%s</span><input type="%s" name="%s" autocomplete="%s"></label>' % (e(a), t, n, ac) for a, t, n, ac in (
            ("Business name", "text", "business", "organization"), ("Your name", "text", "name", "name"), ("Mobile", "tel", "mobile", "tel"),
            ("Email", "email", "email", "email"), ("Card sales a month (about)", "text", "volume", "off")))
        body = ('<section class="top"><div><h1>Apply with %s</h1><p class="say">%s reviews your application. Once you\'re approved, you get a code by text: '
                'download Platata, type the code, and take cards on your phone.</p></div></section>'
                '<form class="apply" onsubmit="return false"><label class="field"><span>Your business</span><select name="type">%s</select></label>%s'
                '<button class="btn" type="submit" disabled>Send application</button><p class="note">Applications open when %s goes live.</p></form>'
                % (who, who, "".join('<option>%s</option>' % e(TYPE[k]["title"]) for k in TYPE), fields, who))
        self.page(["apply"], "Apply", "Apply for card payments.", body, [("Apply", None)])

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
        self.download(); self.partners(); self.apply()
        shutil.copyfile(os.path.join(HERE, "src", "brand.js"), os.path.join(OUT, "brand.js"))


TEMPLATE = io.open(os.path.join(HERE, "src", "page.html"), encoding="utf-8").read()


def build(out=OUT):
    global OUT
    OUT = out
    for d in os.listdir(out) if os.path.isdir(out) else []:
        if d != "img":
            shutil.rmtree(os.path.join(out, d)) if os.path.isdir(os.path.join(out, d)) else os.remove(os.path.join(out, d))
    Site().build()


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
