"""Tillbehören: sleeves, toploaders, pärmar, akrylskydd, deckboxar, spelmattor och förvaring.

Läses för sig, en gång i timmen, ur butikernas egna sortiment. Resultatet ligger i en egen gren och en egen fil,
så att korten aldrig blandas ihop med tillbehören och äldre appar inte ser dem. Samma regel som för korten: hellre utelämna än visa fel.

Kör: python vakt/tillbehor.py <mapp>
"""
import html as tecken, json, re, sys, time, urllib.parse
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import sortera, vakt

SORTER = {"akryl": "Akrylskydd", "sleeves": "Sleeves", "toploader": "Toploaders", "parm": "Pärmar", "deckbox": "Deckboxar", "matta": "Spelmattor", "forvaring": "Förvaring"}

R = lambda m: re.compile(m, re.I)
# Sådant som delar ord med korttillbehör men är något annat: färg, figurer, brädspel, prylar, eller en låda kort där skyddet följer med.
INTE = R(r"\bak interactive|\bvallejo|\bacrylics\b|\bpaints?\b|\bfärg\b|varnish|\bmedium\b|citadel|army painter|scale ?75|miniatyr|miniature|standee|holografisk akryl|sängförv|hot wheels|1:64|värdepaket|mystery|gift box|blaster|hobby trading|trading card box|card box \((kinesisk|japansk|engelsk)|tom elite|\(tom |landslag|& card set|arkham|wingspan|chroma arcana|diorama|chibi|nendoroid|nyckelring|key ?(ring|chain)|akryltryck|akrylfigur|acrylic (figure|stand figure|key|charm|token)|\btokens?\b|"
         r"stretch goal|character sheet|\brpg\b|dungeons ?& ?dragons|\bd&d\b|pathfinder|rollspel|brädspel|board ?game|sällskapsspel|\binsert\b|insats|folded space|expansion\b|dice|tärning|\bmugg|tallrik|poster|affisch|klistermärk|sticker|panini|topps|fotboll|hockey|fifa|premier league|"
         r"sleeved (booster|blister|pack|display)|booster (pack|display) \(|blister|öppnas live|binder collection|collection box|\+ ?(akryl|acrylic|\d* ?booster)|inkl\.? ?(akryl|booster|1 booster)|med booster|mini portfolio|mini-portfolio|with booster|\bpromo\b|"
         r"fotoalbum|photo album|skivalbum|vinyl|\bcd\b|t-shirt|tröja|mössa|väska\b|ryggsäck|backpack|tote|plånbok|wallet|pennfodral|pencil|barnrum|hylla\b|möbel|lampa|matlåda|vattenflaska|smycke|konsol|controller|switch|playstation|manga box|funko|"
         r"för miniatyrer|warhammer|40k|kill team|skärmatta|cutting mat|mouse ?pad|musmatta|dörrmatta|doormat|badrum|battle ?mat|hobby ?mat|terrain|water ?brush|pensel|lim\b|primer|begagnad|skadad|damaged|b-?ware|\(kopia\)|kopia av|presentkort|gift ?card|"
         r"deck ?pod|squishy|plush|gosedjur|monopol|\blego\b|harry potter|jurassic park tcg deck|escape|pussel|puzzle|\bmålar|"
         r"european|tarot|mini (american|euro|chimera)|\bchimera|dixit|7 wonders|catan|square sleeves|splendor|oversized|large sleeves|comic|serietidning|\bdvd|blu-?ray|sedel|\bmynt\b|\bcoins?\b|frimärk|foto\b")
_SKYDD = r"(skydd|låda|lådor|case|cases|box|boxar|display|stand|ställ|fodral|holder|hållare|protector|cover|ram\b|frame|kub|cube)"
REGLER = [  # första träffen gäller
    ("akryl", R(rf"(akryl|acrylic|plexi)(?=.*{_SKYDD}|{_SKYDD})|{_SKYDD}.*(akryl|acrylic|plexi)|\b(etb|elite trainer box|booster (box|bundle|pack)|upc) (protector|display case)|protector.*(elite trainer box|booster (box|bundle))")),
    ("parm", R(r"pärm|binder|portfolio|zipfolio|\balbum\b|samlaralbum|kortalbum|(\d+|four|nine)[- ]?pocket (pages?|sida|sidor|platinum|secure|silver|side)|pocket pages|platinum pages?|plastfickor för pärm|album ?blad|pärmblad|toploader pages?|page .*pocket|flexxfolio|quadrow|card ?codex|codex")),
    ("toploader", R(r"^(?!.*(divider|avdelare|sleeves? (for|för) |soft sleeves)).*(top ?-?loaders?(?! ?(pärm|binder|album|box|case|låda|förvaring|storage))|semi-? ?rigid|card ?saver|one-?touch|magnet(ic|isk|iska|holder|hållare)?.*(holder|hållare|korthållare|card case)|screwdown|snap card|mag(netic)? ?case|gemloader(?!.*binder))")),
    ("matta", R(r"play ?-?mats?\b|spelmatt|lekmatt|kortmatta|game ?mat\b|\bprime (playmat|2mm|4mm)|stadium mat|mat\b.*(ultra ?pro|gamegenic|dragon shield|ultimate guard)|(ultra ?pro|gamegenic|dragon shield|ultimate guard).*\bmat\b")),
    ("sleeves", R(r"sleeves?\b|kortfick|kortskydd|kortplast|plastfick|deck protectors?|penny ?sleeve|perfect fit|pro-?fit|inner ?fit|undercover|precise-?fit|soft card")),
    ("deckbox", R(r"deck ?-?box|deck ?case|deck holder|deckhållare|kortlek ?box|leklåd|side ?holder|side ?winder|sidewinder|\bboulder\b|alcove|satin (tower|cube)|\bsquire\b|stronghold|watchtower|\bbastion\b|academic \d|star ?mate|omnihive|flip ?n ?tray|flip'n'tray|deck shell|cube shell|double shell|strongbox|\bnest\b.*(dragon|box)|(dragon shield).*\b(nest|shell|vault)\b|squaroe|deck vault|soul-?bound")),
    ("forvaring", R(r"((förvaring|storage|kortlåda|kortbox|card ?box|kartong|låda|\bcase\b|arkhive|twin ?flip|superhive|dungeon \d|vault|toploader ?(box|case|låda)|carrying|resväska|koffert|house|divider|avskiljare|avdelare).*(\bkort|card|slab|graded|psa|tcg|toploader|\d{2,4}\+?\b))|((\bkort|card|slab|graded|psa|tcg|toploader).*(förvaring|storage|låda|box\b|case\b|divider|avskiljare|avdelare))|team ?bags?|slab|graded|gradera(de|t) kort|card stand|kortställ|korthållare|display stand")),
]
# Butikernas egna hyllor som bara innehåller annat.
HYLLA_UT = R(r"paint|modellfärg|miniatur|miniatyr|figur|poster|wall art|decoration|barnrum|books?\b|böcker|brädspel|board|rollspel|dice|tärning|merchandise|kläder|gadgets|leksak|trading card game$|booster|fotbollskort|sällskap|pussel")
HYLLA_IN = R(r"sleeve|pärm|binder|deck ?box|playmat|spelmatt|akryl|acrylic|toploader|förvaring|card (boxes|sleeves|binders)|kortspeltillbehör|samlarkort ?tillbehör|tcg|one ?touch|kort")


def sort(namn, hylla=""):
    """Vilken sorts tillbehör varan är, eller tomt när den inte är något korttillbehör."""
    if INTE.search(namn) or (HYLLA_UT.search(hylla) and not HYLLA_IN.search(hylla)):
        return ""
    return next((s for s, m in REGLER if m.search(namn)), "")


def kod(sku):
    """Tillverkarens artikelnummer i ren form. Samma nummer hos två butiker är samma vara. Butikernas egna nummer blir tomma."""
    s = re.sub(r"[^A-Z0-9]", "", (sku or "").upper())
    if re.fullmatch(r"0?\d{12,13}", s):
        return s.lstrip("0")
    s = re.sub(r"^(ULP|ULTP|ULTRAPRO|UP)(?=E?\d{5})", "ULT", re.sub(r"^ART(?=\d{5})", "AT", s))
    s = re.sub(r"^E(?=\d{5}$)|^(?=\d{5}$)", "ULT", s) if re.fullmatch(r"E?(1[0-9]|8[0-9]|3[0-9]|4[0-9])\d{3}", s) and s.startswith("E") else s
    return s if re.fullmatch(r"(AT|UGD|GGS|ULTE?|VX[A-Z]{2}|RB|BCW|TF|GG)[A-Z0-9]*\d{4}[A-Z0-9]*", s) else ""


# Butiker som läses sida för sida. Varje rad: butik, hyllor, hur varans adress ser ut, antal sidor.
HYLLOR = [("coolcard", ["category/kortforvaring-pokmon?page={sida}", "category/tillbehor-forvaring?page={sida}"], r"^/product/[^/?#]+", 8),
          ("swepoke", ["23-tillbehor?page={sida}"], r"^/(23-tillbehor|alla-produkter)/[^/]+$", 5),
          ("mtgbutiken", ["tillbehor/kortlador", "tillbehor/kortlador-och-plastfickor", "tillbehor"], r"^/tillbehor/[^/]+/[^/?#]+$", 1),
          ("shinycards", ["tillbehor?page={sida}", "pokemon/pokemon-tillbehor?page={sida}"], r"^/(tillbehor|pokemon/pokemon-tillbehor|pokemon/[^/]+)/[^/]+$", 6),
          ("monmon", ["kategori/tillbehor?page={sida}"], r"^/produkt/[^/]+$", 6),
          ("cardgame", ["tcg-tillbehor"], r"^/tcg-tillbehor/[^?#]+$", 1),
          ("cardvalley", ["kategorier/tcg-tillbehor?page={sida}"], r"^/produkter/[^/]+$", 4),
          ("holuxa", ["kategori/sleeves"], r"^/produkt/[^/]+$", 1),
          ("tcgpicks", ["kollektion/tillbehor"], r"^/produkt/[^/]+$", 1),
          ("samlargrottan", ["category/tillbehör?page={sida}"], r"^/product-page/", 4),
          ("cardland", ["tillbehor?page={sida}", "tillbehor/68-sleeves", "tillbehor/forvaring", "tillbehor/one-touches"], r"^/tillbehor/([^/]+/)?[^/]+$", 4),
          ("netgrade", ["kategori/accessories?sida={sida}"], r"^/shop/[^/]+$", 4),
          ("dynastyvault", ["tillbehor?page={sida}"], r"^/tillbehor/[^/]+$", 3),
          ("magicmick", ["tillbehor/deck-boxes", "tillbehor/parmar-och-fickor", "tillbehor/play-mats", "tillbehor/sleeves"], r"^/tillbehor/[^/]+/[^/]+$", 1),
          ("kortlabbet", ["category/forvaring", "category/parmar", "category/sleeves", "category/tillbehor"], r"^/product-page/[^/]+/?$", 1),
          ("cardsbymalcolm", ["produkter/binders"], r"^/product/\d+/[^/]+$", 1),
          ("wobg", ["tillbehor/plastfickor_till_kort/", "tillbehor/forvaring/"], r"^/[^/]+$", 1),
          ("gameshop", ["produkt-kategori/kortspel/page/{sida}/"], r"^/product/kortspel/\d+/[^/]+/?$", 6)]
WEBHALLEN = "https://www.webhallen.com/api/productdiscovery/category/3780?page=%d&touchpoint=DESKTOP&totalProductCount=0"  # avdelningen Tillbehör (Samlarkort)
FARSKT = 6 * 3600  # svarar en butik inte på så här länge (sekunder) visas dess tillbehör inte längre


def snygg(namn):
    """STORA BOKSTÄVER blir vanliga, och skräp i slutet försvinner."""
    namn = re.sub(r"\s*\((multiple|multiple variants|välj färg|flera färger|valfri färg)\)|\s*[-–]\s*välj (färg|variant)|\s*\(max \d+[^)]*\)", "", re.sub(r"\s+", " ", namn), flags=re.I).strip(" -–|")
    if namn.isupper():
        namn = re.sub(r"\b(Pt|Uv|Tcg|Etb|Upc|Psa|Xl|Mtg|Bcw|Kmc)\b", lambda m: m.group().upper(), namn.title()).replace("'S", "'s").replace("´S", "'s").replace("’S", "’s")
    # Märket står ibland både först och sist i namnet.
    return re.sub(r"^(.*\b(Ultimate Guard|Dragon Shield|Ultra ?Pro|Gamegenic)\b.*?)\s+(Ultimate Guard|Dragon Shield|Ultrapro|Ultra Pro|Gamegenic)$", lambda m: m.group(1) if m.group(3).replace(" ", "").lower() == m.group(2).replace(" ", "").lower() else m.group(0), namn, flags=re.I)


def rad(b, s, namn, kr, url, bild="", vid=None, nr="", grund=""):
    return {"sort": s, "butik": b["namn"], "namn": snygg(namn), "kr": round(float(kr), 2), "url": url, "bild": bild if str(bild).startswith("https://") else "", **({"vid": vid} if vid else {}), "kod": nr, "grund": grund or url}


def shopify(text, b):
    rot, ut = "https://" + urllib.parse.urlsplit(b["url"]).netloc, []
    for p in json.loads(text)["products"]:
        s = sort(p["title"], p.get("product_type") or "")
        if not s or vakt.SLUT.search(p["title"]):
            continue
        kvar = [v for v in p["variants"] if v.get("available") and float(v.get("price") or 0) > 0]
        if not kvar:
            continue
        url, bild = f"{rot}/products/{p['handle']}", next((i["src"] for i in p.get("images") or [] if i.get("src", "").startswith("https://")), "")
        nr = [kod(v.get("sku")) for v in kvar]
        if len(p["variants"]) > 1 and all(nr) and len(set(nr)) == len(nr):  # varje färg har sitt eget nummer och kan jämföras för sig
            for v, n in zip(kvar, nr):
                ut.append(rad(b, s, f"{snygg(p['title'])} – {v['title']}", v["price"], f"{url}?variant={v['id']}", (v.get("featured_image") or {}).get("src") or bild, v["id"], n, url))
            continue
        v = min(kvar, key=lambda v: float(v["price"]))
        olika = len({v["price"] for v in kvar}) > 1  # 1 st och 25-pack på samma sida: skriv vilken priset gäller
        ut.append(rad(b, s, f"{snygg(p['title'])} – {v['title']}" if olika else p["title"], v["price"], f"{url}?variant={v['id']}" if olika else url, bild, v["id"], kod(v.get("sku")) if len(p["variants"]) == 1 else ""))
    return ut


def woo(text, b):
    ut = []
    for p in json.loads(text):
        namn, pr = tecken.unescape(re.sub(r"<[^>]+>", "", p["name"])).strip(), p.get("prices") or {}
        s = sort(namn, "")
        if not s or vakt.SLUT.search(namn) or not p.get("is_in_stock") or not p.get("is_purchasable", True) or p.get("is_on_backorder"):
            continue
        if pr.get("currency_code") != "SEK":
            raise vakt.Fel(f"priset är i {pr.get('currency_code')}, inte kronor")
        kr = int(pr.get("price") or 0) / 10 ** int(pr.get("currency_minor_unit") or 0)
        if kr:
            ut.append(rad(b, s, namn, kr, p["permalink"], next((i["src"] for i in p.get("images") or [] if i.get("src")), ""), None, kod(p.get("sku"))))
    return ut


def webhallen(text, b):
    """Webhallen har en egen avdelning, Tillbehör (Samlarkort). Bara det som finns i webblagret tas med."""
    ut = []
    for p in json.loads(text).get("products") or []:
        namn, pr = p["name"].strip(), p.get("price") or {}
        if "Tillbehör (Samlarkort)/" not in (p.get("categoryTree") or "") or pr.get("currency") != "SEK" or not ((p.get("stock") or {}).get("web") or 0) > 0 or ((p.get("release") or {}).get("timestamp") or 0) > time.time():
            continue
        s = sort(namn) or {"Standard Sleeves": "sleeves", "Pärmar & Plastfickor": "parm", "Kortlådor": "deckbox", "Spelmattor": "matta"}.get(p["categoryTree"].split("(Samlarkort)/")[1].split("/")[0], "")
        if s:
            ut.append(rad(b, s, namn, pr["price"], f"https://www.webhallen.com/se/product/{p['id']}-{re.sub(r'[^A-Za-z0-9]+', '-', namn).strip('-')}", p.get("image") or ""))
    return ut


def hyllor(b, sidorna, lank, antal, hamta, priser, vila):
    """Vanliga butikssidor. Priset i listan bekräftas på varans egen sida innan det visas, precis som för korten."""
    rot, alla = "/".join(b["url"].split("/")[:3]) + "/", {}
    egen = {k: v for k, v in b.items() if k not in ("bara", "slugnamn", "kollektioner")}
    for hylla in sidorna:
        for n in range(1, (antal if "{sida}" in hylla else 1) + 1):
            try:
                text = hamta(rot + hylla.replace("{sida}", str(n)))
            except Exception as e:
                if getattr(e, "code", 0) in (400, 404):
                    break
                raise
            nya = {k: v for k, v in vakt.varor_html(text, {**egen, "url": rot + hylla.split("?")[0], "lank": lank}).items() if k not in alla}
            alla.update(nya)
            time.sleep(b.get("vila", vila))
            if not nya:
                break
    har = {k: {**v, "sort": s} for k, v in alla.items() if (s := sort(v["namn"])) and not vakt.SLUT.search(v["namn"])}
    minne = vakt.redda_priser(har, priser, hamta, time.time(), vila=1, timmar=24, lita=True, tyst=bool(b.get("tyst")))
    return [rad(b, v["sort"], v["namn"], vakt.tal(v["pris"]), v["url"], v.get("bild") or "") for v in har.values() if v["lager"] is True and v["pris"]], minne


def las(b, hamta, minne, vila=1.5):
    """Alla tillbehör i en butik. minne är butikens eget och ändras på plats."""
    hylla = next((h for h in HYLLOR if h[0] == b["id"]), None)
    if hylla:
        ut, minne["priser"] = hyllor(b, *hylla[1:], hamta, minne.get("priser", {}), vila)
        return ut
    rot, ut = "https://" + urllib.parse.urlsplit(b["url"]).netloc, []
    adress = {"shopify": f"{rot}/products.json?limit=250&page=%d", "woo": f"{rot}/wp-json/wc/store/v1/products?per_page=100&page=%d", "webhallen": WEBHALLEN}[b["typ"]]
    for n in range(1, 61):
        text = hamta(adress % n)
        antal = len(json.loads(text)["products"] if b["typ"] != "woo" else json.loads(text))
        ut += {"shopify": shopify, "woo": woo, "webhallen": webhallen}[b["typ"]](text, b)
        time.sleep(b.get("vila", vila))
        if antal < {"shopify": 200, "woo": 80, "webhallen": 1}[b["typ"]]:
            break
    if b["typ"] != "webhallen" and ut and minne.get("valuta") != time.strftime("%Y-%m-%d"):  # en gång om dagen: säger butikens egen sida kronor och samma pris?
        prov = [r for r in ut if "?variant=" not in r["url"]] or ut
        vakt.krav_kronor(b, {r["url"]: {"lager": True, "pris": vakt.kronor(r["kr"]), "url": r["url"]} for r in prov}, hamta)
        minne["valuta"] = time.strftime("%Y-%m-%d")
    return ut
