"""Vad har blivit billigare? python sankt.py <mapp med förra varor.json och spelvaror.json> <data>

Skriver sankt.json med prissänkningar som fortfarande gäller. Appen jämför själv med det pris man valt, så vad någon
väntar på lämnar aldrig telefonen. En sänkning räknas först när butiken visat det lägre priset två kollar i rad.
"""
import json, sys, time
from pathlib import Path

DYGN = 86400
ORIMLIGT = .3  # kostar varan plötsligt mindre än så av förra priset är det oftast fel i butiken


def ny_lista(fore, nu, minne, svarade, tid):
    """fore och nu är varorna i lager, svarade butikerna som gick att läsa den här gången. Returnerar det nya minnet."""
    forr = {v["url"]: v["kr"] for v in fore if v.get("kr")}
    har = {v["url"]: v for v in nu if v.get("kr")}
    vantar, sagt = minne.get("vantar", {}), {u: s for u, s in minne.get("sagt", {}).items() if tid - s[1] < 3 * DYGN}
    jfr = {v["nyckel"] for v in nu if v.get("jfr")}
    kvar, klara = {}, []
    for url, v in har.items():
        kr, p = v["kr"], vantar.get(url)
        if p and kr < p[0]:
            if v["butik"] in svarade and kr == p[1]:
                klara.append((v, p[0]))
            else:
                kvar[url] = [p[0], kr]
        elif not p and forr.get(url, 0) * ORIMLIGT <= kr <= forr.get(url, 0) * .99:
            kvar[url] = [forr[url], kr]
    sankt = []
    for v, innan in klara:
        # Ligger priset så långt från de andra butikernas att det inte jämförs är det nog en annan vara.
        if v.get("nyckel") in jfr and not v.get("jfr") or v["url"] in sagt and sagt[v["url"]][0] <= v["kr"]:
            continue
        sagt[v["url"]] = [v["kr"], int(tid)]
        nya = {w["url"] for w, _ in klara}
        # Billigast hos någon annan butik som skickar. Lika billigt räknas bara om det fanns redan förut.
        andra = [w["kr"] for w in nu if v.get("jfr") and w.get("jfr") and w["nyckel"] == v["nyckel"] and w.get("nat") and w["butik"] != v["butik"] and (w["url"] not in nya or w["kr"] < v["kr"])]
        rad = {k: v[k] for k in ("url", "butik", "stader", "nat", "annons", "spel", "namn", "typ", "bild", "set", "nyckel", "kr") if v.get(k) not in (None, "", False)}
        sankt.append({"tid": int(tid * 1000), **rad, "innan": innan, **({"lagst": min(andra)} if andra else {})})
    # Det som sålt slut, blivit dyrare eller är äldre än tre dygn är inget att larma om.
    gamla = [s for s in minne.get("sankt", []) if s["url"] in har and har[s["url"]]["kr"] <= s["kr"] and tid - s["tid"] / 1000 < 3 * DYGN and s["url"] not in {x["url"] for x in sankt}]
    return {"kollat": int(tid * 1000), "sankt": (sankt + gamla)[:400], "vantar": kvar, "sagt": sagt}


def main(fore, data):
    las = lambda p, annars: json.loads(p.read_text("utf-8")) if p.exists() else annars
    fore, data = Path(fore), Path(data)
    varor = lambda m: las(m / "varor.json", []) + las(m / "spelvaror.json", [])
    svarade = {b["namn"] for b in las(data / "larm.json", {}).get("butiker", []) if b.get("ok")}
    ut = ny_lista(varor(fore), varor(data), las(data / "sankt.json", {}), svarade, time.time())
    (data / "sankt.json").write_text(json.dumps(ut, ensure_ascii=False, separators=(",", ":")), "utf-8")
    print(f"Priser: {sum(s['tid'] == ut['kollat'] for s in ut['sankt'])} nya sänkningar, {len(ut['vantar'])} att bekräfta, {len(ut['sankt'])} gäller")


if __name__ == "__main__":
    main(*sys.argv[1:3])
