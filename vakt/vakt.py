"""Kollar butikernas webblager och skriver larm till data/larm.json.

Kör: python vakt/vakt.py data
Första gången en butik kollas sparas bara läget. Därefter blir det larm när något som var slut finns igen,
eller när en ny vara dyker upp.
"""
import gzip
import hashlib, html as tecken, json, os, re, sys, threading, time, urllib.error, urllib.parse, urllib.request
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from email.utils import parsedate_to_datetime
from pathlib import Path
from zoneinfo import ZoneInfo

from bs4 import BeautifulSoup

import forbok, sortera, spel

BOT = "PacktownBot/0.1 (lagerbevakning av samlarkort; kontakt: github.com/WissamRipple/Packdrop)"
MED = re.compile(r"booster|elite trainer|\betb\b|blister|bundle|display|collection|\btins?\b|\bbox|checklane|\bdeck|build ?& ?battle|"
                 r"starter set|card set|coin set|(card )?file set|center set|luxury set|fun pack|expansion pack|gem pack|samlingsbox|japansk[at]? paket", re.I)
UTAN = re.compile(r"^\W*boosters?\W*$|^\W*(swepoke )?akryl|importvara|lunch|slumpmässig påse|sleeve(?!d)|playmat|spelmatt|gosedjur|plush|pärm|album|portfolio|binder(?! collection)|blind box|toploader|deck ?box|deck protector|"
                  r"akryl(skydd|box|håll|ställ)|acrylic|phoenix shield|evoretro|protector|förvaring|ingår ej|re-ment|magnet(?!on)|badge|\bpromo$|"
                  r"b2b|#\d+/\d+|\d{2,3}/\d{2,3}\b|\(kopia\)|monopol|faktabok|lego\b|portfolio|nyckelring|battle figure|"
                  r"ultimate guard|storage|card ?box|deck (case|pro)\b|\breverse\b|\([a-z]{2,4} \d+\)|öppnas live|\bblind\b|"
                  r"ultra ?pro\b|magic|yu-gi-oh|lorcana|one piece|flesh (and|&) blood|digimon|riftbound|dragon ball|star wars|"
                  r"(?<!dream )league(?! battle deck)|biljett|\bticket|turnering|(?<!true )mystery|löskort|pack battle|humidity|foil armor|gamegenic|keyforge|slider box|bento|one-touch|mumin|moomin|hobbit|lord of the rings|box case|deck holder|mcdonald(?!.*booster)|- #\d+ -|\b\d{1,3}/\d{2,3}\b|\(cp\d \d+\)|^(?!.*(pack|booster)).*classic collection|\b(cgc|rauk|bgs) \d|display case|\betb case|classic collection - pokemonkort|topps|panini|marvel|naruto|gundam|union arena|weiss schwarz|final fantasy|hockey|fotboll|\bpsa\b|pussel|\bjumbo card|\bjumbo(?! box)(?!.*(booster|\d ?pack))|klistermärk|"
                  r"prenumeration|bukett|skyddsfick|\bpet-|protective|protection|gelpenn|bitty ?pop|funko|\bfigure\b(?! collection)|light up|holder|\bstand\b|booster case|polaroid|\btote\b|\bmugg|\bglas\b|jersey|matlåd|\bno\.? ?\d{3}\b|carry case|"
                  r"la ?liga|\bfifa\b|hot wheels|adrenalyn|adrenxl|premier league|\buefa\b|\bnhl\b|formula 1|match attax|squishmallow|brainrot|\bvolym\b", re.I)
SLUT = re.compile(r"slutsåld|utsål[dt]|slut (i|på) lager|ej i lager|inte i lager|tillfälligt slut|utgått|kommande|kommer snart|förköp|förhands|förbeställ|pre-?order", re.I)
SLUTSALD = re.compile(r"slutsåld|utsål[dt]|slut (i|på) lager|ej i lager|inte i lager|tillfälligt slut|utgått|fullbok", re.I)  # en förbokning som inte går att boka
FINNS = re.compile(r"i lager|\bköp\b|lägg i (varukorg|kundvagn)", re.I)
PRIS = re.compile(r"(?<!\d)(?:[1-9]\d{0,2}(?:[ \u00a0\u202f]\d{3})+|\d+)(?:[,.]\d\d)?\s*(?:kr|sek)\b", re.I)
VARUHUS = re.compile(r"Åhléns\s+([A-ZÅÄÖ][A-Za-zåäöÅÄÖé ]{1,40}?)\s+(Slut i lager|Få i lager|I lager)", re.I)
BORTA = 3            # så många kontroller i rad en vara ska saknas innan den räknas som slut
PAUS = 6 * 3600      # samma vara larmar högst så här ofta (sekunder)
GAMMALT = 3600       # svarar en butik inte på så här länge (sekunder) visas dess varor inte längre
VILFIL = "vila-github.json" if os.environ.get("GITHUB_ACTIONS") else "vila.json"  # en butik som säger nej till en dator kan svara en annan
KOD = Path(__file__).read_bytes().replace(b"\r\n", b"\n")  # samma på Windows och GitHub, de delar läge
FALSKA = {"packsonpacks-1798153742", "swepoke-1798339044"}  # larm som gick ut av misstag och ska bort ur listan
HUS = ("ahlens", "webhallenhus", "lekiahus", "sfhus")  # butiker där vi ser lagret i varje varuhus
LIVE = re.compile(r"[oö]?pp?nas-live", re.I)  # paketet öppnas i butikens sändning. Du får korten men inget oöppnat paket, så priset går inte att jämföra
VALJER_SJALV = {"spelparken", "cardvalley", "cardgame"}  # samma länk men kunden väljer själv om paketet ska skickas oöppnat (kollat 28 dec 2026)
SPARA = 400          # så många larm ligger kvar i listan
FLODE = 3 * 3600     # en utlämnad varulista som är äldre än så här (sekunder) visas inte
MAPP = Path("data")  # där varulistorna från vakt/flode.py ligger


def typ(namn):
    """Det användaren kan välja larm om: etb, display, booster eller ovrigt (samlarboxar, tins, lekar)."""
    for t, m in (("etb", r"elite trainer|\betb\b"), ("display", r"booster (display )?box|japansk box|booster.*display|display.*booster|^(?!.*(set|tin)\b).*display"),
                 ("ovrigt", r"build ?& ?battle|starter set|card set|coin set|file set|center set|luxury set|samlingsbox|\btins?\b|collection|samling|\bbox|\bdeck")):
        if re.search(m, namn, re.I):
            return t
    return "booster"


ROBOTKOLL = re.compile(r"<title[^>]*>\s*(ett ögonblick|just a moment|attention required|access denied)", re.I)


class Fel(Exception):
    pass


class Vilar(Fel):
    """Butiken läses mer sällan än de andra, för att inte störa. Det som lästes sist gäller så länge."""


def vilar(b, last):
    """Dags att läsa butiken igen? "minuter" står i butikens inställningar."""
    if time.time() - last < b.get("minuter", 0) * 60:
        raise Vilar("läses mer sällan")


def gammalt(b):
    return max(GAMMALT, b.get("minuter", 0) * 60 + 2400)


def hamta(url, data=None, huvud={}):
    url = urllib.parse.quote(url, safe="%/:?=&#+,;@!$'()*~[]")
    # Vakten körs från en dator i USA. Utan kakan visar en del butiker dollar eller priser utan moms.
    q = urllib.request.Request(url, headers={"User-Agent": BOT, "Accept-Language": "sv-SE,sv", "Cookie": "localization=SE; cart_currency=SEK", **huvud}, data=data)
    with urllib.request.urlopen(q, timeout=30) as s:
        rad = s.read()
        svar = (gzip.decompress(rad) if s.headers.get("Content-Encoding") == "gzip" else rad).decode("utf-8", "replace")
    if ROBOTKOLL.search(svar[:4000]):
        fel = Fel("butiken visar en robotkontroll, vi låter den vara i sex timmar")
        fel.code, fel.vila = 403, 6 * 3600
        raise fel
    return svar


_DELAT, _LAS = {}, threading.Lock()


def delad(b, hamta_):
    """Webhallens och SF Bokhandelns nätlager och hyllor står på samma sidor. De hämtas en gång och delas, så att butiken slipper dubbla besök."""
    if not b["typ"].startswith(("webhallen", "sf")) or hamta_ is not hamta:
        return hamta_

    def f(url):
        with _LAS:
            if time.time() - _DELAT.get(url, (0,))[0] > 240:
                _DELAT[url] = (time.time(), hamta(url))
            return _DELAT[url][1]
    return f


def bildlank(img, bas):
    """Adressen till butikens egen bild. Bilder som laddas in sent ligger i data-src eller srcset."""
    if img is None:
        return ""
    for falt in ("data-srcset", "srcset", "data-src", "data-original", "src"):
        varde = (img.get(falt) or "").strip()
        if not varde or varde.startswith("data:"):
            continue
        if "srcset" in falt:  # flera storlekar: ta den minsta som är minst 300 bred, annars den största
            val = [(int(w), u) for u, w in re.findall(r"(\S+)\s+(\d+)w", varde)]
            varde = (min((v for v in val if v[0] >= 300), default=None) or max(val))[1] if val else varde.split()[0].rstrip(",")
        url = urllib.parse.urljoin(bas, varde.replace(" ", "%20"))
        if url.startswith("https://") and "NoPicture" not in url:  # World of Board Games har en ruta med "Bild saknas"
            # Wix visar först en suddig miniatyr, samma bild finns i läsbar storlek.
            return re.sub(r"(static\.wixstatic\.com/media/[^/]+)/v1/(?:fill|fit)/[^/]+/", r"\1/v1/fit/w_500,h_500,q_85/", url)
    return ""


def bakgrund(kort, bas):
    """En del butiker lägger bilden som bakgrund i stället."""
    m = re.search(r"url\([\"']?([^\"')]+)", " ".join(str(e.get("style", "")) + " url(" + str(e.get("data-bg", ")")) + ")" for e in kort.find_all(True)))
    url = urllib.parse.urljoin(bas, m.group(1)) if m else ""
    return url if url.startswith("https://") else ""


def varor_html(html, b):
    """Hittar varje produktlänk och letar upp det största block som bara handlar om den varan."""
    soppa, monster, hittade = BeautifulSoup(html, "html.parser"), re.compile(b["lank"]), {}

    def nyckel(a):
        delar = urllib.parse.urlsplit(urllib.parse.urljoin(b["url"], a.get("href", "")))
        if delar.netloc.removeprefix("www.") != urllib.parse.urlsplit(b["url"]).netloc.removeprefix("www."):
            return None
        if not monster.search(delar.path):
            return None
        return re.sub(r"^/[^/]+/", f"/{b['hylla']}/", delar.path) if b.get("hylla") else delar.path

    for a in soppa.find_all("a", href=True):
        k = nyckel(a)
        if not k:
            continue
        kort = a
        while kort.parent is not None and {nyckel(x) for x in kort.parent.find_all("a", href=True)} - {None} == {k}:
            kort = kort.parent
        text = kort.get_text(" ", strip=True)
        rubrik = kort.find(["h1", "h2", "h3", "h4", "h5"], string=lambda s: not s or not re.fullmatch(r"\s*(sänkt pris|rea|nyhet|slutsåld|kampanj)\s*", s, re.I))
        lankar = [x.get_text(" ", strip=True) for x in kort.find_all("a", href=True) if nyckel(x) == k]
        bild = kort.find("img", alt=True)
        namn = (rubrik.get_text(" ", strip=True) if rubrik else "") or (bild["alt"].strip() if bild else "") or a.get("title", "").strip() or max(lankar, key=len, default="")
        namn = re.sub(r"\s+(ordinarie )?pris\s+\d.*$|\s+\|\s+[A-Z0-9-]{5,}$", "", namn, flags=re.I)  # Wix lägger priset i länken, andra sitt artikelnummer
        namn = re.sub(r"(?<=\D)\s+\d{1,3}(?:[ \u00a0\u202f]?\d{3})*(?:,\d\d)?\s*kr$", "", namn, flags=re.I)  # priset sist i rubriken
        if b.get("slugnamn") or not namn:
            namn = k.strip("/").rsplit("/", 1)[-1].replace("-", " ").title()
            namn = re.sub(r"\s+(Pok)?\d{5,}\b.*$", "", namn)  # artikelnumret
        if b.get("bara") and not re.search(b["bara"], f"{namn} {k}", re.I):
            continue
        if b.get("inte") and re.search(b["inte"], text, re.I):
            continue  # begagnat och evenemang, sådant som inte går att jämföra med en ny vara
        if b["typ"] == "lista":
            lager = not SLUT.search(text)
        else:
            lager = False if SLUT.search(text) else True if FINNS.search(text) else None
        # Radbrytning mellan sidans delar, annars kan ett antal bredvid priset ("30" och "999 kr") bli 30 999 kr.
        # Namnet tas bort av samma skäl, det kan sluta med ett årtal.
        rader = "\n".join(s for s in kort.stripped_strings).replace(namn, "\n")
        priser = PRIS.findall(rader)
        pris = priser[0] if priser else ""
        if b["typ"] == "lista" and not pris:
            continue  # en länk i menyn, ingen vara
        if b.get("tyst") and lager is None and pris:
            lager = True  # butiken skriver bara ut när något är slut
        if b.get("finns"):  # butiker där köpknappen syns även när varan är slut eller bara kan förbokas
            lager = False if SLUT.search(text) else True if re.search(b["finns"], text, re.I) else False if b.get("annars_slut") else None
        markt = kort.get("data-lager") or next((x["data-lager"] for x in kort.find_all(attrs={"data-lager": True})), "")
        if markt:  # butiken skriver lagret i varans ruta: "i-lager" eller "slut"
            lager = not re.search("slut|kommer|kommande", markt, re.I)
        if lager is None and not pris:
            continue
        hittade[k] = {"namn": namn, "bild": bildlank(kort.find("img"), b["url"]) or bakgrund(kort, b["url"]), "pris": kronor(tal(pris)) if pris else "", "lager": lager,
                      "url": urllib.parse.urljoin(b["url"], k),
                      "flera": len({tal(p) for p in priser}) > 1,
                      "kop": lager is True or not markt and not SLUTSALD.search(text) and bool(re.search(r"\bköp\b|lägg i (varukorg|kundvagn)|\bboka\b|förhandsboka|förboka|förbeställ", text, re.I)),
                      **({"fb": t} if (t := forbok.tecken(namn, "", text)) else {})}
    return hittade


def tal(pris):
    """'1 899,50 kr' blir 1899.5. Inget pris blir 0."""
    s = re.sub(r"[^\d,.]", "", str(pris))
    s = re.sub(r"[.,](?=\d{3}(\D|$))", "", s).replace(",", ".")  # 3.295 är tre tusen, inte tre kronor
    try:
        return float(s)
    except ValueError:
        return 0.0


def fakta(html):
    """Pris och lager ur sidans egna produktuppgifter (schema.org), de som butiken lämnar till Google. Okänt blir None."""
    soppa, kr, finns = BeautifulSoup(html, "html.parser"), None, None
    valuta = re.search(r'"priceCurrency"\s*:\s*"([A-Z]{3})"|price:currency"\s+content="([A-Z]{3})"', html)
    if valuta and "SEK" not in valuta.groups():
        raise Fel(f"priset är i {valuta.group(1) or valuta.group(2)}, inte kronor")

    def ga(x):
        nonlocal kr, finns
        if isinstance(x, list):
            for y in x:
                ga(y)
        elif isinstance(x, dict):
            flera = next((x[n] for n in ("hasVariant", "offers") if isinstance(x.get(n), list)), None)
            if flera and kr is None:  # flera varianter: billigaste som finns
                alla = []
                for y in flera:
                    kr = finns = None
                    ga(y)
                    alla.append((finns, kr))
                val = [k for f, k in alla if f and k] or [k for f, k in alla if k]
                kr = min(val, default=None)
                finns = True if any(f for f, _ in alla) else False if alla and all(f is False for f, _ in alla) else None
            if "Offer" in str(x.get("@type")) and kr is None:
                spec = x.get("priceSpecification")
                p = x.get("price") or x.get("lowPrice") or (spec.get("price") if isinstance(spec, dict) else None)
                if p:
                    kr = tal(p)
                    a = str(x.get("availability", ""))
                    finns = False if re.search("OutOfStock|SoldOut|Discontinued", a) else True if re.search("InStock|Limited|InStoreOnly|OnlineOnly", a) else None
            for y in x.values():
                ga(y)
    for s in soppa.find_all("script", type="application/ld+json"):
        try:
            ga(json.loads(s.string or "", strict=False))
        except ValueError:
            pass
    if kr is None:
        m = soppa.find("meta", property=re.compile("price:amount")) or soppa.find(attrs={"itemprop": "price"})
        kr = tal(m.get("content") or m.get_text()) if m else None
        a = soppa.find(attrs={"itemprop": "availability"}) or soppa.find("meta", property=re.compile("availability"))
        if a and finns is None:
            a = str(a.get("href") or a.get("content"))
            finns = False if re.search("out|sold", a, re.I) else True if re.search("in ?stock", a, re.I) else None
    return kr or None, finns


def kronor(belopp):
    """1899 blir '1 899 kr', 35.6 blir '35,60 kr'."""
    hel, ore = divmod(round(belopp * 100), 100)
    return f"{hel:,}".replace(",", " ") + (f",{ore:02d}" if ore else "") + " kr"


def varans_sida(v, hamta):
    """(pris, finns) enligt varans egen sida. Shopify har samma uppgifter i ett enklare format."""
    if "cdn.shopify" in v.get("bild", "") and "/products/" in v["url"]:
        j = json.loads(hamta(v["url"] + ".js"))
        kr = [x["price"] for x in j["variants"] if x["available"] or not j["available"]]
        return (min(kr) / 100 if kr else None), j["available"]
    sida = hamta(v["url"])
    kr, finns = fakta(sida)
    if not v.get("bild"):
        m = re.search(r'property="og:image"\s+content="(https://[^"]+)"|content="(https://[^"]+)"\s+property="og:image"', sida)
        v["bild"] = tecken.unescape(m.group(1) or m.group(2)) if m else ""
    if kr is None and v["pris"]:  # inga produktuppgifter alls, då ska samma pris åtminstone stå i texten
        text = re.sub(r"\s+", " ", BeautifulSoup(sida, "html.parser").get_text(" ", strip=True))
        if tal(v["pris"]) in {tal(p) for p in PRIS.findall(text)}:
            kr = tal(v["pris"])
            finns = True if FINNS.search(text) and not SLUT.search(text) else None
    return kr, finns


def bekrafta(b, varor, hamta, vila=1):
    """Sista kontrollen före ett larm. Det som är slut på varans egen sida tas bort, och sidans pris gäller."""
    ut = []
    if b["typ"] in ("flode", "nerdnest"):  # butiken släpper inte in oss på varans sida, listan är deras egen
        return [v for v in varor[:25] if not felmarkt(v)]
    for v in varor[:25]:
        if felmarkt(v):
            continue
        try:
            kr, finns = varans_sida(v, hamta)
            if b["typ"] == "shopify" and finns and fakta(hamta(v["url"]))[1] is False:
                finns = False
        except Exception:  # gick inte att kolla, då väntar larmet till nästa gång
            continue
        time.sleep(vila)
        # Varor som bara säljs i butik står ofta som slut på nätet, där går det inte att läsa ut lagret så här.
        if finns is False and b["typ"] in ("html", "shopify", "woo"):
            continue
        ut.append({**v, "pris": kronor(kr) if kr else "" if v.get("flera") else v["pris"]})
    return ut


def redda_priser(varor, minne, hamta, nu, vila=1, timmar=24, lita=False, tyst=False):
    """Priserna från vanliga butikssidor bekräftas på varans egen sida innan de visas. Svaret gäller ett dygn, så länge
    priset i listan är detsamma. Saknar sidan uppgifter får listans pris gälla, om det bara stod ett. Annars visas inget pris."""
    nytt, hamtade = {}, 0
    if timmar == 0:  # butiken vill inte ha så många besök, och listan har redan visat sig stämma. Står det flera priser visas inget.
        for v in varor.values():
            v["pris"] = "" if v.get("flera") else v["pris"]
        return minne
    for v in varor.values():
        if "flera" not in v or v["lager"] is not True:
            continue
        gammal = minne.get(v["url"])
        if not (gammal and gammal[0] == v["pris"] and nu - gammal[2] < (1 if gammal[3:4] == [False] else timmar) * 3600):
            if hamtade >= 70:  # resten tas nästa gång
                v["pris"] = ""
                if tyst:  # listan säger inte om den finns. Då vet vi inget förrän sidan är läst
                    v["lager"] = None
                continue
            hamtade, hade = hamtade + 1, bool(v.get("bild"))
            try:
                kr, finns = varans_sida(v, hamta)
            except Exception:
                v["pris"] = ""
                if tyst:
                    v["lager"] = None
                continue
            gammal = [v["pris"], kronor(kr) if kr else "" if v["flera"] else v["pris"], nu, finns, *([v["bild"]] if v.get("bild") and not hade else [])]
            time.sleep(vila)
        nytt[v["url"]] = gammal
        v["pris"] = gammal[1]
        if not v.get("bild") and len(gammal) > 4:
            v["bild"] = gammal[4]
        if lita and gammal[3:4] == [False]:
            v["lager"] = False  # listan säger att den finns, men varans egen sida säger slut
    return nytt


def krav_kronor(b, varor, hamta):
    """Shopify kan svara i besökarens valuta. En varas egen sida måste säga SEK och samma pris, annars hoppas butiken över."""
    prov = [v for v in varor.values() if v["lager"] and v["pris"]] or [v for v in varor.values() if v["pris"]]
    if not prov:
        return
    oren = sum(round(tal(v["pris"]) % 1, 2) not in (0, .5, .9, .95, .99) for v in prov)  # 89,90 är ett vanligt pris, 71,20 är 89 utan moms
    if len(prov) >= 5 and oren > len(prov) * 0.4:
        raise Fel(f"{oren} av {len(prov)} priser slutar på ören, troligen utan moms")
    valuta = kr = "?"
    for v in prov[:6]:
        try:
            sida = hamta(v["url"])
        except urllib.error.HTTPError:
            continue
        m = re.search(r'price:currency"\s+content="([A-Z]{3})"|"priceCurrency"\s*:\s*"([A-Z]{3})"|"currency"\s*:\s*"([A-Z]{3})"', sida)
        valuta, kr = next((g for g in m.groups() if g), "?") if m else "?", fakta(sida)[0]
        if valuta == "SEK" and (kr is None or abs(kr - tal(v["pris"])) < 1):
            return
        # WooCommerce säger själv att valutan är kronor. Då räcker det att samma pris står på varans sida.
        if b["typ"] == "woo" and valuta == "?" and tal(v["pris"]) in {tal(p) for p in PRIS.findall(BeautifulSoup(sida, "html.parser").get_text(" "))}:
            return
    raise Fel(f"kunde inte bekräfta priser i kronor ({valuta}, sidan {kr}, listan {v['pris']})")


def pokemon(b, namn, grupp):
    """Hör varan till Pokémon? Många butiker skriver bara setets namn, "Delta Reign Booster Bundle". Kända set räcker, om inget annat kortspel nämns."""
    if re.search(b["bara"], f"{namn} {grupp}", re.I):
        return True
    return bool(MED.search(namn)) and not spel.vilket(namn) and not spel._ANNAT.search(f"{namn} {grupp}") and sortera.kant_set(namn)


def varor_shopify(text, b):
    rot, ut = "https://" + urllib.parse.urlsplit(b["url"]).netloc, {}
    for p in json.loads(text)["products"]:
        if b.get("bara") and not pokemon(b, p["title"], f"{p.get('vendor', '')} {p.get('product_type', '')} {p.get('tags', '')}"):
            continue
        ut["/products/" + p["handle"]] = rad_shopify(p, rot)
    return ut


def varor_nerdnest(start, b, hamta):
    """Nerd Nest har sagt ja till att vi visar deras förseglade varor, inga lösa kort (31 december 2026).
    Butikens egen sida hämtar varorna från Shopify. Vi gör likadant och läser uppgifterna ur sidan varje gång, inget av det sparas eller skrivs ut."""
    fil = re.search(r"/assets/index-[\w-]+\.js", start)
    m = fil and re.search(r'"([\w-]+\.myshopify\.com)".{0,120}?graphql\.json`,\w+="(\w{20,})"', hamta("https://nerdnest.se" + fil[0], None, {"Accept-Encoding": "gzip"}))
    if not m:
        raise Fel("hittade inte varulistan, sidan kan ha gjorts om")
    ut, efter = {}, None
    for _ in range(8):
        fraga = "query($e:String){products(first:100,after:$e,query:%s){nodes{title handle productType vendor tags description featuredImage{url} variants(first:20){nodes{id availableForSale price{amount currencyCode}}}} pageInfo{hasNextPage endCursor}}}" % json.dumps('product_type:Sealed OR product_type:"Pokemon TCG - Sealed" OR tag:sealed OR tag:"format:sealed"')
        svar = json.loads(hamta(f"https://{m[1]}/api/2025-07/graphql.json", json.dumps({"query": fraga, "variables": {"e": efter}}).encode(), {"Content-Type": "application/json", "X-Shopify-Storefront-Access-Token": m[2]}))
        if not (svar.get("data") or {}).get("products"):
            raise Fel("varulistan svarade inte som den brukar")
        d = svar["data"]["products"]
        for p in d["nodes"]:
            slag = f"{p['productType']} {' '.join(p['tags'])}".lower()
            if re.search(r"l[öo]skort|singles?\b|format:(raw|graded|slab)|graderat|slabs?\b|tillbeh[öo]r", slag) or any(v["price"]["currencyCode"] != "SEK" for v in p["variants"]["nodes"]):
                continue
            rad = rad_shopify({"title": re.sub(r"\s+-\s+Pok[eé]mon$", "", p["title"]), "handle": p["handle"], "tags": p["tags"], "body_html": p["description"], "images": [{"src": (p["featuredImage"] or {}).get("url", "")}],
                               "variants": [{"price": v["price"]["amount"], "available": v["availableForSale"]} for v in p["variants"]["nodes"]]}, "https://nerdnest.se")
            ut["/product/" + p["handle"]] = {**rad, "url": "https://nerdnest.se/product/" + p["handle"]}
        efter = d["pageInfo"]["endCursor"]
        if not d["pageInfo"]["hasNextPage"]:
            return ut
    return ut


def varor_woo(text, b, andra=False, tvinga=""):
    """WooCommerce lämnar ut hela sortimentet som data, med valuta, pris och om varan går att köpa. Med andra=True tas bara de andra kortspelen."""
    ut = {}
    for p in json.loads(text):
        namn, pr = tecken.unescape(re.sub(r"<[^>]+>", "", p["name"])).strip(), p.get("prices") or {}
        grupp = "|".join(tecken.unescape(x["name"]) for n in ("categories", "tags", "brands") for x in p.get(n) or [])
        if pr.get("currency_code") != "SEK":
            raise Fel(f"priset är i {pr.get('currency_code')}, inte kronor")
        g = ""
        if andra:
            g = spel.vilket(namn, grupp) or (tvinga if not spel._ANNAT.search(namn) else "")
            if not g or not spel.duger(namn):
                continue
        elif b.get("bara") and not pokemon(b, namn, grupp):
            continue
        kr = int(pr.get("price") or 0) / 10 ** int(pr.get("currency_minor_unit") or 0)
        ut[urllib.parse.urlsplit(p["permalink"]).path] = {
            "kop": bool(p.get("is_in_stock") and p.get("is_purchasable", True)), **({"fb": t} if (t := forbok.tecken(namn, grupp, tecken.unescape(p.get("short_description") or ""))) else {}),
            "namn": namn, "bild": next((i["src"] for i in p.get("images") or [] if str(i.get("src", "")).startswith("https://")), ""), "pris": kronor(kr) if kr else "",
            "lager": bool(p.get("is_in_stock") and p.get("is_purchasable", True) and not p.get("is_on_backorder")) and not SLUT.search(f"{namn} {(p.get('stock_availability') or {}).get('text', '')}"),
            "url": p["permalink"], **({"spel": g} if g else {})}
    return ut


def varor_flode(text, b, andra=False):
    """Varulistan som butiken själv lämnar ut, redan rensad av vakt/flode.py. Med andra=True tas bara de andra kortspelen."""
    d = json.loads(text)
    if time.time() - d["tid"] > FLODE:
        raise Fel(f"varulistan är {(time.time() - d['tid']) / 3600:.0f} timmar gammal")
    return {urllib.parse.urlsplit(v["url"]).path: {"namn": v["namn"], "bild": v["bild"], "pris": kronor(v["kr"]) if v["kr"] else "", "lager": v["lager"] and not SLUT.search(v["namn"]),
                                                   "url": v["url"], **({"spel": v["spel"]} if andra else {})} for v in d["varor"] if bool(v["spel"]) == andra}


def varor_webhallen(text, b, andra=False, tvinga=""):
    """Webhallens egen produktsökning. Bara samlarkorten tas med, och bara det som finns i webblagret räknas som i lager.
    Har butiken "hus" läses i stället hyllan i varje butik: en rad per vara och butik."""
    ut = {}
    for p in json.loads(text).get("products") or []:
        trad, namn, pr = p.get("categoryTree") or "", p["name"].strip(), p.get("price") or {}
        if "Samlarkortspel (TCG)/" not in trad:
            continue
        g = ""
        if andra:
            g = spel.vilket(namn, trad.split("(TCG)/", 1)[1].replace("/", "|")) or (tvinga if not spel._ANNAT.search(namn) else "")
            if not g or not spel.duger(namn):
                continue
        elif not re.search("pok[eé]mon", trad, re.I):
            continue
        if pr and pr.get("currency") != "SEK":
            raise Fel(f"priset är i {pr.get('currency')}, inte kronor")
        lager, slapps = p.get("stock"), (p.get("release") or {}).get("timestamp") or 0
        kr = float(pr.get("price") or 0)
        lager, saljs = lager if isinstance(lager, dict) else {}, slapps < time.time() and not SLUT.search(namn)
        rad = {"namn": namn, "bild": p.get("image") or "", "pris": kronor(kr) if kr else "", "lager": (lager.get("web") or 0) > 0 and saljs,
               "url": f"https://www.webhallen.com/se/product/{p['id']}-{re.sub(r'[^A-Za-z0-9]+', '-', namn).strip('-')}", **({"spel": g} if g else {})}
        if not b.get("hus"):  # Webhallen skriver släppdagen. Bokar gör man bara som medlem, så varan visas som kommande
            ut[f"/{p['id']}"] = {**rad, "kop": rad["lager"], **({"fb": [True, f"släpps {time.strftime('%Y-%m-%d', time.gmtime(slapps + 7200))}"]} if slapps > time.time() else {})}
        for nr, hus in b.get("hus", {}).items():
            antal = lager.get(nr) or 0
            ut[f"/{p['id']}|{hus}"] = {**rad, "hus": hus, "stad": hus.split()[0], "lager": antal > 0 and saljs, "fa": antal <= 2}
    return ut


def varor_sf(text, b, andra=False, tvinga=""):
    """SF Bokhandelns lista skriver ut hur många av varje vara som finns på nätet ("1") och i var och en av de fyra butikerna.
    Har butiken "hus" läses hyllorna: en rad per vara och butik."""
    data, ut = "".join(json.loads(f'"{m}"') for m in re.findall(r'self\.__next_f\.push\(\[1,"(.*?)"\]\)</script>', text, re.S)), {}
    lankar = {m[1]: m[0] for m in re.findall(r'href="(/sv/spel/samlarkortspel-tcg-ccg/(?:[^/"]+/)?(\d+)/[^"?#]+)"', text)}
    bilder = {m[1]: urllib.parse.unquote(m[0]) for m in re.findall(r'url=(https%3A%2F%2Fstscifibokhandeln[^"&]+%2F(\d+)\.\w+)', text)}
    for m in re.finditer(r'\{"displayName":"(?:[^"\\]|\\.)*","slug"', data):
        try:
            p, _ = json.JSONDecoder().raw_decode(data[m.start():])
        except ValueError:
            continue
        nr, namn = p.get("skuCode"), p["displayName"].strip()
        if nr not in lankar or "warehouseInventories" not in p:
            continue
        g = spel.vilket(namn) or (tvinga if not spel._ANNAT.search(namn) else "")
        if andra and (not g or not spel.duger(namn)) or not andra and not re.search("pok[eé]mon", namn, re.I):
            continue
        pr = p.get("price") or {}
        if pr.get("currency") != "SEK":
            raise Fel(f"priset är i {pr.get('currency')}, inte kronor")
        antal, saljs = {w["warehouseCode"]: w.get("quantity") or 0 for w in p["warehouseInventories"] or []}, not p.get("isUpcoming") and not SLUT.search(namn)
        rad = {"namn": namn, "bild": bilder.get(nr, ""), "pris": kronor(pr["bestPriceInclVat"]) if pr.get("bestPriceInclVat") else "", "lager": antal.get("1", 0) > 0 and saljs,
               "url": "https://www.sfbok.se" + lankar[nr], **({"spel": g} if andra else {})}
        if not b.get("hus"):
            ut["/" + nr] = rad
        for lada, hus in b.get("hus", {}).items():
            ut[f"/{nr}|{hus}"] = {**rad, "hus": hus, "stad": hus.split()[0], "lager": antal.get(lada, 0) > 0 and saljs, "fa": antal.get(lada, 0) <= 2}
    return ut


def rad_shopify(p, rot):
    finns = [v for v in p["variants"] if v.get("available")]
    val = min(finns or p["variants"], key=lambda v: float(v.get("price") or 0), default={})
    pris = val.get("price")
    return {**({"vid": val["id"]} if val.get("id") else {}),  # varans nummer, så att korgen kan fylla butikens egen varukorg
            "namn": p["title"], "bild": next((i["src"] for i in p.get("images") or [] if i.get("src", "").startswith("https://")), ""), "pris": kronor(float(pris)) if pris and float(pris) else "",
            "lager": bool(finns) and not SLUT.search(p["title"]),  # förköp räknas inte som i lager
            "kop": bool(finns), **({"fb": t} if (t := forbok.tecken(p["title"], " ".join(p["tags"]) if isinstance(p.get("tags"), list) else p.get("tags") or "", p.get("body_html") or "")) else {}),
            "url": f"{rot}/products/{p['handle']}"}


def andra_shopify(text, b, tvinga=""):
    """Varorna från de andra kortspelen på samma sida. Butiken är redan läst, så det kostar inga extra besök."""
    rot, ut = "https://" + urllib.parse.urlsplit(b["url"]).netloc, {}
    for p in json.loads(text)["products"]:
        taggar = p.get("tags") or []
        g = spel.vilket(p["title"], "|".join([p.get("vendor") or "", p.get("product_type") or "", *(taggar if isinstance(taggar, list) else taggar.split(","))]))
        g = g or spel.reserv(p["title"], tvinga)
        if g and spel.duger(p["title"]):
            ut["/products/" + p["handle"]] = {**rad_shopify(p, rot), "spel": g}
    return ut


def per_varuhus(b, varor, hamta, vila):
    """Åhléns skriver lagret för varje varuhus på varans egen sida. Ger en rad per vara och varuhus."""
    ut = {}
    for k, v in varor.items():
        sida = hamta(v["url"])
        text, kr = BeautifulSoup(sida, "html.parser").get_text(" ", strip=True), fakta(sida)[0]
        v = {**v, "pris": kronor(kr) if kr else "" if v.get("flera") else v["pris"], "flera": False}
        for hus, lager in VARUHUS.findall(text):
            hus = hus.split(" Åhléns ")[0]  # namnet står ibland två gånger på sidan
            ut[f"{k}|{hus}"] = {**v, "hus": hus, "stad": hus.split()[0], "lager": not lager.lower().startswith("slut"), "fa": lager.lower().startswith("få")}
        time.sleep(vila)
    if varor and not ut:
        runt = text.find("Åhléns ")
        raise Fel(f"hittade inget lager per varuhus ({len(text)} tecken, {text.count('i lager')} 'i lager': {text[max(runt, 0):][:200]!r})")
    return ut


def oppettider(hamta):
    """Dagens öppettider för varje varuhus, från Åhléns egen lista: {"Göteborg Kungsgatan": "10:00-17:00"} eller "stängt"."""
    text = BeautifulSoup(hamta("https://www.ahlens.se/varuhus"), "html.parser").get_text(" ", strip=True)
    ut = {}
    for hus, tid in re.findall(r"Åhléns ([A-ZÅÄÖ][^|]{2,45}?) Åhléns \1 (Öppet idag: ?\d\d:\d\d ?- ?\d\d:\d\d|Stängt[^A-ZÅÄÖ]{0,20}) Adress", text):
        ut[hus] = "stängt" if tid.startswith("Stängt") else re.sub(r"[^\d:-]", "", tid.split(":", 1)[1])
    return ut


def varor_nyheter(text, b):
    """Butiker som inte visar lagret men skriver när korten kommit in, som Gekås. Ett inlägg blir en rad, i två veckor."""
    ut = {}
    for i in re.findall(r"<item>(.*?)</item>", text, re.S):
        falt = lambda t: re.sub(r"<[^>]+>", " ", tecken.unescape(re.sub(r"<!\[CDATA\[(.*?)\]\]>", r"\1", (re.findall(rf"<{t}>(.*?)</{t}>", i, re.S) or [""])[0], flags=re.S))).strip()
        try:
            ny = time.time() - parsedate_to_datetime(falt("pubDate")).timestamp() < 14 * 86400
        except (TypeError, ValueError):
            continue
        if ny and (re.search(r"pok[eé]mon|samlarkort", falt("title"), re.I) or re.search(r"pok[eé]mon-?kort|samlarkort|booster", falt("description"), re.I)):
            ut[falt("link")] = {"namn": falt("title"), "bild": "", "pris": "", "lager": True, "url": falt("link")}
    if "<rss" not in text:
        raise Fel("hittade inget flöde")
    return ut


LEKIA = "query GetStoresWithQuantity($articleNumber: String!, $quantity: Decimal!) { storesWithQuantity(articleNumber: $articleNumber, quantity: $quantity) { inStockQuantity storeName } }"


def varor_lekiahus(text, b, hamta, vila=1.5):
    """Lekia skriver på kortsidan i hur många butiker varje vara finns. Finns den i någon frågar vi vilka, och hur många."""
    ut, text = {}, tecken.unescape(re.sub(r'\\u([0-9a-f]{4})', lambda m: chr(int(m[1], 16)), text.replace('\\"', '"')))
    bitar = text.split('"__typename":"LekiaProductProduct"')
    if len(bitar) < 2:
        raise Fel(f"hittade inga varor hos Lekia, sidan kan ha gjorts om ({len(text)} tecken)")
    for bit in bitar[:-1]:
        bit = bit[bit.rfind('"articleNumber":"'):]
        falt = lambda m: (re.findall(m, bit) or [""])[0]
        nr, namn, url = falt(r'"articleNumber":"([^"]+)"'), falt(r'"name":"([^"]+)"'), falt(r'"url":"(/leksaker/[^"]+)"')
        if not (nr and url) or not re.search(b.get("bara", "."), namn, re.I) or not MED.search(namn) or UTAN.search(namn) or SLUT.search(namn):
            continue
        # Kampanjpriset står för sig, och är tomt när det inte finns något.
        kr, bild = tal(falt(r'"discountPriceIncludingVat":(\d[\d.]*)') or falt(r'"unitPriceIncludingVat":(\d[\d.]*)')), falt(r'"url":"(/storage/[^"]+)"')
        antal = {}
        if int(falt(r'"availableInStoresCount":(\d+)') or 0):
            time.sleep(vila)
            svar = json.loads(hamta("https://www.lekia.se/storefront.graphql", data=json.dumps({"operationName": "GetStoresWithQuantity", "variables": {"articleNumber": nr, "quantity": 1}, "query": LEKIA}).encode(),
                                    huvud={"Content-Type": "application/json", "x-litium-storefront-context-url": "https://www.lekia.se" + url}))
            antal = {x["storeName"]: x["inStockQuantity"] or 0 for x in svar["data"]["storesWithQuantity"]}
            if not antal:
                raise Fel("Lekia svarade inte med några butiker")
        for butik, (hus, stad, *grann) in b["hus"].items():
            n = antal.get(butik, 0)
            ut[f"{url}|{hus}"] = {"namn": namn, "bild": "https://www.lekia.se" + bild if bild else "", "pris": kronor(kr) if kr else "", "url": "https://www.lekia.se" + url,
                                  "hus": hus, "stad": stad, "grann": grann, "lager": n > 0, "fa": n <= 2}
    return ut


def oppettider_webhallen(b, hamta, dag):
    """Dagens tider för Webhallens butiker, med helgdagarna som butiken själv lagt in."""
    ut = {}
    for h in json.loads(hamta("https://www.webhallen.com/api/store/se"))["stores"]:
        if str(h["id"]) not in b["hus"]:
            continue
        t = next((o for o in h.get("abnormalOpenHours") or [] if o["date"] == f"{dag:%Y-%m-%d}"), None) or next(
            (o for o in h["regularOpenHours"] if o["fromWeekday"] <= dag.isoweekday() <= (o["toWeekday"] or o["fromWeekday"])), None)
        if t:
            ut[b["hus"][str(h["id"])]] = f"{t['opening'][:5]}-{t['closing'][:5]}" if t["opening"] and t["closing"] else "stängt"
    if not ut:
        raise Fel("hittade inga öppettider")
    return ut


def skanna(b, hamta=hamta, vila=1.5, andra=None):
    """Alla sidor hos en butik. Går en sida fel avbryts butiken, hellre inget larm än ett falskt. Butiker som ber oss sakta ner har en egen vila.
    I andra samlas varorna från andra kortspel, när hela butiken läses. Har butiken "spel" är det bara de andra spelen som läses."""
    alla, klar, text, sedda = {}, "", "", set()
    for kol, adress, sida in ((k, b["url"].replace("{kol}", k), s) for k in b.get("kollektioner", [""]) for s in range(1, b["sidor"] + 1)):
        if adress == klar:
            continue
        try:
            text = (MAPP / adress).read_text("utf-8") if b["typ"] == "flode" else hamta(adress.replace("{sida}", str(sida)))
        except urllib.error.HTTPError as e:
            if e.code in (400, 404) and (sida > 1 or b.get("spel")):  # förbi sista sidan, eller en hylla som butiken tagit bort
                klar = adress
                continue
            raise
        if b["typ"] == "shopify":
            tomt = not json.loads(text)["products"]
            if b.get("spel"):
                nya = andra_shopify(text, b, b["kollektioner"][kol])
            else:
                nya = varor_shopify(text, b)
            if andra is not None:
                andra.update(andra_shopify(text, b))
        elif b["typ"] == "woo":
            tomt = not json.loads(text)
            nya = varor_woo(text, b, True, b["kollektioner"][kol]) if b.get("spel") else varor_woo(text, b)
            if andra is not None:
                andra.update(varor_woo(text, b, True))
        elif b["typ"] == "flode":
            tomt, nya = False, varor_flode(text, b)
            if andra is not None:
                andra.update(varor_flode(text, b, True))
        elif b["typ"] == "nerdnest":
            tomt, nya = False, varor_nerdnest(text, b, hamta)
        elif b["typ"] == "nyheter":
            return varor_nyheter(text, b)
        elif b["typ"] == "lekiahus":
            tomt, nya = False, varor_lekiahus(text, b, hamta, vila)
        elif b["typ"].startswith("sf"):
            tomt = '"warehouseInventories' not in text.replace("\\", "")
            nya = varor_sf(text, b, bool(b.get("spel")), b["kollektioner"][kol] if b.get("spel") else "")
        elif b["typ"].startswith("webhallen"):
            tomt = not json.loads(text).get("products")
            nya = varor_webhallen(text, b, bool(b.get("spel")), b["kollektioner"][kol] if b.get("spel") else "")
        elif b.get("spel"):
            hyllan = varor_html(text, b)
            tomt = not set(hyllan) - sedda  # en sida med bara tillbehör är inte den sista
            if len(hyllan) < b.get("full", 0):
                klar = adress  # sidan var inte full, alltså den sista
            sedda |= set(hyllan)
            nya = {}
            for k, v in hyllan.items():
                g = spel.vilket(v["namn"], f"|{urllib.parse.unquote(kol)}|") or spel.reserv(v["namn"], b["kollektioner"][kol])
                if g and spel.duger(v["namn"]):
                    nya[k] = {**v, "spel": g}
        else:
            nya = varor_html(text, b)
            tomt = not set(nya) - set(alla)
        if tomt:
            klar = adress
            continue
        alla.update(nya)
        if b["typ"] in ("shopify", "woo") and len(json.loads(text)["products"] if b["typ"] == "shopify" else json.loads(text)) < (200 if b["typ"] == "shopify" else 80):
            klar = adress  # sidan var inte full, alltså den sista
        time.sleep(b.get("vila", vila))
    if b["typ"] in ("shopify", "woo"):
        krav_kronor(b, alla, hamta)
    if not alla and (b["typ"] == "lekiahus" or b.get("kan_vara_tom")):
        return {}  # inga kort i någon butik just nu
    if not alla:
        exempel = sorted({m for m in re.findall(r'href="(/[^"?#]{8,90})', text) if re.search("pok|prod|boost", m, re.I)})[:6]
        titel = (re.findall(r"<title[^>]*>([^<]{0,80})", text) or ["?"])[0].strip()
        raise Fel(f"hittade inga varor, sidan kan ha gjorts om ({len(text)} tecken, rubrik: {titel}, länkar: {exempel})")
    if b["id"] not in VALJER_SJALV:
        for d in (alla, andra or {}):
            for k in [k for k, v in d.items() if LIVE.search(v["url"])]:
                del d[k]
    if b.get("spel"):
        return alla
    # Pokémon behöver inte stå framför varje namn när hela appen handlar om det.
    for v in [*alla.values()] * 2:  # vissa skriver det två gånger
        v["namn"] = re.sub(r"^(?!pok[eé]mon (center|day|go)\b)pok[eé]?(mon)?\b( tcg)?\s*[-:,–]?\s*|,\s*från pok[eé]mon\.?$", "", v["namn"], flags=re.I).strip() or v["namn"]
    kort = {k: v for k, v in alla.items() if MED.search(v["namn"]) and not UTAN.search(v["namn"]) and not spel.vilket(v["namn"])}
    return per_varuhus(b, kort, hamta, vila) if b["typ"] == "ahlens" else kort


def jamfor(gammalt, varor, nu, lita=False):
    """Returnerar (nytt läge, varor att larma om). gammalt är None första gången."""
    # Hos dem som kan ha helt tomma hyllor är ett tomt läge också ett läge, annars skulle första kortet aldrig larma.
    forsta, lage = gammalt is None if lita else not gammalt, dict(gammalt or {})
    synliga = sum(1 for p in lage.values() if not p["borta"])
    if synliga >= 6 and len(varor) < synliga / 2 and not lita:
        raise Fel(f"bara {len(varor)} varor mot {synliga} förra gången, hoppar över")
    larm = []
    for k, v in varor.items():
        if v["lager"] is None:
            # Vi vet inte om den finns. När svaret väl kommer är det ingen påfyllning, så det får inte larma.
            lage[k] = {**lage.get(k, {"lager": None, "larmat": 0}), "borta": 0}
            continue
        p = lage.get(k, {"lager": False, "larmat": 0, "borta": 0})
        larmat = p["larmat"]
        if v["lager"] and p["lager"] is False and not forsta and nu - larmat >= PAUS:
            larm.append(v)
            larmat = nu
        lage[k] = {"lager": v["lager"], "larmat": larmat, "borta": 0}
    for k in set(lage) - set(varor):
        p = lage[k]
        borta = min(p["borta"] + 1, BORTA)
        lage[k] = {**p, "borta": borta, "lager": False if borta >= BORTA else p["lager"]}
    return lage, larm


def husnamn(hus):
    """Butikens namn på raden "Göteborg Nordstan (Lekia)". Det inom parentes gör bara att två kedjor aldrig får samma namn."""
    return re.sub(r" \([^)]*\)", "", hus)


def gor_larm(b, varor, nu):
    """Ett larm per butik, eller ett per stad när butiken har lager i varje varuhus."""
    if b["typ"] not in HUS:
        return [ett_larm(b, varor, nu)]
    if b["typ"] != "ahlens":  # en enda låda som kommit tillbaka är ingen påfyllning
        varor = [v for v in varor if not v["fa"]]
    ut = []
    for stad in sorted({v["stad"] for v in varor}):
        har, unika = [v for v in varor if v["stad"] == stad], {}
        for v in har:
            unika.setdefault(v["url"], v)
        hus = ", ".join(sorted({v["hus"] for v in har}))
        ut.append({**ett_larm({**b, "stader": sorted({stad, *(g for v in har for g in v.get("grann", []))}, key=lambda s: s != stad), "plats": f"{'I varuhuset' if b['typ'] == 'ahlens' else 'I butiken'}: {husnamn(hus)}"}, list(unika.values()), nu), "id": f"{b['id']}-{stad}-{int(nu)}"})
    return ut


def ett_larm(b, varor, nu):
    vad = {"lista": "har lagt upp nytt", "nyheter": "skriver om samlarkort"}.get(b["typ"], "har fyllt på")
    mall = b.get("annons", "")
    lank = lambda u: mall.replace("{url}", urllib.parse.quote(u, safe="")) if mall else u
    return {"id": f"{b['id']}-{int(nu)}", "tid": int(nu * 1000), "butik": b["namn"], "rubrik": f"{b['namn']} {vad}", "plats": b["plats"], "stader": b["stader"], "nat": b["nat"],
            "annons": bool(mall), "varor": [{**({"spel": v["spel"]} if v.get("spel") else {}), "namn": spel.kortnamn(v["spel"], v["namn"]) if v.get("spel") else v["namn"], "typ": spel.typ(v["namn"]) if v.get("spel") else typ(v["namn"]), "bild": v.get("bild", "") if b.get("bilder", True) else "",
                       "pris": v["pris"], "url": lank(v["url"])} for v in varor[:25]]}


def felmarkt(v):
    """En hel booster box för under 150 kr är ett enda paket som butiken gett fel namn. Den visas inte, för den skulle se ut som ett fynd."""
    return 0 < tal(v["pris"]) < 150 and (spel.typ(v["namn"]) if v.get("spel") else typ(v["namn"])) == "display"


def i_lager(b, varor):
    """Butikens varor som går att köpa nu. Varuhusens rader slås ihop till en per vara, med städerna där den finns."""
    ut = {}
    for v in varor.values():
        if v["lager"] is not True or felmarkt(v):
            continue
        rad = ut.setdefault(v["url"], {**ett_larm(b, [v], 0)["varor"][0], "kr": tal(v["pris"]),
                                       "butik": b["namn"], "stader": list(b["stader"]), "nat": b["nat"], "annons": bool(b.get("annons")), **({"vid": v["vid"]} if v.get("vid") and "/products/" in v["url"] else {})})
        for stad in (v["stad"], *v.get("grann", [])) if v.get("stad") else ():
            if stad not in rad["stader"]:
                rad["stader"].append(stad)
        if v.get("hus"):  # 1 = få kvar, 2 = i lager
            rad.setdefault("hus", {})[v["hus"]] = 1 if v.get("fa") else 2
    return list(ut.values())


def las_spelhyllor(butiker, priser, vila, hamta=hamta, sist={}):
    """Butikerna i spelbutiker.json, de som har andra kortspel på egna hyllor. Körs samtidigt som Pokémonrundan."""
    fil = Path(__file__).with_name("spelbutiker.json")
    egna = [{**butiker[x["id"]], **x, "spel": True} for x in (json.loads(fil.read_text("utf-8")) if fil.exists() else []) if x["id"] in butiker]

    def prova(b):
        id = b["id"] + "~spel"
        try:
            if b["id"] in vila or id in vila:
                raise Fel("får vara i fred en stund, den bad oss vänta")
            vilar(b, sist.get(b["id"], 0))
            varor = skanna(b, delad(b, hamta))
            if b["typ"] == "html":
                priser[id] = redda_priser(varor, priser.get(id, {}), hamta, time.time(), timmar=b.get("koll", 24), lita=True, tyst=bool(b.get("tyst")))
            return varor
        except Exception as e:
            if getattr(e, "code", 0) in (403, 429):
                vila[id] = int(time.time()) + getattr(e, "vila", 3600)
            return e
    with ThreadPoolExecutor(max(1, len(egna))) as p:
        return [*zip(egna, p.map(prova, egna))]


def andra_spel(mapp, las, lager, butiker, svar, hamta=hamta, bok=None):
    """One Piece, Weiss Schwarz och de andra. Eget läge och egna filer, spellarm.json och spelvaror.json, så att
    äldre appar inte ser dem. svar är [(butik, varor eller fel)]. Returnerar det nya läget."""
    ut, hylla = las("spellarm.json", {"larm": []}), las("spelvaror.json", [])
    hylla = [v for v in hylla if v.get("spel") not in spel.sport.NAMN or spel.sport.duger(v["namn"])]  # det som filtren numera sorterar bort ska inte ligga kvar
    KODEN = KOD + Path(spel.__file__).read_bytes().replace(b"\r\n", b"\n")
    ok, svarade = 0, ut.get("svarade", {})
    for b, varor in svar:
        nu, id = time.time(), b["id"] + "~spel"
        try:
            if isinstance(varor, Vilar):
                continue
            if isinstance(varor, Exception):
                raise varor
            laser = {k: v for k, v in b.items() if k not in ("annons", "namn", "plats", "stader", "nat", "hem", "bilder", "rabatt", "minuter", "vila")}
            nyckel = id + "@" + hashlib.sha1(json.dumps(laser, sort_keys=True).encode() + KODEN).hexdigest()[:6]
            if bok and b["typ"] not in HUS:
                bok.dela(b, varor)
            ny, larm = jamfor(lager.get(nyckel), varor, nu)
        except Exception as e:
            print(f"::warning::{b['namn']}, andra spel: {e}")
            continue
        lager = {k: v for k, v in lager.items() if k.split("@")[0] != id} | {nyckel: ny}
        saker = larm if b["typ"] in HUS else bekrafta(b, larm, hamta) if larm else []
        for k, v in varor.items():
            if v in larm and v["url"] not in {s["url"] for s in saker}:
                v["lager"] = ny[k]["lager"] = False
                ny[k]["larmat"] = 0
        ok, svarade[b["id"]] = ok + 1, int(nu)
        hylla = [v for v in hylla if v["butik"] != b["namn"]] + i_lager(b, varor)
        for g in sorted({v["spel"] for v in saker}):
            for l in gor_larm(b, [v for v in saker if v["spel"] == g], nu):
                ut["larm"].insert(0, {**l, "id": l["id"].replace(b["id"], f"{b['id']}-{g}", 1), "spel": g, "rubrik": f"{b['namn']} har fyllt på {spel.NAMN[g]}"})
        print(f"{b['namn']}, andra spel: {len(varor)} varor, {sum(v['lager'] is True for v in varor.values())} i lager, {len(saker)} larm")
    # En butik som inte svarat på en timme visas inte längre.
    namn = {butiker[id]["namn"] for id, t in svarade.items() if id in butiker and time.time() - t < gammalt(butiker[id])}
    hylla = [v for v in hylla if v["butik"] in namn]
    grupper = {}
    for v in [*hylla, *(v for l in ut["larm"] for v in l["varor"])]:
        v["set"], v["sprak"], v["nyckel"] = spel.tolka(v["spel"], v["namn"])
    for v in hylla:
        v.pop("jfr", None)
        if v["nyckel"] and v.get("kr"):
            grupper.setdefault(v["nyckel"], []).append(v)
    for g in grupper.values():
        sortera.jamforbara(g)
    ut.update(larm=ut["larm"][:SPARA], svarade=svarade)
    if ok:
        ut["kollat"] = int(time.time() * 1000)
    for f, d in (("spellarm.json", ut), ("spelvaror.json", hylla)):
        (mapp / f).write_text(json.dumps(d, ensure_ascii=False, separators=(",", ":")), "utf-8")
    return lager


def main(mapp):
    global MAPP
    MAPP = mapp = Path(mapp)
    mapp.mkdir(parents=True, exist_ok=True)
    las = lambda f, tomt: json.loads((mapp / f).read_text("utf-8")) if (mapp / f).exists() else tomt
    lager, ut, hylla = las("lager.json", {}), las("larm.json", {"larm": []}), las("varor.json", [])
    butiker, ok = json.loads(Path(__file__).with_name("butiker.json").read_text("utf-8")), 0
    butiker = [b for b in butiker if b["typ"] != "flode" or (mapp / b["url"]).exists()]  # listan är inte inkopplad än
    forr = {s["namn"]: s for s in ut.get("butiker", [])}
    hylla = [v for v in hylla if v["butik"] in {b["namn"] for b in butiker}]  # butiker som tagits bort ska inte ligga kvar
    # Rensar larm som visat sig fel, och sådant som filtren numera sorterar bort.
    for l in ut["larm"]:
        l["varor"] = [v for v in l["varor"] if not UTAN.search(v["namn"])]
    kvar = {b["namn"] for b in butiker} | {"Packtown"}  # larm från butiker som tagits bort försvinner också
    ut["larm"] = [l for l in ut["larm"] if l["varor"] and l["id"] not in FALSKA and (l.get("forbok") or l.get("butik", "Packtown") in kvar)]
    ut["butiker"] = []
    priser = las("priser.json", {})
    vila = {k: t for k, t in las(VILFIL, {}).items() if t > time.time()}
    bok = forbok.Bok(las("forbokminne.json", {}))
    andra, alla = {}, {b["id"]: b for b in butiker}
    hyllor = ThreadPoolExecutor(1).submit(las_spelhyllor, alla, priser, vila, sist=las("spellarm.json", {}).get("svarade", {}))

    def prova(b):
        try:
            if b["id"] in vila:
                raise Fel("får vara i fred en stund, den bad oss vänta")
            if b.get("bara_spel"):  # säljer inte Pokémon, hyllorna läses med de andra spelen
                return {}
            vilar(b, forr.get(b["namn"], {}).get("svarade", 0))
            hela = b["typ"] == "flode" or b["typ"] in ("shopify", "woo") and bool(b.get("bara")) and "/collections/" not in b["url"]
            sida = {} if hela else None
            varor = skanna(b, delad(b, hamta), andra=sida)
            if sida:
                andra[b["id"]] = sida
            if b["typ"] in ("html", "lista"):
                priser[b["id"]] = redda_priser(varor, priser.get(b["id"], {}), hamta, time.time(), timmar=b.get("koll", 24), lita=b["typ"] == "html", tyst=bool(b.get("tyst")))
            return varor
        except Exception as e:  # en trasig butik får inte stoppa de andra
            if getattr(e, "code", 0) in (403, 429):
                vila[b["id"]] = int(time.time()) + getattr(e, "vila", 3600)
            return e
    with ThreadPoolExecutor(len(butiker)) as p:  # olika butiker samtidigt, men en sida i taget hos var och en
        svar = list(p.map(prova, butiker))
    for b, varor in zip(butiker, svar):
        nu = time.time()
        status = {"namn": b["namn"], "plats": "Larmar när nya varor läggs upp" if b["typ"] == "lista" else "Visar inte lagret. Larmar när de skriver om kort" if b["typ"] == "nyheter" else b["plats"] or "Lagret i varje varuhus",
                  "stader": b["stader"] or forr.get(b["namn"], {}).get("stader", []), "nat": b["nat"], "url": b["hem"],
                  "lager": -1, "svarade": forr.get(b["namn"], {}).get("svarade", 0), "ok": False}
        if b.get("rabatt"):  # avtalad rabattkod, visas vid butikens varor på hemsidan och i appen
            status["rabatt"] = b["rabatt"]
        ut["butiker"].append(status)
        if isinstance(varor, Vilar):
            status.update({k: v for k, v in forr[b["namn"]].items() if k in ("lager", "ok")}, vilar=1)
            continue
        try:
            if isinstance(varor, Exception):
                raise varor
            # Ändras hur butiken läses börjar den om från noll, annars skulle allt gammalt larma som nytt.
            # Gäller både butikens inställningar och koden här, även filtren kan släppa fram gammalt.
            laser = {k: v for k, v in b.items() if k not in ("annons", "namn", "plats", "stader", "nat", "hem", "bilder", "rabatt", "minuter", "vila")}
            id = b["id"] + "@" + hashlib.sha1(json.dumps(laser, sort_keys=True).encode() + KOD).hexdigest()[:6]
            if b["typ"] not in (*HUS, "nyheter"):
                bok.dela(b, varor)  # det som inte släppts än är ingen lagervara
            ny, larm = jamfor(lager.get(id), varor, nu, b["typ"] in ("lekiahus", "nyheter") or bool(b.get("kan_vara_tom")))  # där försvinner många rader samtidigt
            lager = {k: v for k, v in lager.items() if k.split("@")[0] != b["id"]} | {id: ny}
        except Exception as e:
            print(f"::warning::{b['namn']}: {e}")
            if nu - status["svarade"] > gammalt(b):
                hylla = [v for v in hylla if v["butik"] != b["namn"]]
            continue
        if b["typ"] not in (*HUS, "nyheter"):
            saker = bekrafta(b, larm, hamta)
            for k, v in varor.items():  # det som inte gick att bekräfta räknas som slut och prövas igen nästa gång
                if v in larm and v["url"] not in {s["url"] for s in saker}:
                    v["lager"] = ny[k]["lager"] = False
                    ny[k]["larmat"] = 0
            larm = saker
        ok += 1
        # Svarar en butik inte ligger dess förra varor kvar, annars byts de ut.
        hylla = [v for v in hylla if v["butik"] != b["namn"]] + (i_lager(b, varor) if b["typ"] not in ("lista", "nyheter") else [])
        status.update(ok=True, svarade=int(nu), lager=-1 if b["typ"] in ("lista", "nyheter") else sum(v["lager"] is True for v in varor.values()))
        if b["typ"] in HUS:
            nara = lambda v: (v["stad"], *v.get("grann", []))
            stader = sorted({s for v in varor.values() for s in nara(v)} or {s for h in b.get("hus", {}).values() if isinstance(h, list) for s in h[1:]})
            status.update(stader=stader, lager=-1, lagerStad={s: len({v["url"] for v in varor.values() if s in nara(v) and v["lager"]}) for s in stader})
            # Öppettiderna hämtas var tredje timme på dagen. Nattetid kan butikens sida visa gårdagens.
            gamla, dag = forr.get(b["namn"], {}).get("oppet") or {}, datetime.now(ZoneInfo("Europe/Stockholm"))
            if gamla.get("dag") != f"{dag:%Y-%m-%d}" or nu - gamla.get("hamtat", 0) > 3 * 3600:
                try:
                    gamla = {"dag": f"{dag:%Y-%m-%d}", "hamtat": int(nu), "hus": oppettider(hamta) if b["typ"] == "ahlens" else oppettider_webhallen(b, hamta, dag) if b["typ"] == "webhallenhus" else {}} if dag.hour >= 5 else {}
                except Exception as e:
                    print(f"Öppettiderna gick inte att läsa: {e}")
                    gamla = gamla if gamla.get("dag") == f"{dag:%Y-%m-%d}" else {}
            status["oppet"] = gamla
        if larm:
            ut["larm"][:0] = gor_larm(b, larm, nu)
        print(f"{b['namn']}: {len(varor)} varor, {sum(v['lager'] is True for v in varor.values())} i lager, "
              f"{sum(v['lager'] is None for v in varor.values())} okända, {len(larm)} larm")
    ut["larm"] = ut["larm"][:SPARA]
    lager = andra_spel(mapp, las, lager, alla, hyllor.result() + [(alla[id], v) for id, v in andra.items()], bok=bok)
    antal = Counter(v["butik"] for v in las("spelvaror.json", []))
    for s in ut["butiker"]:  # siffran i butikslistan gäller alla kortspel, annars ser en Magicbutik tom ut
        if not s.pop("vilar", 0) and s["ok"] and s["lager"] >= 0:
            s["lager"] += antal[s["namn"]]
    sortera.marke(hylla)
    for l in ut["larm"]:
        for v in l["varor"]:
            v["set"], v["sprak"], v["nyckel"] = sortera.tolka(v["namn"])
    if ok:
        ut["kollat"] = int(time.time() * 1000)
    for f, d in (("lager.json", lager), ("larm.json", ut), ("varor.json", hylla), ("priser.json", priser), (VILFIL, vila)):
        (mapp / f).write_text(json.dumps(d, ensure_ascii=False, separators=(",", ":")), "utf-8")
    try:
        forbok.skriv(mapp, bok, butiker, hylla + las("spelvaror.json", []))
    except Exception as e:  # förbokningarna får inte stoppa lagret
        print(f"::warning::Förbokningarna: {type(e).__name__} {e}")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
