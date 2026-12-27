"""Kortautomaterna: var de står, och vad som ligger i dem just nu.

Platserna bor i automater.json och är kollade för hand mot ägarna. Två ägare, HIKU och Svenska TCG, visar innehållet i sina automater öppet på nätet.
Därifrån hämtas varor, priser och tider en gång i halvtimmen, och nya automater de sätter upp kommer med av sig själva. Körs: python automater.py <mapp>

Hellre inget innehåll än gammalt: svarar en ägare inte visas det senaste i högst tre timmar, sedan bara adressen.
"""
import html, json, re, sys, time, urllib.request
from pathlib import Path

HAR = Path(__file__).parent
BOT = "PacktownBot/1.0 (+https://packtown.se)"
HIKU, STCG = "https://admin.hiku.se/api/public/machines", "https://svenskatcg.se/hitta-automat"
FARSKT = 3 * 3600
TILLBEHOR = re.compile(r"sleeve|top ?loader|binder|pärm|fickor|skydd", re.I)  # plastfickor och liknande hamnar efter korten
DAGAR = "måndag tisdag onsdag torsdag fredag lördag söndag".split()
KORTA = "mån tis ons tors fre lör sön".split()


def hamta(url):
    with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": BOT, "Accept-Language": "sv"}), timeout=40) as r:
        return r.read().decode("utf-8", "replace")


def ren(s, n=90):
    return re.sub(r"\s+", " ", html.unescape(str(s or ""))).strip(" ,")[:n]


def nyckel(gata, ort):
    """Samma plats även när den ena skriver 'Källbäcksrydsgatan 2,' och den andra 'Källbäcksrydsgatan 2'."""
    return re.sub(r"[^a-zåäöé0-9]", "", ren(gata).lower()) + "|" + re.sub(r"[^a-zåäöé]", "", ren(ort).lower())


def tider(s):
    """'måndag 10–20 tisdag 10–20 ...' blir 'Mån–tis 10–20'. Saknas en dag, eller är något oklart, blir det tomt."""
    t = {d: m for d, m in re.findall(r"(\w+dag)\s+(\d{1,2}(?:[:.]\d\d)?\s*[–-]\s*\d{1,2}(?:[:.]\d\d)?|stängt)", ren(s, 400).lower())}
    if set(t) != set(DAGAR):
        return ""
    ut = []
    for i, d in enumerate(DAGAR):
        v = re.sub(r"\b0?(\d{1,2})[:.]00\b", r"\1", t[d].replace(" ", "").replace("-", "–"))
        if ut and ut[-1][2] == v:
            ut[-1][1] = i
        else:
            ut.append([i, i, v])
    s = ", ".join((KORTA[a] if a == b else KORTA[a] + "–" + KORTA[b]) + " " + v for a, b, v in ut)
    return "Alla dagar " + ut[0][2] if len(ut) == 1 else s[0].upper() + s[1:]


def vara(namn, kr, bild):
    try:
        kr = round(float(kr))
    except (TypeError, ValueError):
        return None
    namn = ren(namn)
    if not namn or not 5 <= kr <= 5000:
        return None
    return {"namn": namn, "kr": kr, "bild": bild if str(bild).startswith("https://") else ""}


def i_sverige(la, lo):
    return isinstance(la, (int, float)) and isinstance(lo, (int, float)) and 55 < la < 69.2 and 10.5 < lo < 24.3


def hiku(text):
    d, ut = json.loads(text), []
    for m in d["machines"]:
        if m.get("status") != "active" or not i_sverige(m.get("lat"), m.get("lon")) or not ren(m.get("street")):
            continue
        namn = ren(m["name"].split(" - ")[-1])
        ut.append({"id": "hiku-" + ren(m["slug"]), "namn": namn, "adress": ren(m["street"]), "postnr": ren(m.get("zip")), "ort": ren(m["city"]), "agare": "HIKU",
                   "lank": f"https://hiku.se/automater/{m['slug']}/" if re.fullmatch(r"[a-z0-9-]+", m.get("slug") or "") else "https://hiku.se/automater/", "la": m["lat"], "lo": m["lon"],
                   "tider": tider(m.get("hours")), "uppe": m.get("online") is not False,
                   "varor": [v for p in m.get("packs") or [] if p.get("inStock") is True and (v := vara(p.get("name"), p.get("price"), p.get("img")))]})
    return ut


def stcg(sida):
    ut = []
    for m in re.finditer(r'id:"([\w-]+)",externalId:"[^"]*",name:"([^"]+)",city:"([^"]+)",address:"([^"]+)",hours:"([^"]*)",prelaunch:(!0|!1),placement:"([^"]*)",lat:([\d.]+),lng:([\d.]+),online:(!0|!1)', sida):
        i, namn, ort, adr, tid, fore, var, la, lo, uppe = m.groups()
        if fore == "!0" or not i_sverige(float(la), float(lo)):
            continue
        pn = re.search(r"\b\d{3} \d\d\b", adr)
        t = re.sub(r"\b0?(\d{1,2}):00\b", r"\1", ren(tid)).replace(" · ", ", ")
        ut.append({"id": "stcg-" + i, "namn": ren(namn), "adress": ren(adr.split(",")[0]), "postnr": pn[0] if pn else "", "ort": ren(ort), "agare": "Svenska TCG", "lank": STCG, "la": float(la), "lo": float(lo),
                   "tider": t[:1] + t[1:].lower(), "var": ren(var), "uppe": uppe == "!0", "varor": []})
    # Sidan visar ett enda innehåll. Med fler automater vet vi inte vems det är, och då visas det inte.
    if len(ut) == 1:
        for r in sida.split('<div class="inventory-row')[1:]:
            r = r.split('<div class="inventory-row')[0]
            n, p, b = re.search(r"<h3>([^<]+)</h3>", r), re.search(r"<strong>\s*(\d+)(?:<!-- -->)?\s*kr", r), re.search(r'<img[^>]*src="([^"]+)"', r)
            if n and p and re.search(r'class="pill ok">\s*I lager', r) and (v := vara(n[1], p[1], html.unescape(b[1]) if b else "")):
                ut[0]["varor"].append(v)
    return ut


def ihop(platser, live, nu, forra):
    """Lägger innehållet på rätt adress. Nya adresser från ägarna läggs till, men bara om ingen redan står på samma ställe."""
    ut = [dict(p) for p in platser]
    vid = {nyckel(p["adress"], p["ort"]): p for p in ut}
    for a, lista in live.items():
        if lista is None:
            # Ägaren svarade inte. Det senaste får stå kvar en stund.
            for g in forra:
                if g["agare"] == a and nu - g.get("last", 0) < FARSKT:
                    p = next((p for p in ut if p["id"] == g["id"]), None)
                    if p is None:
                        ut.append(g)
                    else:
                        p.update({k: g[k] for k in ("varor", "last", "tider", "uppe") if k in g})
            continue
        for m in lista:
            p = vid.get(nyckel(m["adress"], m["ort"])) or next((p for p in ut if p["agare"] == a and abs(p["la"] - m["la"]) < .003 and abs(p["lo"] - m["lo"]) < .005), None)
            if p is None:
                p = {k: m[k] for k in ("id", "namn", "adress", "postnr", "ort", "agare", "lank", "la", "lo")} | {"lan": ""}
                ut.append(p)
            elif p["agare"] != a:
                continue
            p.pop("snart", None)
            p["last"], p["uppe"] = nu, m["uppe"]
            if m["tider"]:
                p["tider"] = m["tider"]
            if m.get("var"):
                p["var"] = m["var"]
            if m["varor"] and m["uppe"]:
                p["varor"] = sorted(m["varor"], key=lambda v: (bool(TILLBEHOR.search(v["namn"])), v["kr"], v["namn"]))
    return ut


def las(url, tolk):
    for forsok in range(2):
        try:
            l = tolk(hamta(url))
            if l:
                return l
            print("Tomt svar från", url)
        except Exception as e:
            print("Fick inte svar från", url, type(e).__name__, str(e)[:120])
        time.sleep(4)
    return None


def main(mapp):
    d, fil, nu = json.loads((HAR / "automater.json").read_text("utf-8")), Path(mapp) / "automater.json", int(time.time())
    forra = json.loads(fil.read_text("utf-8"))["platser"] if fil.exists() else []
    ut = ihop(d["platser"], {"HIKU": las(HIKU, hiku), "Svenska TCG": las(STCG, stcg)}, nu, forra)
    for p in ut:
        p.pop("kalla", None)
    fil.write_text(json.dumps({"tid": nu, "kollad": d["kollad"], "platser": ut}, ensure_ascii=False, separators=(",", ":")), "utf-8")
    print(len(ut), "platser,", sum(bool(p.get("varor")) for p in ut), "med innehåll:", {p["namn"] + " " + p["ort"]: len(p["varor"]) for p in ut if p.get("varor")})
    print("Nya från ägarna:", [p["id"] for p in ut if not p["lan"]])


if __name__ == "__main__":
    main(sys.argv[1])
