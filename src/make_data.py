# Makes src/data/site.json, the website's catalog, from the app's own data (WEBSITE-A-1, Monti 2 Dec 2026). Every kind of business,
# every food style and every trade, in English and Spanish, each with its OWN ready list: a style's menu with typical US prices, a
# trade's services with minutes and prices, a store's shelf. That list is what makes each page a page of its own for Google.
#   python3 -I -X utf8 src/make_data.py <Platata repo>      e.g. ../Platata  (reads app/src/main/assets and functions-partners)
# Run it again when the app's catalog changes, then src/build.py. A food style whose menu shares half its dishes or more with a sibling
# style is marked "near"; the builder keeps it out of Google (the smaller of the two).
import io, json, os, re, sqlite3, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from words import GRO_KINDS, SVC_KIND_NAMES, UNIT  # noqa: E402

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(HERE, "src", "data")


def load(path):
    return json.load(io.open(path, encoding="utf-8"))


def slug(s):
    return s.replace("_", "-")


FOOD_FREE = re.compile(r"\b(sugar|gluten|dairy|alcohol|caffeine|fat|nut|lactose|egg|soy|meat|grain)\s+free\b", re.I)


def tidy(s):
    """WORDS-1 on the website: a food property is written "Sugar-free" (the app's ShopFreeWordsGuardTest allows only the hyphenated
    compound); the app's catalog sometimes writes "Sugar free"."""
    return FOOD_FREE.sub(lambda m: m.group(1) + "-free", s)


def main(repo):
    assets = os.path.join(repo, "app", "src", "main", "assets")
    old = load(os.path.join(DATA, "catalog.json"))["types"]          # the website's kinds and trades, as built until 2 Dec
    moved = load(os.path.join(DATA, "addresses.json"))
    idx = load(os.path.join(assets, "catalog", "_index.json"))

    # ── restaurants: kinds, their styles, each style's own menu ──
    rest = []
    for ft in idx["food_types"]:
        f = load(os.path.join(assets, "catalog", ft["id"] + ".json"))
        styles = []
        sets = {s["id"]: set(i["id"] for i in f["items"] if s["id"] in i["subtypes"]) for s in f["subtypes"]}
        for s in f["subtypes"]:
            items = [i for i in f["items"] if s["id"] in i["subtypes"]]
            priced = sorted([i for i in items if (i["prices"].get("US") or {}).get("typical")], key=lambda i: (i.get("popularity") or 9, i["id"]))
            menu = [[tidy(i["names"]["en"]), i["names"]["es"], (i["prices"]["US"]["typical"])] for i in priced[:10]]
            if len(menu) < 10:
                rest_items = sorted([i for i in items if i not in priced], key=lambda i: (i.get("popularity") or 9, i["id"]))
                menu += [[tidy(i["names"]["en"]), i["names"]["es"], None] for i in rest_items[:10 - len(menu)]]
            mine = sets[s["id"]]
            share = max([len(mine & b) / len(mine | b) for k, b in sets.items() if k != s["id"] and (mine | b)] or [0])
            near = share >= 0.5 and any(len(sets[k]) > len(mine) or (len(sets[k]) == len(mine) and k < s["id"])
                                        for k, b in sets.items() if k != s["id"] and len(mine & b) / max(1, len(mine | b)) >= 0.5)
            old_k = slug(s["id"])
            styles.append({"k": moved["style"].get(old_k, old_k), "old": old_k, "n": [s["names"]["en"], s["names"]["es"]],
                           "d": [tidy(s["desc"]["en"]), s["desc"]["es"]], "count": len(items), "menu": menu, "near": near,
                           "words": [s.get("search_words", {}).get("en", [])[:8], s.get("search_words", {}).get("es", [])[:8]]})
        rest.append({"k": slug(ft["id"]), "n": [ft["names"]["en"], ft["names"]["es"]], "items": f["_pack"]["counts"]["items"],
                     "combos": f["_pack"]["counts"]["combos"], "styles": sorted(styles, key=lambda x: x["n"][0].lower())})

    # ── services: kinds, their trades, each trade's own services ──
    svc = []
    olds = [t for t in old if t["k"] == "services"][0]["s"]
    for k in olds:
        trades = []
        for x in k["s"]:
            p = os.path.join(assets, "catalogo_investigado_us", x["k"] + ".json")
            if not os.path.exists(p):
                raise SystemExit("no services list for trade " + x["k"])
            t = load(p)
            # the trade's starter services first (the ones the app turns on for a new shop), then the ones with a typical US price
            sv = sorted(t["services"], key=lambda s: (not s.get("starter"), not s.get("price_us"), s["id"]))
            menu = [[s["name"]["en"], s["name"]["es"], s.get("price_us"), s.get("duration_min")] for s in sv[:10]]
            trades.append({"k": moved["trade"].get(x["k"], x["k"]), "old": x["k"], "id": x["k"], "n": [t["trade_name"]["en"], t["trade_name"]["es"]],
                           "cats": [[c["en"], c["es"]] for c in t["categories"]], "count": len(t["services"]), "menu": menu})
        svc.append({"k": k["k"], "n": SVC_KIND_NAMES[k["k"]], "trades": trades})

    # ── grocery: kinds, each with a shelf of loose items from the app's no-barcode list ──
    def rows(lang):
        c = sqlite3.connect(os.path.join(assets, "no_barcode_catalog", "catalog_%s.db" % lang))
        return {r[0]: r for r in c.execute("select id, name, category, default_unit from items")}
    en, es = rows("en"), rows("es")
    cap = lambda s: s[:1].upper() + s[1:]
    gro = []
    by_name = {r[1]: r for r in sorted(en.values(), key=lambda r: r[0])[::-1]}
    for k, n, names, industry in GRO_KINDS:
        shelf = []
        for nm in names:
            r = by_name.get(nm)
            if not r or r[0] not in es:
                raise SystemExit("not in the no-barcode list: " + nm)
            shelf.append([cap(r[1]), cap(es[r[0]][1])] + UNIT.get(r[3], [r[3], r[3]]))
        gro.append({"k": k, "n": n, "industry": industry, "shelf": shelf})

    # ── the partner portal's rate sheet (INDUSTRY-RATES-1): every kind's plan, and Platata Processing's recommended lines ──
    sheet = load(os.path.join(repo, "functions-partners", "lib", "partner", "industry-sheet.json"))
    src = io.open(os.path.join(repo, "functions-partners", "lib", "partner", "industry-rates.js"), encoding="utf-8").read()
    plans = {}
    for m in re.finditer(r'\{ key: "(\w+)", name: "[^"]+", lines: \[(.*?)\] \}', src):
        plans[m.group(1)] = [[a, int(b), int(c)] for a, b, c in re.findall(r'\["\w+", "([^"]+)", (\d+), (\d+)\]', m.group(2))]
    rates = {"plans": plans, "kinds": {k[0]: k[3] for k in sheet["kinds"]}}

    out = {"_note": "Made by src/make_data.py from the app's catalog (app/src/main/assets) and the partner portal's rate sheet. Do not edit by hand.",
           "restaurants": rest, "services": svc, "grocery": gro, "loose": len(en), "rates": rates}
    path = os.path.join(DATA, "site.json")
    with io.open(path, "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, separators=(",", ":"))
        f.write("\n")
    n_st = sum(len(k["styles"]) for k in rest); n_tr = sum(len(k["trades"]) for k in svc)
    print("site.json: %d restaurant kinds, %d styles (%d near-copies), %d service kinds, %d trades, %d grocery kinds, %d KB"
          % (len(rest), n_st, sum(s["near"] for k in rest for s in k["styles"]), len(svc), n_tr, len(gro), os.path.getsize(path) // 1024))


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "..", "Platata"))
