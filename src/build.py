# The Platata website, design A (WEBSITE-A-1, Monti 2 Dec 2026: "Yes, I like this. Let's go with this. We'll enhance it as we go").
# Every page is a homepage: Home -> the four business types -> each kind -> each food style or trade, in English and Spanish
# (Spanish at /es/...), light and dark, computer and phone. ONE set of pages for everyone (WEBSITE-ONE-1): on platata.app they are
# Platata's (Download); on <name>.platata.app src/brand.js turns them into that partner's copy (Apply, "powered by"), read from the database.
#
# Google (the SEO plan, Monti 2 Dec 2026): every page has its own title and description, one H1, its breadcrumbs (BreadcrumbList), its
# Spanish or English twin (hreflang), a canonical address with no ?c=, alt text on every screen, and ALL of its tab text in the page when it
# loads (tabs only show and hide). Each kind, style and trade opens on its own ready list from the app (src/data/site.json). A food style
# whose menu is a near-copy of a sibling's stays out of Google. Partner copies never go into Google (brand.js adds noindex there; at launch
# they move to their own hosting site that sends X-Robots-Tag: noindex).
#
# Behind "Coming soon": platata.app/ stays the coming-soon page; this builds platata.app/preview/ (noindex, robots.txt keeps it out).
# Moving it to the front is one switch, LAUNCHED (Monti's word only).
#   python3 -I -X utf8 src/build.py          writes preview/
#   python3 -I -X utf8 src/build.py --check  fails if preview/ differs from a fresh build
import html, io, json, os, shutil, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import words as W  # noqa: E402

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(HERE, "preview")
DATA = os.path.join(HERE, "src", "data")
LAUNCHED = False                       # Monti's word moves the site to the front: BASE "" and the pages go into Google
BASE = "" if LAUNCHED else "/preview"
ORIGIN = "https://platata.app"
PLAY = "https://play.google.com/store/apps/details?id=tata.fijando.su.plata"


def load(name):
    return json.load(io.open(os.path.join(DATA, name), encoding="utf-8"))


SITE = load("site.json")
OLDSITE = load("old-site.json")
MOVED = load("addresses.json")
KINDS = set(load("industry-kinds.json")["kinds"])
SCREENS = OLDSITE["screens"]
LANG = ["en", "es"]


def e(x):
    return html.escape(str(x), quote=True)


def plural(n, one, many):
    return "%d %s" % (n, one if n == 1 else many)


def money(v):
    return "$%.2f" % v


def lower1(s):
    return s[:1].lower() + s[1:] if s[1:2].islower() or len(s) < 2 else s


# INDUSTRY-RATES-1: Platata Processing's recommended rate for a kind (brand.js replaces it with the live one, or the partner's)
def rate_text(bps, cents, i):
    if not bps:
        return "$%.2f %s" % (cents / 100, ["each", "cada uno"][i])
    pct = ("%.2f" % (bps / 100)).rstrip("0").rstrip(".")
    return pct + "%" + (" + %d¢" % cents if cents else "")


def rate_lines(industry, i):
    plan = SITE["rates"]["kinds"].get(industry) or SITE["rates"]["kinds"]["restaurant"]
    return [(rate_text(b, c, i), W.RATE_WORDS.get(label, [label.lower(), label.lower()])[i]) for label, b, c in SITE["rates"]["plans"][plan]]


SUN = '<svg class="sun" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><circle cx="12" cy="12" r="4.2"/><path d="M12 2.5v2.2M12 19.3v2.2M4.6 4.6l1.6 1.6M17.8 17.8l1.6 1.6M2.5 12h2.2M19.3 12h2.2M4.6 19.4l1.6-1.6M17.8 6.2l1.6-1.6"/></svg>'
MOON = '<svg class="moon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linejoin="round" aria-hidden="true"><path d="M20 14.5A8 8 0 0 1 9.5 4a8 8 0 1 0 10.5 10.5Z"/></svg>'
PLAYI = '<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M5 3.5v17a1 1 0 0 0 1.5.86l14-8.5a1 1 0 0 0 0-1.72l-14-8.5A1 1 0 0 0 5 3.5Z"/></svg>'


class Page:
    """One page, in both languages. `path` is its address under the site; names and words are [English, Spanish]."""
    def __init__(self, path, industry, title, desc, crumbs, nav, body, rk, index=True, home=False):
        self.path, self.industry, self.title, self.desc, self.crumbs, self.nav, self.body, self.rk, self.index, self.home = \
            path, industry, title, desc, crumbs, nav, body, rk, index, home


def url(path, i):
    return BASE + ("/es" if i else "") + "/" + "".join(p + "/" for p in path)


# ── pieces ────────────────────────────────────────────────────────────────────────────────────────────────────────────
def img(k, alt):
    w, h, dark = SCREENS[k]
    base = "/img/site/s/" + k
    out = '<img class="lt%s" src="%s-L.webp" alt="%s" width="%d" height="%d" loading="lazy">' % (" hd" if dark else "", base, e(alt), w, h)
    return out + ('<img class="dk" src="%s-D.webp" alt="" width="%d" height="%d" loading="lazy">' % (base, w, h) if dark else "")


def device(kind, k, alt):
    w, h, _ = SCREENS[k]
    return '<div class="%s"><div class="s" style="aspect-ratio:%d / %d">%s</div></div>' % ("tab" if kind == "t" else "phone", w, h, img(k, alt))


def parts_of(part):
    """[name, line, tablet, phone, phone2] -> the devices [kind, key, w, h, dark] the script draws when the part is picked."""
    t, p, p2 = (part + [None, None, None])[2:5]
    return [[kind, k] + SCREENS[k] for kind, k in (("t", t), ("p", p), ("p", p2)) if k]


def stage(t, p, p2, alt):
    if t and p:
        return '<div class="a-show duo">' + device("t", t, alt) + device("p", p, alt) + "</div>"
    if t:
        return '<div class="a-show wide">' + device("t", t, alt) + "</div>"
    if p2:
        return '<div class="a-show pair">' + device("p", p, alt) + device("p", p2, alt) + "</div>"
    return '<div class="a-show solo">' + device("p", p, alt) + "</div>"


def items(parts, i):
    out = []
    for n, part in enumerate(parts):
        s = json.dumps(parts_of(part), separators=(",", ":"))
        out.append('<button type="button" class="a-item" aria-pressed="%s" data-s="%s"><b>%s</b><span>%s</span></button>' % (
            "true" if n == 0 else "false", e(s), e(part[0][i]), e(part[1][i])))
    return '<div class="a-list">' + "".join(out) + "</div>"


def tabs(names, panels, i, many=False):
    """A row of tabs and one panel each. Every panel is in the page; the script only shows and hides them."""
    head = '<div class="a-tabs%s" role="tablist">' % (" many" if many else "") + "".join(
        '<button type="button" role="tab" id="t%d" aria-controls="p%d" aria-selected="%s" tabindex="%d">%s</button>'
        % (n, n, "true" if n == 0 else "false", 0 if n == 0 else -1, e(x[i])) for n, x in enumerate(names)) + "</div>"
    return head + "".join('<section class="%s" role="tabpanel" id="p%d" aria-labelledby="t%d"%s>%s</section>'
                          % (cls, n, n, "" if n == 0 else " hidden", body) for n, (cls, body) in enumerate(panels))


def doors(tk, i):
    t = W.TYPES[tk] if tk else None
    out = '<div class="doors">'
    if t:
        out += '<a class="link" href="%s">%s</a>' % (url([t["slug"], "features"], i), e(W.U["allFeats"][i].format(n=t["feats"])))
    return out + '<a class="link" href="%s">%s</a><a class="link" href="%s">%s</a></div>' % (
        url(["compare"], i), e(W.U["compare"][i]), url(["switch"], i), e(W.U["switch"][i]))


def job_panel(tk, job, i):
    first = job["items"][0]
    return ("a-body", '<div class="a-copy"><h2>%s</h2><p>%s</p>%s%s</div>%s' % (
        e(job["h"][i]), e(job["p"][i]), items(job["items"], i), doors(tk, i), stage(*(first + [None, None, None])[2:5], alt=first[0][i])))


def chips(links, i, more=None):
    out = "".join('<a href="%s">%s</a>' % (u, e(n)) for n, u in links)
    if more:
        out += '<a class="more" href="%s">%s</a>' % more
    return '<div class="chips">' + out + "</div>"


def act(i):
    """Platata's door (Download, and the three steps) and the partner's door (Apply, three short steps); brand.js shows one."""
    us = ('<div data-door="download"><a class="btn big" href="%s">%s%s</a><ol class="steps3"><li><i>1</i>%s</li><li><i>2</i>%s</li><li><i>3</i>%s</li></ol>'
          '<small>%s</small></div>') % (url(["download"], i), PLAYI, e(W.U["download"][i]), e(W.U["st1"][i]), e(W.U["st2"][i]), e(W.U["st3"][i]), e(W.U["android"][i]))
    o = W.U["fSales"][i]
    them = ('<form class="ap" data-door="apply" hidden data-step="1"><div class="ap-steps"><span class="on"><i>1</i>%s</span><span><i>2</i>%s</span><span><i>3</i>%s</span></div>'
            '<div class="ap-row"><input name="business" autocomplete="organization" aria-label="%s" placeholder="%s"><input name="phone" type="tel" autocomplete="tel" aria-label="%s" placeholder="%s"><button type="button" class="btn" data-next>%s</button></div>'
            '<div class="ap-row" hidden><input name="name" autocomplete="name" aria-label="%s" placeholder="%s"><input name="email" type="email" autocomplete="email" aria-label="%s" placeholder="%s"><button type="button" class="btn" data-next>%s</button></div>'
            '<div class="ap-row" hidden><select name="sales" aria-label="%s"><option>%s</option><option>%s</option><option>%s</option><option>%s</option></select><button type="submit" class="btn" disabled>%s</button></div>'
            '<small>%s <span data-brand="name">Platata</span>%s <span data-brand="help" hidden></span> %s <span data-brand="name">Platata</span> %s</small></form>') % (
        e(W.U["ap1"][i]), e(W.U["ap2"][i]), e(W.U["ap3"][i]), e(W.U["fBiz"][i]), e(W.U["fBiz"][i]), e(W.U["fPhone"][i]), e(W.U["fPhone"][i]), e(W.U["next"][i]),
        e(W.U["fName"][i]), e(W.U["fName"][i]), e(W.U["fEmail"][i]), e(W.U["fEmail"][i]), e(W.U["next"][i]),
        e(o[0]), e(o[0]), e(o[1]), e(o[2]), e(o[3]), e(W.U["send"][i]),
        e(W.U["apWith"][i]), e(W.U["apNow"][i]), e(W.U["apOpen"][i]), e(W.U["apOpen2"][i]))
    return '<div class="act">' + us + them + "</div>"


def headrow(h1, say, i, eyebrow=None):
    return '<div class="headrow"><div class="hl">%s<h1>%s</h1>%s</div>%s</div>' % (
        '<p class="eyebrow">%s</p>' % e(eyebrow) if eyebrow else "", e(h1), '<p class="say">%s</p>' % e(say) if say else "", act(i))


def crumbs_html(crumbs, here, i):
    if not crumbs and here is None:
        return ""
    out = '<nav class="crumbs" aria-label="%s"><a href="%s">%s</a>' % (e(W.U["crumbs"][i]), url([], i), e(W.U["home"][i]))
    for n, p in crumbs:
        out += '<span aria-hidden="true">›</span><a href="%s">%s</a>' % (url(p, i), e(n[i]))
    return out + '<span aria-hidden="true">›</span><span aria-current="page">%s</span></nav>' % e(here[i])


def main(pg, i, inner):
    return '<main class="main" id="main">' + crumbs_html(pg.crumbs, None if pg.home else pg.here, i) + inner + "</main>"


# ── the pages ─────────────────────────────────────────────────────────────────────────────────────────────────────────
class Site:
    def __init__(self):
        self.pages = []

    def add(self, pg):
        self.pages.append(pg)

    # Home: the four business types as tabs; each shows the register and the phone with the money on it
    def home(self):
        def body(i):
            panels = []
            for tk in W.TYPE_ORDER:
                t = W.TYPES[tk]
                first = t["home"][0]
                kinds = self.kind_links(tk, i)
                pref = W.HOME_KINDS.get(tk)
                if pref:
                    kinds = sorted(kinds, key=lambda x: pref.index(x[2]) if x[2] in pref else 99)
                more = (url([t["slug"]], i), e(W.U["more"][i].format(n=len(kinds) - 5))) if len(kinds) > 5 else None
                copy = '<div class="a-copy"><h2>%s</h2><p>%s</p>%s%s<div class="doors"><a class="link" href="%s">%s ›</a></div></div>' % (
                    e(W.U["nav"][t["nav"]][i]), e(t["short"][i]), items(t["home"], i), chips([(n, u) for n, u, _ in kinds[:5]], i, more) if kinds else "",
                    url([t["slug"]], i), e(W.U["seeType"][i].format(x=t["plural"][i])))
                panels.append(("a-body", copy + stage(*(first + [None, None, None])[2:5], alt=first[0][i])))
            return headrow(W.U["tagline"][i], None, i, W.U["eyebrowHome"][i]) + tabs([W.U["nav"][W.TYPES[k]["nav"]] for k in W.TYPE_ORDER], panels, i)
        pg = Page([], "restaurant", ["Platata · POS for restaurants, services and stores · Take cards today", "Platata · Sistema POS para restaurantes, servicios y tiendas · Acepta tarjetas hoy"],
                  ["The register on your counter, the business in your pocket. Take orders, book clients, scan and sell, and take cards today. Download the app, get approved today.",
                   "La caja en tu mostrador, el negocio en tu bolsillo. Toma pedidos, agenda clientes, escanea y vende, y acepta tarjetas hoy. Descarga la app y te aprueban hoy."],
                  [], None, body, W.U["nav"]["restaurants"], home=True)
        pg.here = None
        self.add(pg)

    def kind_links(self, tk, i):
        t = W.TYPES[tk]
        if tk == "restaurants":
            return [(k["n"][i], url([t["slug"], k["k"]], i), k["k"]) for k in SITE["restaurants"]]
        if tk == "services":
            return [(k["n"][i], url([t["slug"], k["k"]], i), k["k"]) for k in SITE["services"]]
        if tk == "grocery":
            return [(k["n"][i], url([t["slug"], k["k"]], i), k["k"]) for k in SITE["grocery"]]
        return []

    def type_page(self, tk):
        t = W.TYPES[tk]

        def body(i):
            panels = [job_panel(tk, j, i) for j in t["jobs"]]
            names = [j["tab"] for j in t["jobs"]]
            kinds = self.kind_links(tk, i)
            if kinds:   # the last tab: every kind, each a page of its own
                names.append(W.U["kinds"])
                rows = []
                for k in (SITE["restaurants"] if tk == "restaurants" else SITE["services"] if tk == "services" else SITE["grocery"]):
                    sub = (plural(k["items"], "dish", "dishes") if i == 0 else "%d platos" % k["items"]) if tk == "restaurants" else \
                          (", ".join(x["n"][i] for x in k["trades"][:3]) + "…") if tk == "services" else ", ".join(x[i] for x in k["shelf"][:3])
                    rows.append('<a href="%s"><b>%s</b><span>%s</span></a>' % (url([t["slug"], k["k"]], i), e(k["n"][i]), e(sub)))
                panels.append(("a-body full", '<div class="grid4">' + "".join(rows) + "</div>"))
            return headrow(t["h1"][i], t["say"][i], i) + tabs(names, panels, i)
        pg = Page([t["slug"]], t["industry"], t["title"], [t["say"][0] + " Download the app, get approved today.", t["say"][1] + " Descarga la app y te aprueban hoy."],
                  [], tk, body, W.U["nav"][t["nav"]])
        pg.here = W.U["nav"][t["nav"]]
        self.add(pg)

    def features_page(self, tk):
        t = W.TYPES[tk]
        feats = OLDSITE["features"][tk]
        groups = []
        for f in feats:
            if f["group"] not in groups:
                groups.append(f["group"])
        gname = lambda g: W.FEATURE_GROUPS_BY_TYPE.get(tk, {}).get(g) or W.FEATURE_GROUPS[g]

        def body(i):
            panels = [("a-body full", '<div class="feats">' + "".join('<div class="card"><b>%s</b><span>%s</span></div>' % (e(f["n"][i]), e(f["say"][i]))
                                                                  for f in feats if f["group"] == g) + "</div>") for g in groups]
            h1 = ["Every feature for %s" % t["plural"][0], "Todas las funciones para %s" % t["plural"][1]][i]
            say = ["%d features in one app, on the phone you already have." % len(feats), "%d funciones en una app, en el teléfono que ya tienes." % len(feats)][i]
            return headrow(h1, say, i) + tabs([gname(g) for g in groups], panels, i, many=len(groups) > 6)
        pg = Page([t["slug"], "features"], t["industry"],
                  ["Every %s POS feature · Platata" % t["plural"][0].rstrip("s") if tk != "services" else "Every POS and booking feature for services · Platata",
                   "Todas las funciones del sistema POS para %s · Platata" % t["plural"][1]],
                  ["All %d features of Platata for %s: %s." % (len(feats), t["plural"][0], ", ".join(f["n"][0] for f in feats[:8])),
                   "Las %d funciones de Platata para %s: %s." % (len(feats), t["plural"][1], ", ".join(f["n"][1] for f in feats[:8]))],
                  [(W.U["nav"][t["nav"]], [t["slug"]])], tk, body, W.U["nav"][t["nav"]])
        pg.here = W.U["features"]
        self.add(pg)

    # a kind: its own first tab (its styles, trades or shelf), then its type's six jobs
    def kind_page(self, tk, k):
        t = W.TYPES[tk]
        if tk == "restaurants":
            first_tab, h1 = W.U["stylesTab"], ["%s POS" % k["n"][0], "Punto de venta para %s" % lower1(k["n"][1])]
            say = ["Pick your style and its menu comes ready: %d dishes in all, with US prices, sizes, sides and combos." % k["items"],
                   "Elige tu estilo y su menú viene listo: %d platos en total, con precios de EE. UU., tamaños, acompañantes y combos." % k["items"]]
            title = ["%s POS · %d dishes ready · Platata" % (k["n"][0], k["items"]), "Sistema POS para %s · %d platos listos · Platata" % (lower1(k["n"][1]), k["items"])]
            industry = R_KIND.get(k["k"], "restaurant")

            def first(i):
                return ('<div class="a-copy"><h2>%s</h2>%s<p>%s</p>%s</div>' % (
                    e(["Pick your style. Its menu comes ready.", "Elige tu estilo. Su menú viene listo."][i]),
                    chips([(s["n"][i], url([t["slug"], k["k"], s["k"]], i)) for s in k["styles"]], i),
                    e(["Each style has its own menu.", "Cada estilo tiene su propio menú."][i]), doors(tk, i)) + stage(t["stage"][0], t["stage"][1], None, alt=k["n"][i]))
        elif tk == "services":
            first_tab, h1 = W.U["tradesTab"], ["%s POS and booking" % k["n"][0], "Punto de venta y citas para %s" % lower1(k["n"][1])]
            say = t["kindSay"]
            title = ["%s POS and booking · %d trades ready · Platata" % (k["n"][0], len(k["trades"])), "Sistema POS y citas para %s · %d oficios listos · Platata" % (lower1(k["n"][1]), len(k["trades"]))]
            industry = S_KIND.get(k["k"], "peluqueria")

            def first(i):
                return ('<div class="a-copy"><h2>%s</h2>%s%s</div>' % (
                    e(["Pick what you do. Your services come ready.", "Elige lo que haces. Tus servicios vienen listos."][i]),
                    chips([(x["n"][i], url([t["slug"], k["k"], x["k"]], i)) for x in k["trades"]], i), doors(tk, i)) + stage(t["stage"][0], t["stage"][1], None, alt=k["n"][i]))
        else:
            first_tab, h1 = W.U["shelfTab"], ["%s POS" % k["n"][0], "Punto de venta para %s" % lower1(k["n"][1])]
            say = t["kindSay"]
            title = ["%s POS · 941,528 products ready to scan · Platata" % k["n"][0], "Sistema POS para %s · 941,528 productos listos para escanear · Platata" % lower1(k["n"][1])]
            industry = k["industry"]

            def first(i):
                return ('<div class="a-copy"><h2>%s</h2><p>%s</p><ul class="menu">%s</ul>%s</div>' % (
                    e(["941,528 products already have their names.", "941,528 productos ya tienen su nombre."][i]),
                    e(["No barcode? Type a few letters: %s loose items come ready, like these." % format(SITE["loose"], ","),
                       "¿Sin código? Escribe unas letras: %s productos sueltos vienen listos, como estos." % format(SITE["loose"], ",")][i]),
                    "".join("<li><span>%s</span><b>%s</b></li>" % (e(x[i]), e(x[2 + i])) for x in k["shelf"]), doors(tk, i)) + stage(t["stage"][0], t["stage"][1], None, alt=k["n"][i]))

        def body(i):
            panels = [("a-body", first(i))] + [job_panel(tk, j, i) for j in t["jobs"]]
            return headrow(h1[i], say[i], i) + tabs([first_tab] + [j["tab"] for j in t["jobs"]], panels, i)
        pg = Page([t["slug"], k["k"]], industry, title, [say[0] + " Take cards today.", say[1] + " Acepta tarjetas hoy."],
                  [(W.U["nav"][t["nav"]], [t["slug"]])], tk, body, k["n"])
        pg.here = k["n"]
        self.add(pg)

    # a food style or a trade: its own ready list first (that is what makes it a page of its own), then its type's six jobs
    def leaf_page(self, tk, k, x):
        t = W.TYPES[tk]
        if tk == "restaurants":
            h1 = ["%s POS" % x["n"][0], "Punto de venta para %s" % lower1(x["n"][1])]
            say = [x["d"][0].rstrip(".") + ".", x["d"][1].rstrip(".") + "."]
            title = ["%s POS · %d dishes ready · Platata" % (x["n"][0], x["count"]), "Sistema POS para %s · %d platos listos · Platata" % (lower1(x["n"][1]), x["count"])]
            desc = ["%s Your menu comes ready: %d dishes with prices. Take cards today." % (say[0], x["count"]),
                    "%s Tu menú viene listo: %d platos con precios. Acepta tarjetas hoy." % (say[1], x["count"])]
            industry = R_KIND.get(k["k"], "restaurant")
            first_tab = W.U["menuTab"]

            def first(i):
                rows = "".join("<li><span>%s</span><b>%s</b></li>" % (e(m[i]), money(m[2]) if m[2] else "") for m in x["menu"])
                return ('<div class="a-copy"><h2>%s</h2><p>%s</p><ul class="menu">%s</ul>%s</div>' % (
                    e(["Your menu comes ready.", "Tu menú viene listo."][i]),
                    e(["%d dishes with typical US prices. Change anything, add your own." % x["count"], "%d platos con precios típicos de EE. UU. Cambia lo que quieras y agrega los tuyos." % x["count"]][i]),
                    rows, doors(tk, i)) + stage(t["stage"][0], t["stage"][1], None, alt=x["n"][i]))
        else:
            h1 = ["%s POS and booking" % x["n"][0], "Punto de venta y citas para %s" % lower1(x["n"][1])]
            cats = [", ".join(c[0] for c in x["cats"][:4]), ", ".join(c[1] for c in x["cats"][:4])]
            say = ["Your %d services come ready, with their minutes and prices: %s. Book, charge and pay your team." % (x["count"], lower1(cats[0])),
                   "Tus %d servicios vienen listos, con sus minutos y precios: %s. Agenda, cobra y paga a tu equipo." % (x["count"], lower1(cats[1]))]
            title = ["%s POS and booking · %d services ready · Platata" % (x["n"][0], x["count"]), "Sistema POS y citas para %s · %d servicios listos · Platata" % (lower1(x["n"][1]), x["count"])]
            desc = [say[0] + " Take cards today.", say[1] + " Acepta tarjetas hoy."]
            industry = x["id"] if x["id"] in KINDS else S_KIND.get(k["k"], "peluqueria")
            first_tab = W.U["svcTab"]

            def first(i):
                rows = "".join("<li><span>%s%s</span><b>%s</b></li>" % (e(m[i]), "<small>%d %s</small>" % (m[3], W.U["min"][i]) if m[3] else "", money(m[2]) if m[2] else "") for m in x["menu"])
                return ('<div class="a-copy"><h2>%s</h2><p>%s</p><ul class="menu">%s</ul>%s</div>' % (
                    e(["Your services come ready.", "Tus servicios vienen listos."][i]), e(" · ".join(c[i] for c in x["cats"][:6])), rows, doors(tk, i))
                    + stage(t["stage"][0], t["stage"][1], None, alt=x["n"][i]))

        def body(i):
            panels = [("a-body", first(i))] + [job_panel(tk, j, i) for j in t["jobs"]]
            return headrow(h1[i], say[i], i) + tabs([first_tab] + [j["tab"] for j in t["jobs"]], panels, i)
        pg = Page([t["slug"], k["k"], x["k"]], industry, title, desc, [(W.U["nav"][t["nav"]], [t["slug"]]), (k["n"], [t["slug"], k["k"]])], tk, body,
                  x["n"], index=not x.get("near"))
        pg.here = x["n"]
        self.add(pg)

    def hardware(self):
        hw = OLDSITE["hardware"]

        def body(i):
            panels = []
            for k in hw["kinds"]:
                models = "".join('<div class="hwm"><div class="pic">%s</div><div><b>%s</b><div class="pr">%s%s</div><div class="sh">%s</div><div class="st">%s</div></div></div>' % (
                    '<img src="/img/site/hw/%s" alt="%s" loading="lazy">' % (m["pic"], e(m["model"])) if m["pic"] else "", e(m["model"]), e(m["price"][i]),
                    (" · %s%s" % (m["size"], [" inch", " pulg."][i])) if m["size"] else "", e(m["short"][i]),
                    "".join('<a href="%s" rel="noopener nofollow" target="_blank">%s</a>' % (e(u), e(s)) for s, u in m["links"])) for m in k["models"][:6])
                panels.append(("pg", '<div class="banner"><b>%s</b><span>%s %s</span></div><div class="hw">%s</div><p class="note">%s</p>' % (
                    e(k["name"][i]), e(k["line"][i]), e(k["connects"][i]), models,
                    e(["Prices checked 17 Nov 2026. Every one works with Platata.", "Precios revisados el 17 nov 2026. Todos funcionan con Platata."][i]))))
            return headrow(["Hardware", "Equipos"][i], ["You need none of it to start. Your phone is the register. Add any of these when you want.",
                                                       "No necesitas nada de esto para empezar. Tu teléfono es la caja. Agrega cualquiera de estos cuando quieras."][i], i) + \
                tabs([W.HW_TABS[k["id"]] for k in hw["kinds"]], panels, i, many=True)
        pg = Page(["hardware"], "restaurant", ["POS hardware that works with Platata: tablets, printers, cash drawers", "Equipos de punto de venta para Platata: tabletas, impresoras, cajones"],
                  ["Register tablets, kitchen screens, receipt printers, cash drawers, scanners and scales that work with Platata. You need none of it to start.",
                   "Tabletas de caja, pantallas de cocina, impresoras, cajones de dinero, escáneres y básculas que funcionan con Platata. No necesitas nada para empezar."],
                  [], "hardware", body, W.U["nav"]["restaurants"])
        pg.here = W.U["nav"]["hardware"]
        self.add(pg)

    def compare(self):
        def body(i):
            app = '<div class="cmp"><span class="h">%s</span>%s%s</div>' % (
                e(["A month, before card fees", "Al mes, antes de comisiones"][i]),
                "".join('<span class="h%s"><small>%s</small><b>%s</b></span>' % ("" if n else " me", a, b) for n, (a, b) in enumerate(W.CMP_TOTALS)),
                "".join('<span>%s</span><span class="me">$0</span>%s' % (e(r[0][i]), "".join('<span class="%s">%s</span>' % ("q" if v is W.Q else "", e(v[i])) for v in r[1:])) for r in W.CMP_FEATS))
            cards = {}
            for key, v in W.CMP_CARDS.items():
                cards[key] = '<p class="say">%s</p><div class="cards4">%s</div>' % (e(v["lead"][i]), "".join(
                    '<div class="cc%s"><span class="n">%s</span>%s<ul>%s</ul>%s</div>' % (
                        " me" if c.get("me") else "", c["n"],
                        '<span class="na">%s</span>' % e(c["na"][i]) if c.get("na") else '<span class="t">%s<small>%s</small></span>' % (c["t"], e(["a month", "al mes"][i])),
                        "".join("<li><span>%s</span><b>%s</b></li>" % (e(l[0][i]), e(l[1][i] if isinstance(l[1], list) else l[1])) for l in c.get("lines", [])),
                        '<span class="u">%s</span>' % e(c["u"][i]) if c.get("u") else "") for c in v["cards"]))
            only = '<div class="only">' + "".join('<div%s><b>%s</b><span>%s</span></div>' % (" data-root-only" if o[2] == "root" else "", e(o[0][i]), e(o[1][i])) for o in W.CMP_ONLY) + "</div>"
            note = '<p class="note">%s</p>' % e(["Prices from each company's website, Nov 2026.", "Precios del sitio de cada empresa, nov 2026."][i])
            return headrow(["How we compare", "Cómo nos comparamos"][i], ["Square, Toast and SpotOn, feature against feature. And you take cards today.",
                                                                          "Square, Toast y SpotOn, función por función. Y aceptas tarjetas hoy."][i], i) + \
                tabs([["The app", "La app"], ["Payroll", "Nómina"], ["Business phone", "Teléfono del negocio"], ["Only on Platata", "Solo en Platata"]],
                     [("pg", app + note), ("pg", cards["pay"] + note), ("pg", cards["phone"] + note), ("pg", only)], i)
        pg = Page(["compare"], "restaurant", ["Platata vs Square, Toast and SpotOn: POS prices compared", "Platata contra Square, Toast y SpotOn: precios de punto de venta"],
                  ["Every feature of the register for $0 a month before card fees, against Square, Toast and SpotOn. Payroll and a business phone compared too.",
                   "Todas las funciones de la caja por $0 al mes antes de comisiones, contra Square, Toast y SpotOn. También nómina y teléfono del negocio."],
                  [], "compare", body, W.U["nav"]["restaurants"])
        pg.here = W.U["compare"]
        self.add(pg)

    def switch(self):
        def body(i):
            steps = '<div class="steps">' + "".join('<div class="step"><i>%d</i><b>%s</b><span>%s</span></div>' % (n + 1, e(a[i]), e(b[i])) for n, (a, b) in enumerate(W.SWITCH_STEPS)) + "</div>"
            two = '<div class="two"><div><b>%s</b><ul>%s</ul></div><div><b>%s</b><ul>%s</ul></div></div>' % (
                e(["Comes with you", "Viene contigo"][i]), "".join("<li>%s</li>" % e(x[i]) for x in W.SWITCH_WITH),
                e(["Ask your old company for these", "Pide esto a tu compañía anterior"][i]), "".join("<li>%s</li>" % e(x[i]) for x in W.SWITCH_ASK))
            return headrow(W.U["switch"][i], ["Bring your items and your clients, and take cards today: card processing is built in.",
                                              "Trae tus productos y tus clientes, y acepta tarjetas hoy: el procesamiento de tarjetas ya viene incluido."][i], i) + \
                '<div class="pg">' + steps + two + '<p class="note">%s</p></div>' % e(["Clover works the same way.", "Clover funciona igual."][i])
        pg = Page(["switch"], "restaurant", ["Switch from Toast or Square to Platata in an afternoon", "Cámbiate de Toast o Square a Platata en una tarde"],
                  ["Bring your items, prices and clients from Toast or Square, and take cards today. Three steps, one afternoon.",
                   "Trae tus productos, precios y clientes de Toast o Square, y acepta tarjetas hoy. Tres pasos, una tarde."],
                  [], "switch", body, W.U["nav"]["restaurants"])
        pg.here = ["Switching", "Cambiarte"]
        self.add(pg)

    def themes(self):
        th = lambda n: "/img/site/th/%s.webp" % n

        def fig(name, cap, i, ld):
            if ld:
                pic = '<img class="lt hd" src="%s" alt="%s" loading="lazy"><img class="dk" src="%s" alt="" loading="lazy">' % (th(name + "-L"), e(cap[i]), th(name + "-D"))
            else:
                pic = '<img src="%s" alt="%s" loading="lazy">' % (th(name), e(cap[i]))
            return '<figure><div class="pic">%s</div><figcaption>%s</figcaption></figure>' % (pic, e(cap[i]))

        def body(i):
            cal = "".join('<div class="dw">%s</div>' % d for d in W.WEEK[i]) + '<div class="e"></div><div class="e"></div>'
            for d in range(1, 32):
                cal += '<div class="%s"><b>%d</b>%s</div>' % ("h" if d in W.DEC else "", d, e(W.DEC[d][i]) if d in W.DEC else "")
            year = '<div class="yr"><div class="hols">%s<p class="note">%s</p></div><div class="cal" aria-label="%s">%s</div></div>' % (
                "".join("<span><i>%s</i>%s</span>" % (W.MON[b[0]][i], e(b[1 + i])) for b in W.BIG),
                e(["About 15 every month in the US, each with 3 looks. The calendar comes ready.", "Unos 15 cada mes en EE. UU., cada uno con 3 estilos. El calendario viene listo."][i]),
                e(["December 2026", "Diciembre de 2026"][i]), cal)
            day = '<div class="shots c4">%s</div><p class="note">%s</p>' % (
                fig("tg-sale", ["The register", "La caja"], i, False) + fig("tg-display", ["The customer display", "La pantalla del cliente"], i, True) +
                fig("tg-kitchen", ["The kitchen screen", "La pantalla de cocina"], i, True) + fig("tg-locked", ["The register, locked", "La caja, bloqueada"], i, False),
                e(["Thanksgiving, drawn by the app itself. It turns on by itself, and the receipt says \"Happy Thanksgiving, friends!\"",
                   "Acción de Gracias, dibujado por la propia app. Se activa solo, y el recibo dice \"Happy Thanksgiving, friends!\""][i]))
            pick = '<div class="shots c3">%s</div><div class="choice">%s</div>' % (
                fig("tg-look1", ["Look 1 · Falling leaves", "Estilo 1 · Hojas que caen"], i, True) + fig("tg-look2", ["Look 2 · Harvest", "Estilo 2 · Cosecha"], i, True) +
                fig("tg-look3", ["Look 3 · Leaf garland", "Estilo 3 · Guirnalda"], i, True),
                "".join("<span>%s</span>" % e(x[i]) for x in [["Look on", "Estilo activo"], ["Change look", "Cambiar estilo"], ["No look", "Sin estilo"], ["Skip this year", "Saltar este año"]]))
            deals = '<div class="steps">%s</div><div class="two"><div><b>%s</b><ul><li>%s · $18.00</li><li>%s · $16.00</li><li>%s · −$6.80</li></ul></div><div><b>%s</b><ul><li>%s</li><li>%s</li></ul></div></div>' % (
                "".join('<div class="step"><i>%d</i><b>%s</b><span>%s</span></div>' % (n + 1, e(a[i]), e(b[i])) for n, (a, b) in enumerate([
                    [["Pick the day on the calendar", "Elige el día en el calendario"], ["Then tap Set a deal.", "Luego toca Crear oferta."]],
                    [["How much off, and on what", "Cuánto descuento, y en qué"], ["Items or a whole category. Combos too.", "Productos o una categoría entera. Combos también."]],
                    [["It comes off on the day", "Se descuenta ese día"], ["No code needed. The receipt names the deal.", "Sin código. El recibo nombra la oferta."]]])),
                e(["Thanksgiving · 20% off pies and desserts", "Acción de Gracias · 20% en pays y postres"][i]), e(["Pumpkin pie", "Pay de calabaza"][i]), e(["Apple pie", "Pay de manzana"][i]),
                e(["Holiday sale: Thanksgiving", "Oferta festiva: Acción de Gracias"][i]), e(["On every screen that day", "En cada pantalla ese día"][i]),
                e(["The items wear the holiday look, with a badge.", "Los productos llevan el estilo festivo, con una insignia."][i]),
                e(["The deal shows on your website 14 days early.", "La oferta sale en tu sitio web 14 días antes."][i]))
            web = '<div class="two"><div><b>%s</b><ul><li>%s</li><li>%s</li></ul></div><div><b>%s</b><ul><li>%s</li><li>%s</li><li>%s</li></ul></div></div>' % (
                e(["Holiday deal", "Oferta festiva"][i]), e(["Customers see it two weeks before the day.", "Tus clientes la ven dos semanas antes."][i]),
                e(["It comes off at the register on the day.", "Se descuenta en la caja ese día."][i]), e(["Holiday discount, for the first few", "Descuento festivo, para los primeros"][i]),
                e(["Only 50 people, first come, first served.", "Solo 50 personas, en orden de llegada."][i]), e(["Your website shows how many are left.", "Tu sitio web muestra cuántos quedan."][i]),
                e(["Each customer gets a code; the register scans it once.", "Cada cliente recibe un código; la caja lo escanea una vez."][i]))
            every = '<div class="shots c3 r2">%s</div>' % "".join(fig(n, cap, i, True) for n, cap in W.TH_ALL)
            return headrow(["Themes", "Temas"][i], ["Your shop celebrates every holiday. By itself.", "Tu negocio celebra cada día festivo. Solo."][i], i) + \
                tabs([x[1] for x in W.TH_TABS], [("pg", year), ("pg", day), ("pg", pick), ("pg", deals), ("pg", web), ("pg", every)], i)
        pg = Page(["themes"], "restaurant", ["Holiday themes for your POS: 181 holidays a year · Platata", "Temas festivos para tu punto de venta: 181 días festivos al año · Platata"],
                  ["Your register, kitchen screen, customer display and receipts dress up for 181 holidays a year, by themselves. Holiday deals in a few taps.",
                   "Tu caja, pantalla de cocina, pantalla del cliente y recibos se visten para 181 días festivos al año, solos. Ofertas festivas en pocos toques."],
                  [], "themes", body, W.U["nav"]["restaurants"])
        pg.here = W.U["nav"]["themes"]
        self.add(pg)

    def download(self):
        def body(i):
            return headrow(["Get Platata", "Consigue Platata"][i], ["On Android phones today. The iPhone app isn't out yet. Download it, apply for card processing in the app, and get approved today.",
                                                                     "En teléfonos Android hoy. La app de iPhone todavía no sale. Descárgala, solicita el procesamiento de tarjetas en la app y te aprueban hoy."][i], i) + \
                '<div class="pg"><a class="btn big" href="%s" rel="noopener">%s%s</a></div>' % (PLAY, PLAYI, e(["Get it on Google Play", "Disponible en Google Play"][i]))
        pg = Page(["download"], "restaurant", ["Download Platata · Android", "Descarga Platata · Android"],
                  ["Download Platata on Android, apply for card processing in the app and get approved today.", "Descarga Platata en Android, solicita el procesamiento de tarjetas y te aprueban hoy."],
                  [], None, body, W.U["nav"]["restaurants"])
        pg.here = W.U["download"]
        self.add(pg)

    def apply_page(self):
        def body(i):
            return headrow(["Apply", "Solicita"][i], ["Three short steps. Once you're approved, you get a code by text, download Platata and start.",
                                                       "Tres pasos cortos. Cuando te aprueben, te llega un código por texto, descargas Platata y empiezas."][i], i)
        pg = Page(["apply"], "restaurant", ["Apply · Platata", "Solicita · Platata"], ["Apply for card processing in three short steps.", "Solicita el procesamiento de tarjetas en tres pasos cortos."],
                  [], None, body, W.TYPES["restaurants"]["plural"], index=False)
        pg.here = ["Apply", "Solicita"]
        self.add(pg)

    def partners(self):
        def body(i):
            whys = [[["Your website", "Tu sitio web"], ["Every page of this site, at your own address, with your Apply button.", "Cada página de este sitio, en tu propia dirección, con tu botón Solicita."]],
                    [["Your campaigns", "Tus campañas"], ["Point a campaign at one kind of business, and advertise it on YouTube.", "Apunta una campaña a un tipo de negocio y anúnciala en YouTube."]],
                    [["Your 25%", "Tu 25%"], ["Of what your shops pay Platata for services, for as long as they keep paying.", "De lo que tus negocios pagan a Platata por servicios, mientras sigan pagando."]]]
            return headrow(["Platata for card companies", "Platata para compañías de tarjetas"][i], ["Your own copy of this website, with \"powered by\" you. Shops apply with you, you approve them, and they run their business on Platata.",
                                                                                                    "Tu propia copia de este sitio web, con tu nombre. Los negocios solicitan contigo, tú los apruebas y manejan su negocio con Platata."][i], i) + \
                '<div class="pg"><div class="only">%s</div><div><a class="btn" href="https://partners.platata.app/">%s</a></div></div>' % (
                    "".join("<div><b>%s</b><span>%s</span></div>" % (e(a[i]), e(b[i])) for a, b in whys), e(["Partner sign in", "Entrar como socio"][i]))
        pg = Page(["partners"], "restaurant", ["Platata for card companies · Partners", "Platata para compañías de tarjetas · Socios"],
                  ["Your own copy of the Platata website, your campaigns, and 25% of what your shops pay for services.", "Tu propia copia del sitio de Platata, tus campañas y el 25% de lo que tus negocios pagan por servicios."],
                  [], None, body, W.U["nav"]["restaurants"])
        pg.here = W.U["nav"]["partners"]
        self.add(pg)

    def build(self):
        self.home()
        for tk in W.TYPE_ORDER:
            self.type_page(tk)
            self.features_page(tk)
        for k in SITE["restaurants"]:
            self.kind_page("restaurants", k)
            for x in k["styles"]:
                self.leaf_page("restaurants", k, x)
        for k in SITE["services"]:
            self.kind_page("services", k)
            for x in k["trades"]:
                self.leaf_page("services", k, x)
        for k in SITE["grocery"]:
            self.kind_page("grocery", k)
        self.hardware(); self.compare(); self.switch(); self.themes(); self.download(); self.apply_page(); self.partners()
        return self.pages


R_KIND = {"cafes-and-coffee-shops": "coffee", "boba-and-bubble-tea": "coffee", "ice-cream-acai-and-juices": "coffee", "desserts-and-sweets": "coffee",
          "drink-shops": "coffee", "bakeries-and-panaderias": "coffee", "bars-cantinas-and-botequins": "bar", "burgers": "quick-service",
          "hot-dogs-and-street-fast-food": "quick-service", "chicken-and-rotisserie": "quick-service", "pizza-and-italian": "quick-service",
          "tacos-and-mexican": "quick-service", "sandwiches-and-delis": "quick-service", "arepas-empanadas-and-pupusas": "quick-service"}
S_KIND = {"beauty": "peluqueria", "fitness": "gym", "kids-classes": "tutoring", "home-services": "handyman", "cleaning": "house-cleaning",
          "auto": "taller-mecanico", "repairs": "celulares", "pets": "veterinaria", "more": "gym"}


# ── one page, written out ─────────────────────────────────────────────────────────────────────────────────────────────
def render(pg, i):
    lang = LANG[i]
    me, en, es = url(pg.path, i), url(pg.path, 0), url(pg.path, 1)
    robots = '<meta name="robots" content="noindex, nofollow">' if not LAUNCHED else ("" if pg.index else '<meta name="robots" content="noindex, follow">')
    chain = [(W.U["home"][i], url([], i))] + [(n[i], url(p, i)) for n, p in pg.crumbs] + ([] if pg.home else [(pg.here[i], me)])
    ld = ""
    if not pg.home:
        ld = '<script type="application/ld+json">%s</script>' % json.dumps({"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": n + 1, "name": name, "item": ORIGIN + u} for n, (name, u) in enumerate(chain)]}, ensure_ascii=False).replace("</", "<\\/")
    rate = rate_lines(pg.industry, i)
    pre = W.U["rateFor"][i].format(k=pg.rk[i])
    rate_html = '<p class="rate" data-rate data-pre="%s">%s %s</p>' % (e(pre), e(pre), " · ".join("<b>%s</b> %s" % (e(a), e(b)) for a, b in rate))
    nav = "".join('<a href="%s"%s>%s</a>' % (url([W.TYPES[k]["slug"]], i), ' aria-current="page"' if pg.nav == k else "", e(W.U["nav"][W.TYPES[k]["nav"]][i])) for k in W.TYPE_ORDER)
    nav += "".join('<a href="%s"%s>%s</a>' % (url([k], i), ' aria-current="page"' if pg.nav == k else "", e(W.U["nav"][k][i])) for k in ("hardware", "themes"))
    bar = ('<header class="bar"><a class="logo" href="%s"><i>P</i>Platata<small data-brand="powered" hidden></small></a><nav class="nav" aria-label="%s">%s'
           '<a data-root-only href="%s">%s</a></nav><nav class="lang" aria-label="Language / Idioma"><a href="%s" hreflang="en" lang="en" aria-current="%s">EN</a><a href="%s" hreflang="es" lang="es" aria-current="%s">ES</a></nav>'
           '<button type="button" class="mode" data-mode aria-label="%s">%s%s</button><a class="btn" data-door="download" href="%s">%s%s</a><a class="btn" data-door="apply" data-apfocus href="%s" hidden>%s</a></header>'
           '<nav class="nav2" aria-label="%s">%s</nav>') % (
        url([], i), e(W.U["mainNav"][i]), nav, url(["partners"], i), e(W.U["nav"]["partners"][i]), en, "true" if i == 0 else "false", es, "true" if i else "false",
        e(W.U["light"][i]), SUN, MOON, url(["download"], i), PLAYI, e(W.U["download"][i]), url(["apply"], i), e(W.U["apply"][i]), e(W.U["mainNav"][i]), nav)
    band = ('<div class="band"><span class="dot" aria-hidden="true"></span><p class="txt"><span data-door="download"><b>%s</b> %s</span><span data-door="apply" hidden><b>%s</b> %s '
            '<span data-brand="name">Platata</span>%s</span></p>%s</div>') % (e(W.U["bandUs"][i]), e(W.U["bandUs2"][i]), e(W.U["bandP"][i]), e(W.U["bandP2a"][i]), e(W.U["bandP2b"][i]), rate_html)
    foot = '<footer class="foot"><span>© 2026 Platata</span><a href="%s">%s</a><a href="%s" hreflang="%s" lang="%s">%s</a></footer>' % (
        "/es/privacidad/" if i else "/en/privacy/", e(W.U["privacy"][i]), es if i == 0 else en, LANG[1 - i], LANG[1 - i], e(W.U["langName"][1 - i]))
    head = ('<!doctype html>\n<html lang="%s" data-industry="%s">\n<head>\n<meta charset="utf-8">\n<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">\n'
            '%s\n<title>%s</title>\n<meta name="description" content="%s">\n<link rel="canonical" href="%s">\n'
            '<link rel="alternate" hreflang="en" href="%s">\n<link rel="alternate" hreflang="es" href="%s">\n<link rel="alternate" hreflang="x-default" href="%s">\n'
            '<meta property="og:type" content="website">\n<meta property="og:locale" content="%s">\n<meta property="og:title" content="%s">\n<meta property="og:description" content="%s">\n'
            '<meta property="og:url" content="%s">\n<meta property="og:image" content="%s/og-%s.jpg">\n<meta name="twitter:card" content="summary_large_image">\n'
            '<link rel="icon" href="/img/app-icon-512.png">\n<link rel="preconnect" href="https://fonts.googleapis.com">\n<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>\n'
            '<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Mona+Sans:wdth,wght@75..125,300..900&display=swap">\n<link rel="stylesheet" href="%s/site.css">\n'
            '<script>(function () { var d = document.documentElement, m = null; try { m = localStorage.getItem("platataTheme"); } catch (e) {} d.setAttribute("data-theme", m === "dark" ? "dark" : "light"); })();</script>\n'
            '<script src="%s/brand.js"></script>\n%s\n</head>\n') % (
        lang, pg.industry, robots, e(pg.title[i]), e(pg.desc[i]), ORIGIN + me, ORIGIN + en, ORIGIN + es, ORIGIN + en, ["en_US", "es_US"][i], e(pg.title[i]), e(pg.desc[i]),
        ORIGIN + me, ORIGIN, lang, BASE, BASE, ld)
    return head + '<body>\n<div class="page%s">%s%s%s</div>%s\n<script src="%s/site.js" defer></script>\n</body>\n</html>\n' % (
        " home" if pg.home else "", bar, band, main(pg, i, pg.body(i)), foot, BASE)


def moved_page(new):
    """An old address (before the English addresses): sends the visitor on, ?c= campaign code and all."""
    return ('<!doctype html>\n<html lang="en">\n<head>\n<meta charset="utf-8">\n<meta name="robots" content="noindex">\n<title>Platata</title>\n'
            '<link rel="canonical" href="%s">\n<meta http-equiv="refresh" content="0; url=%s">\n<script>location.replace("%s" + location.search + location.hash);</script>\n'
            '</head>\n<body><a href="%s">Platata</a></body>\n</html>\n') % (ORIGIN + new, new, new, new)


def write(rel, text):
    path = os.path.join(OUT, *rel.strip("/").split("/"))
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with io.open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)


def build(out=OUT):
    global OUT
    OUT = out
    for d in os.listdir(out) if os.path.isdir(out) else []:
        p = os.path.join(out, d)
        shutil.rmtree(p) if os.path.isdir(p) else os.remove(p)
    os.makedirs(out, exist_ok=True)
    pages = Site().build()
    seen = set()
    for pg in pages:
        for i in (0, 1):
            u = url(pg.path, i)
            assert u not in seen, ("two pages at one address", u)
            seen.add(u)
            write(u[len(BASE):] + "index.html", render(pg, i))
    # the old addresses keep working
    t = W.TYPES["trucks"]
    olds = [(["platito"], [t["slug"]]), (["platito", "features"], [t["slug"], "features"])]
    for k in SITE["restaurants"]:
        olds += [(["restaurants", k["k"], x["old"]], ["restaurants", k["k"], x["k"]]) for x in k["styles"] if x["old"] != x["k"]]
    for k in SITE["services"]:
        olds += [(["services", k["k"], x["old"]], ["services", k["k"], x["k"]]) for x in k["trades"] if x["old"] != x["k"]]
    for old, new in olds:
        u = url(old, 0)
        assert u not in seen, ("an old address is a page", u)
        write(u[len(BASE):] + "index.html", moved_page(url(new, 0)))
    # the map Google reads once the site is launched: every page in Google, with its other language
    rows = []
    for pg in pages:
        if pg.index:
            for i in (0, 1):
                rows.append('<url><loc>%s</loc><xhtml:link rel="alternate" hreflang="en" href="%s"/><xhtml:link rel="alternate" hreflang="es" href="%s"/>'
                            '<xhtml:link rel="alternate" hreflang="x-default" href="%s"/></url>' % (ORIGIN + url(pg.path, i), ORIGIN + url(pg.path, 0), ORIGIN + url(pg.path, 1), ORIGIN + url(pg.path, 0)))
    write("/sitemap.xml", '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">\n'
          + "\n".join(rows) + "\n</urlset>\n")
    for f in ("brand.js", "site.css", "site.js"):
        shutil.copyfile(os.path.join(HERE, "src", f), os.path.join(out, f))
    return pages, olds


if __name__ == "__main__":
    if "--check" in sys.argv:
        import filecmp, tempfile
        tmp = tempfile.mkdtemp(); build(tmp)
        cmp = filecmp.dircmp(os.path.join(HERE, "preview"), tmp)

        def diff(c):
            return c.left_only + c.right_only + c.diff_files + [x for s in c.subdirs.values() for x in diff(s)]
        bad = diff(cmp); shutil.rmtree(tmp)
        if bad:
            raise SystemExit("preview/ is not a fresh build: %s" % bad[:5])
        print("SITE-CHECK OK")
    else:
        pages, olds = build()
        n = sum(len(f) for _, _, f in os.walk(OUT))
        print("SITE-BUILT %d pages x 2 languages, %d old addresses, %d files in preview/" % (len(pages), len(olds), n))
