"""Jämför det appen visar med varje varas egen sida hos butiken. Kör: python tester/kontroll.py data/varor.json [antal per butik]"""
import json, random, sys, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parents[1] / "vakt"))
import vakt

def butik(namn, varor):
    ut, ratt, fel, oklart = [], 0, 0, 0
    for v in varor:
        try:
            if "/products/" in v["url"] and "cdn.shopify" in v["bild"]:
                j = json.loads(vakt.hamta(v["url"] + ".js")); kr, finns = min(x["price"] for x in j["variants"] if x["available"] or not j["available"]) / 100, j["available"]
            else:
                kr, finns = vakt.fakta(vakt.hamta(v["url"]))
        except Exception as e:
            ut.append(f"  OKLART {v['namn'][:60]}: {e}"); oklart += 1; continue
        prisfel = kr and abs(kr - vakt.tal(v["pris"])) >= 1
        lagerfel = finns is False and v["butik"] != "Åhléns"
        if prisfel or lagerfel:
            fel += 1; ut.append(f"  FEL {v['namn'][:60]}: appen {v['pris']}, sidan {kr} kr, i lager enligt sidan: {finns} {v['url']}")
        elif kr is None:
            oklart += 1; ut.append(f"  OKLART {v['namn'][:60]}: sidan saknar uppgifter")
        else:
            ratt += 1
        time.sleep(1)
    return [f"{namn}: {ratt} rätt, {fel} fel, {oklart} oklara"] + ut

alla, n = json.loads(Path(sys.argv[1]).read_text("utf-8")), int(sys.argv[2]) if len(sys.argv) > 2 else 12
grupper = {}
for v in alla: grupper.setdefault(v["butik"], []).append(v)
random.shuffle(alla)
with ThreadPoolExecutor(12) as p:
    for rader in p.map(lambda g: butik(g[0], random.sample(g[1], min(n, len(g[1])))), grupper.items()): print("\n".join(rader))
