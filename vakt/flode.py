"""Varulistor som butiker själva lämnar ut till sina partners, i stället för att vakten läser deras sidor.

Leksaksaffären släpper inte in vår läsare på sidan men delar sin lista via Addrevenue, där de har godkänt Packtown.
Listans adress har en egen nyckel. Den ligger som hemlighet på GitHub (LEKSAK_FLODE) och får aldrig skrivas ut eller sparas här.
Bara samlarkorten sparas, bredvid vaktens andra filer. Listan är stor och läses högst en gång i halvtimmen. Utan hemligheten händer ingenting och butiken visas inte.

Kör: python vakt/flode.py <mapp>
"""
import hashlib, json, os, re, sys, time, urllib.parse, urllib.request
from pathlib import Path

import spel, tillbehor, vakt

LISTOR = {"leksaksaffaren": {"hemlig": "LEKSAK_FLODE", "nr": "987009", "sida": "leksaksaffaren.com", "slut": r"\s+-\s+Leksaksaffären\s*$",
                             "hyllor": r"^/[^/]*(samlarkort|pokemon-?box|pokemon-?booster)[^/]*/",
                             "tillbehor": r"^/[^/]*(samlarkort|pokemon|tcg|protection|p(ae|a)rm)[^/]*/"}}  # pysslet "Decoden Magic" är inget kortspel
KOD = hashlib.sha1(b"".join(Path(m).read_bytes() for m in (__file__, spel.__file__, tillbehor.__file__))).hexdigest()[:8]  # ändras filtren läses listan om direkt


def adress(hemlig, nr):
    """Kollar att det är rätt lista och väljer formatet vi läser. Adressen själv får aldrig synas i ett fel."""
    d = urllib.parse.urlsplit(hemlig.strip())
    q = dict(urllib.parse.parse_qsl(d.query))
    if (d.scheme, d.netloc, d.path) != ("https", "addrevenue.io", "/productfeed") or q.get("a") != nr or not q.get("k"):
        raise vakt.Fel("hemligheten är inte adressen till butikens varulista")
    return "https://addrevenue.io/productfeed?" + urllib.parse.urlencode({**q, "f": "json"})


def kort(rader, lista):
    """Samlarkorten ur butikens hela sortiment, även de som är slut, så att vakten ser när de kommer tillbaka."""
    ut = []
    for p in rader:
        namn, marke = re.sub(lista["slut"], "", str(p.get("title") or "")).strip(), str(p.get("brand") or "").strip()
        if marke and namn.endswith(" - " + marke):
            namn = namn[:-len(marke) - 3]
        namn = re.sub(r"\s+", " ", re.sub(r"\bSamlarbilder\b|(?<=\bDisplay )36 ?st\b", "", re.sub(r"\s*\(max \d+ per [^)]*\)", "", namn, flags=re.I))).strip(" -")
        url, bild = str(p.get("original_link") or ""), str(p.get("image_link") or "")
        if urllib.parse.urlsplit(url).netloc.removeprefix("www.") != lista["sida"] or not url.startswith("https://") or str(p.get("hidden") or "0") != "0" or not re.search(lista["hyllor"], urllib.parse.urlsplit(url).path):
            continue
        pok = bool(re.search(r"pok[eé]mon", f"{namn} {marke}", re.I))
        g = "" if pok else spel.vilket(namn, marke)
        if not (pok and vakt.MED.search(namn) and not vakt.UTAN.search(namn) or g and spel.duger(namn)):
            continue
        if p.get("currency") != "SEK":
            raise vakt.Fel(f"priset är i {p.get('currency')}, inte kronor")
        pris, rea = float(p.get("price") or 0), float(p.get("sale_price") or 0)
        ut.append({"namn": namn, "spel": g, "kr": rea if 0 < rea < pris else pris, "lager": p.get("availability") == "in_stock", "url": url, "bild": bild if bild.startswith("https://") else ""})
    return ut


def skydd(rader, lista):
    """Pärmar, toploaders och annat ur samma lista. Bara det som finns i lager, för vakt/tillbehor.py."""
    ut = []
    for p in rader:
        url, marke = str(p.get("original_link") or ""), str(p.get("brand") or "").strip()
        if p.get("availability") != "in_stock" or not url.startswith(f"https://{lista['sida']}/") or str(p.get("hidden") or "0") != "0" or not re.search(lista["tillbehor"], urllib.parse.urlsplit(url).path):
            continue
        namn = re.sub(lista["slut"], "", str(p.get("title") or "")).strip()
        namn = namn[:-len(marke) - 3] if marke and namn.endswith(" - " + marke) else namn
        s, pris, rea = tillbehor.sort(namn), float(p.get("price") or 0), float(p.get("sale_price") or 0)
        if s and pris and p.get("currency") == "SEK":
            ut.append({"sort": s, "namn": namn, "kr": rea if 0 < rea < pris else pris, "url": url, "bild": str(p.get("image_link") or ""), "nr": tillbehor.kod(p.get("mpn") or p.get("sku"))})
    return ut


def main(mapp):
    mapp, fel = Path(mapp), 0
    mapp.mkdir(parents=True, exist_ok=True)
    for id, lista in LISTOR.items():
        hemlig = os.environ.get(lista["hemlig"], "")
        if not hemlig:
            print(f"{id}: ingen adress inlagd än")
            continue
        fil = mapp / f"{id}.json"
        forr = json.loads(fil.read_text("utf-8")) if fil.exists() else {}
        if time.time() - forr.get("tid", 0) < 25 * 60 and forr.get("kod") == KOD:
            continue
        try:
            with urllib.request.urlopen(urllib.request.Request(adress(hemlig, lista["nr"]), headers={"User-Agent": vakt.BOT}), timeout=120) as s:
                rader = json.loads(s.read().decode("utf-8"))
            if not isinstance(rader, list) or len(rader) < max(100, forr.get("alla", 0) / 2):
                raise vakt.Fel(f"listan är inte hel, {len(rader)} varor mot {forr.get('alla', 0)} förut")
            varor, till = kort(rader, lista), skydd(rader, lista)
        except Exception as e:  # bara sorten, felet kan innehålla adressen
            print(f"::warning::{id}: {e if isinstance(e, vakt.Fel) else type(e).__name__} {getattr(e, 'code', '')}")
            fel = 1
            continue
        fil.write_text(json.dumps({"tid": int(time.time()), "alla": len(rader), "kod": KOD, "varor": varor, "tillbehor": till}, ensure_ascii=False, separators=(",", ":")), "utf-8")
        print(f"{id}: {len(rader)} varor i listan, {len(varor)} är samlarkort, {sum(v['lager'] for v in varor)} i lager, {len(till)} tillbehör")
    return fel


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
