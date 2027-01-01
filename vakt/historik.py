"""Sparar prisernas och påfyllningarnas historik: python historik.py <data> <historik>

priser.json: {url: [namn, butik, spel, nyckel, [[dag, kr], ...]]}. En ny rad skrivs bara när priset ändrats. 0 betyder att varan inte går att köpa.
pafyllt.json: {id: [tid i millisekunder, butik, spel, plats, [varornas url]]}. Visar när på veckan och dygnet butikerna fyller på.
"""
import json, sys, time
from pathlib import Path


def lagg_priser(minne, varor, dag, svarade):
    """svarade är butikerna vi fick svar från. En butik som inte svarar har inte sålt slut."""
    nu = {v["url"]: v for v in varor if v.get("kr") and v.get("url")}
    for url, v in nu.items():
        r = minne.setdefault(url, [v["namn"], v["butik"], v.get("spel", "pokemon"), v.get("nyckel", ""), []])
        r[0], r[3] = v["namn"], v.get("nyckel", "")
        ny(r[4], dag, v["kr"])
    for url, r in minne.items():
        if url not in nu and r[1] in svarade:
            ny(r[4], dag, 0)
    return minne


def gallra(priser, pafyllt, dag, nu=None):
    """Utan gallring blir filerna till slut för stora för GitHub. Det som varit slut i ett år tas bort, och priser äldre än två år."""
    nu = nu or time.time()
    for url, r in list(priser.items()):
        while len(r[4]) > 1 and r[4][1][0] <= ar_sedan(dag, 2):  # den som gällde när tvåårsgränsen passerades får stå kvar
            r[4].pop(0)
        if r[4] and r[4][-1][1] == 0 and r[4][-1][0] < ar_sedan(dag, 1):
            del priser[url]
    for id, p in list(pafyllt.items()):
        if p[0] < (nu - 400 * 86400) * 1000:
            del pafyllt[id]


def ar_sedan(dag, n):
    return f"{int(dag[:4]) - n}{dag[4:]}"


def ny(rad, dag, kr):
    """Samma dag skrivs över med det senaste, så att varje dag har högst ett pris."""
    if rad and rad[-1][0] == dag:
        rad[-1][1] = kr
        if len(rad) > 1 and rad[-2][1] == kr:
            rad.pop()
    elif not rad or rad[-1][1] != kr:
        rad.append([dag, kr])


def lagg_pafyllt(minne, larm):
    for l in larm:
        if l["butik"] != "Packtown" and not l.get("forbok"):
            minne.setdefault(l["id"], [l["tid"], l["butik"], l.get("spel") or (l["varor"] or [{}])[0].get("spel", "pokemon"), l.get("plats", ""), [v.get("url", "") for v in l["varor"]]])
    return minne


def main(data, ut):
    las = lambda p, annars: json.loads(p.read_text("utf-8")) if p.exists() else annars
    data, ut, dag = Path(data), Path(ut), time.strftime("%Y-%m-%d", time.gmtime(time.time() + 3600))
    varor = las(data / "varor.json", []) + las(data / "spelvaror.json", [])
    assert len(varor) > 1000, "för få varor, något är fel med hämtningen"
    priser = lagg_priser(las(ut / "priser.json", {}), varor, dag, {v["butik"] for v in varor})
    pafyllt = lagg_pafyllt(las(ut / "pafyllt.json", {}), [l for f in ("larm.json", "spellarm.json") for l in las(data / f, {}).get("larm", [])])
    gallra(priser, pafyllt, dag)
    for f, d in (("priser.json", priser), ("pafyllt.json", pafyllt)):
        (ut / f).write_text("{\n" + ",\n".join(json.dumps(k, ensure_ascii=False) + ":" + json.dumps(v, ensure_ascii=False, separators=(",", ":")) for k, v in sorted(d.items())) + "\n}\n", "utf-8")
    print(f"{len(priser)} varor, {sum(len(r[4]) for r in priser.values())} prispunkter, {len(pafyllt)} påfyllningar")


if __name__ == "__main__":
    main(*sys.argv[1:3])
