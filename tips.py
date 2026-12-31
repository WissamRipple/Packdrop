"""Samlar jägarnas tips om kort i hyllan till tips.json och väcker telefonerna i närheten: python tips.py <mapp> [commit]

Utan commit läses tipsen ur databasen, gamla städas bort och tips.json skrivs. Med commit skickas väckningen för det som är nytt.
Reglerna i spana/firestore.rules bestämmer vad som får läsas och tas bort. Här behövs ingen inloggning till databasen.
"""
import json, math, sys, time, urllib.request
from datetime import datetime, timezone
from pathlib import Path

HAR = Path(__file__).parents[1]
PUSH = json.loads((HAR / "app/push.json").read_text("utf-8"))
ROT = f"projects/{PUSH['projekt']}/databases/(default)/documents"
FS = "https://firestore.googleapis.com/v1/"
LEVER = 6 * 3600     # så här länge visas ett tips (sekunder)
NARA = 25            # så långt från ortens mitt en butik får ligga för att orten ska väckas (km)
LANGT = {"wotig1": 80}  # Gekås i Ullared, dit åker folk från hela västkusten


def fraga(vad, kropp):
    q = urllib.request.Request(f"{FS}{ROT}:{vad}?key={PUSH['nyckel']}", json.dumps(kropp).encode(), {"Content-Type": "application/json"})
    return json.loads(urllib.request.urlopen(q, timeout=30).read())


def rfc(t):
    return datetime.fromtimestamp(t, timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def lista(samling, op, tid, antal):
    svar = fraga("runQuery", {"structuredQuery": {"from": [{"collectionId": samling}], "limit": antal, "orderBy": [{"field": {"fieldPath": "tid"}, "direction": "DESCENDING"}],
                                                  "where": {"fieldFilter": {"field": {"fieldPath": "tid"}, "op": op, "value": {"timestampValue": rfc(tid)}}}}})
    return [x["document"] for x in svar if "document" in x]


def rad(dok):
    """Ett dokument ur databasen, kort skrivet: b butik, s spel, l läge, v varor, t tid i millisekunder, h jägarens märke i just den butiken."""
    f, h = dok["fields"], dok["name"].rsplit("_", 1)[1]
    tid = datetime.fromisoformat(f["tid"]["timestampValue"].replace("Z", "+00:00")).timestamp()
    return {"b": f["butik"]["stringValue"], "s": f["spel"]["stringValue"], "l": f["lage"]["stringValue"],
            "v": [v["stringValue"] for v in f["varor"]["arrayValue"].get("values", [])], "t": int(tid * 1000), "h": h}


def butiker():
    s = (HAR / "app/src/main/assets/butiker.js").read_text("utf-8")
    rader = json.loads(s[s.index("HYLLBUTIKER=") + 12:s.rindex(";")]).split("\n")
    return {r[0]: (r[1], r[2], float(r[3]), float(r[4])) for r in (x.split("|") for x in rader)}


def km(a, b, c, d):
    return math.hypot(c - a, (d - b) * math.cos(math.radians((a + c) / 2))) * 111.2


def ihop(rader, hus, orter, nu):
    """Innehållet i tips.json. Tips om butiker vi inte känner till tas inte med."""
    rader = [r for r in rader if r["b"] in hus and nu * 1000 - r["t"] < LEVER * 1000]
    med = {}
    for b in {r["b"] for r in rader}:
        namn, adress, la, lo = hus[b]
        med[b] = {"n": namn, "a": adress, "o": sorted(o for o, (x, y) in orter.items() if km(la, lo, x, y) <= LANGT.get(b, NARA))}
    return {"kollat": int(nu * 1000), "tips": sorted(rader, key=lambda r: -r["t"]), "hus": med}


def finns(ut):
    """Butik och spel där det senaste tipset säger att det finns kort."""
    sista = {}
    for r in ut.get("tips", []):
        k = (r["b"], r["s"])
        if k not in sista or r["t"] > sista[k]["t"]:
            sista[k] = r
    return {k for k, r in sista.items() if r["l"] != "slut"}


def amnen(fore, ut):
    """Orterna som ska väckas, för det som inte fanns med förra gången."""
    import server
    return sorted({server.amne(o).replace("stad-", "tips-", 1) for b, s in finns(ut) - finns(fore) for o in ut["hus"][b]["o"]})


def stada(nu):
    gamla = [d["name"] for d in lista("tips", "LESS_THAN", nu - 24.1 * 3600, 100)] + [d["name"] for d in lista("jagare", "LESS_THAN", nu - 40.1 * 86400, 100)]
    if gamla:
        fraga("commit", {"writes": [{"delete": n} for n in gamla]})
    return len(gamla)


def main(mapp, sha=None):
    fil, forra = Path(mapp) / "tips.json", Path("/tmp/fore-tips.json")
    las = lambda f: json.loads(f.read_text("utf-8")) if f.exists() else {}
    if sha:
        a = amnen(las(forra), las(fil))
        if a:
            import notis, server
            server.vack_amnen(PUSH["projekt"], a, notis.nyckel(), {"tips": "1", "sha": sha})
        return print(f"Väckte {len(a)} orter")
    nu = time.time()
    forra.write_text(json.dumps(las(fil)), "utf-8")
    ut = ihop([rad(d) for d in lista("tips", "GREATER_THAN", nu - LEVER, 300)], butiker(), json.loads((HAR / "spana/orter.json").read_text("utf-8")), nu)
    fil.write_text(json.dumps(ut, ensure_ascii=False, separators=(",", ":")), "utf-8")
    print(f"{len(ut['tips'])} tips i {len(ut['hus'])} butiker")
    try:
        print(f"{stada(nu)} gamla rader städade")
    except Exception as e:  # städningen är inte viktig nog att stoppa tipsen
        print(f"::warning::Städningen gick inte: {e}")


if __name__ == "__main__":
    main(*sys.argv[1:3])
