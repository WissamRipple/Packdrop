"""Jämför det appen visar med varje varas egen sida hos butiken. Kör: python tester/kontroll.py data/varor.json [antal per butik]"""
import json, random, sys, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parents[1] / "vakt"))
import forbok, vakt

def webhallen(v):
    """Webhallens sidor ritas i webbläsaren. Samma uppgifter finns i deras produktsvar: pris, nätlager och antal i varje butik."""
    p = json.loads(vakt.hamta("https://www.webhallen.com/api/product/" + v["url"].split("/product/")[1].split("-")[0]))["product"]
    nr = {h: n for b in json.loads((Path(vakt.__file__).with_name("butiker.json")).read_text("utf-8")) if b["typ"] == "webhallenhus" for n, h in b["hus"].items()}
    return float(p["price"]["price"]), all((p["stock"].get(nr[h]) or 0) > 0 for h in v["hus"]) if v.get("hus") else (p["stock"].get("web") or 0) > 0

def sf(v):
    """SF Bokhandelns sida har ett pris för nätet och ett för varje butik som har varan."""
    sida = json.loads(next(s.string for s in vakt.BeautifulSoup(vakt.hamta(v["url"]), "html.parser").find_all("script", type="application/ld+json") if '"offers"' in (s.string or "")))
    svar = {o.get("availableAtOrFrom", {}).get("@id", "#nätet").split("-")[-1]: o["availability"].endswith("/InStock") for p in sida["@graph"] for o in p.get("offers") or []}
    pris = next(float(o["price"]) for p in sida["@graph"] for o in p.get("offers") or [])
    rak = lambda h: h.split()[0].lower().translate(str.maketrans("åäö", "aao"))
    return pris, all(svar.get(rak(h)) for h in v["hus"]) if v.get("hus") else any(ja for h, ja in svar.items() if h.endswith("nätet"))

def butik(namn, varor):
    ut, ratt, fel, oklart = [], 0, 0, 0
    for v in varor:
        try:
            kr, finns = webhallen(v) if v["butik"].startswith("Webhallen") else sf(v) if v["butik"].startswith("SF Bok") else vakt.fakta(vakt.hamta(v["url"]))
            if kr is None: kr, finns = vakt.varans_sida(v, vakt.hamta)
        except Exception as e:
            ut.append(f"  OKLART {v['namn'][:60]}: {e}"); oklart += 1; continue
        prisfel = kr and abs(kr - vakt.tal(v["pris"])) >= 1
        lagerfel = finns is False and v["butik"] != "Åhléns"
        if prisfel or lagerfel:
            fel += 1; ut.append(f"  FEL {v['namn'][:60]}: appen {v['pris']}, sidan {kr} kr, i lager enligt sidan: {finns} {v['url']}")
        elif kr is None or not v["pris"]:
            oklart += 1; ut.append(f"  OKLART {v['namn'][:60]}: appen {v['pris'] or 'visar inget pris'}, sidan {kr}")
        else:
            ratt += 1
        time.sleep(1)
    return [f"{namn}: {ratt} rätt, {fel} fel, {oklart} oklara"] + ut

def dagen(v, sida):
    """Står en annan släppdag på varans sida än den vi visar? Bara exakta dagar jämförs."""
    from bs4 import BeautifulSoup
    s = BeautifulSoup(sida, "html.parser")
    for x in s(["script", "style", "nav", "header", "footer"]): x.decompose()
    d, t = forbok.datum_ur((s.find("main") or s).get_text(" ", strip=True)[:4000], sakert=True)
    return f"  DATUM {v['butik']} {v['namn'][:50]}: vi {v['datum'] or 'inget'}, sidan {d} {t} {v['url']}" if d and not t and d != v["datum"] else ""

data = json.loads(Path(sys.argv[1]).read_text("utf-8"))
if isinstance(data, dict):  # förbokningarna: pris och om de går att boka, sedan släppdagen
    data = [v for v in data["varor"] if v["boka"]]
    def dag(v):
        time.sleep(random.random() * 3)
        try: return dagen(v, vakt.hamta(v["url"]))
        except Exception as e: return f"  DATUM {v['butik']} {v['namn'][:50]}: {e}"
    with ThreadPoolExecutor(4) as p: print("\n".join(filter(None, p.map(dag, data))))
alla, n = data, int(sys.argv[2]) if len(sys.argv) > 2 else 12
grupper = {}
print(f"{sum(not v['pris'] for v in alla)} av {len(alla)} varor visas utan pris tills det är bekräftat")
for v in alla:
    if v["pris"]: grupper.setdefault(v["butik"], []).append(v)
random.shuffle(alla)
with ThreadPoolExecutor(12) as p:
    for rader in p.map(lambda g: butik(g[0], random.sample(g[1], min(n, len(g[1])))), grupper.items()): print("\n".join(rader))
