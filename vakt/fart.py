"""Hur fort tar en påfyllning slut? python fart.py <förra läget> <data>

Vakten läser butikerna ungefär var tionde minut. När något fyllts på startar klockan, och när varan är borta två rundor i rad
skrivs tiden ner. Tiden är alltså ungefärlig. fart.json: {"oppna": {url: [start, butik, namn, nyckel, borta sedan]}, "slut": [[nyckel, url, butik, namn, minuter, när]]}
"""
import json, sys, time
from pathlib import Path

DYGN = 86400000


def rakna(minne, larm, varor, fore, svarat, nu):
    """larm: nya påfyllningar. varor och fore: det som går att köpa nu och förra rundan. svarat: butikerna vi fick svar från."""
    oppna, slut = dict(minne.get("oppna", {})), list(minne.get("slut", []))
    inne = {v["url"]: v for v in varor}
    antal = lambda l: {b: sum(v["butik"] == b for v in l) for b in {v["butik"] for v in l}}
    innan, efter = antal(fore), antal(varor)
    # Tappar en butik nästan allt på en gång är det något fel på läsningen, inte en rusning.
    trasig = {b for b, n in innan.items() if n >= 8 and efter.get(b, 0) < n * .6}
    stangda = {u: t for _, u, _, _, _, t in slut}
    for l in larm:
        if l["butik"] == "Packtown" or l.get("forbok") or nu - l["tid"] > 3 * DYGN:
            continue
        for v in l["varor"]:
            u = v.get("url")
            if u in inne and u not in oppna and l["tid"] > stangda.get(u, 0):
                oppna[u] = [l["tid"], l["butik"], v["namn"], v.get("nyckel", ""), 0]
    for u, r in list(oppna.items()):
        if u in inne:
            r[4] = 0
        elif r[1] not in svarat or r[1] in trasig:
            continue
        elif not r[4]:
            r[4] = nu
        else:
            slut.append([r[3], u, r[1], r[2], max(5, round((r[4] - r[0]) / 60000)), r[4]])
            del oppna[u]
    for u, r in list(oppna.items()):
        if nu - r[0] > 45 * DYGN:
            del oppna[u]
    return {"kollat": nu, "oppna": oppna, "slut": [x for x in slut if nu - x[5] < 90 * DYGN][-1500:]}


def main(fore, data):
    las = lambda p, annars: json.loads(p.read_text("utf-8")) if p.exists() else annars
    fore, data, nu = Path(fore), Path(data), int(time.time() * 1000)
    a, b = las(data / "larm.json", {}), las(data / "spellarm.json", {})
    alla = lambda d: las(d / "varor.json", []) + las(d / "spelvaror.json", [])
    namn = {x["id"]: x["namn"] for x in json.loads((Path(__file__).parent / "butiker.json").read_text("utf-8"))}
    # En butik måste ha svarat för alla sina hyllor, annars går det inte att säga att varan är borta.
    nyss = lambda t: nu / 1000 - t < 900
    svarat = {x["namn"] for x in a.get("butiker", []) if nyss(x.get("svarade", 0))} - {namn.get(i) for i, t in b.get("svarade", {}).items() if not nyss(t)}
    ut = rakna(las(data / "fart.json", {}), a.get("larm", []) + b.get("larm", []), alla(data), alla(fore), svarat, nu)
    (data / "fart.json").write_text(json.dumps(ut, ensure_ascii=False, separators=(",", ":")), "utf-8")
    print(f"Farten: {len(ut['oppna'])} påfyllningar ligger ute, {len(ut['slut'])} har tagit slut")


if __name__ == "__main__":
    main(*sys.argv[1:3])
