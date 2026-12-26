"""Gör listan över butiker man kan tipsa om, av OpenStreetMap: python3 butiker.py <osm.json> <platsnamn.json>

osm.json: [id, namn, kedja, sort, lat, lon, gata, nummer, ort, filial]   platsnamn.json: [namn, sort, lat, lon, folkmängd]
Skriver app/src/main/assets/butiker.js, som både appen och vakt/tips.py läser. Kartdata © OpenStreetMap-bidragsgivare.
"""
import json, math, re, sys
from collections import defaultdict
from pathlib import Path

HAR = Path(__file__).parents[1]
SORTER = {"supermarket", "convenience", "kiosk", "variety_store", "department_store", "books", "toys", "games", "collector", "video_games", "stationery", "newsagent"}
KEDJOR = re.compile(r"\b(circle k|okq8|preem|st1|shell|elgiganten|netonnet|media ?markt|webhallen|kjell|power|inet|dollarstore|rusta|jula|biltema|öob|överskottsbolaget|gamestop|lekia|br|normal|clas ohlson)\b", re.I)
# Finns i kartan som köpcentrum och kommer inte med av sig själv.
EXTRA = [("wotig1", "Gekås Ullared", "Danska vägen 13", 57.1339, 12.7141)]
SKIP = re.compile(r"automat|obemannad|tanka|\bcng\b|lastbil|truck|apotek|hamnkontor|toalett|blomm|second hand|loppis|röda korset|myrorna|antik|systembolag", re.I)


def b36(n):
    s = ""
    while n:
        n, r = divmod(n, 36)
        s = "0123456789abcdefghijklmnopqrstuvwxyz"[r] + s
    return s


def km(a, b, c, d):
    x = (d - b) * math.cos(math.radians((a + c) / 2))
    return math.hypot(c - a, x) * 111.2


def main(osm, platser):
    rutor = defaultdict(list)
    for namn, sort, la, lo, _ in platser:
        rutor[int(la * 10), int(lo * 5)].append((namn, sort, la, lo))
    grans = {"suburb": 2.2, "quarter": 1.2, "village": 3.5, "town": 6, "city": 9, "hamlet": 1.5}
    vikt = {"suburb": 1, "quarter": 1.1, "village": 1, "town": 1.3, "city": 2.2, "hamlet": 4}

    def trakt(la, lo):
        bast = (99, "")
        for i in range(-1, 2):
            for j in range(-1, 2):
                for namn, sort, a, o in rutor[int(la * 10) + i, int(lo * 5) + j]:
                    d = km(la, lo, a, o)
                    if d <= grans[sort]:
                        bast = min(bast, (d * vikt[sort], namn))
        return bast[1]

    ut, sedda = [], defaultdict(list)
    for id, namn, kedja, sort, la, lo, gata, nr, ort, filial in osm:
        namn = re.sub(r"\s+", " ", re.sub(r"[|\n]", " ", namn)).strip()
        if len(namn) < 3 or SKIP.search(namn) or not (sort in SORTER or KEDJOR.search(namn + " " + kedja)):
            continue
        namn = re.sub(r"^(ica|coop|okq8|öob|br)\b", lambda m: m[0].upper() if m[0].lower() != "coop" else "Coop", namn, flags=re.I)
        namn = re.sub(r"^ICA nära\b", "ICA Nära", re.sub(r"^ICA maxi\b", "ICA Maxi", re.sub(r"^maxi ICA( stormarknad)?", "ICA Maxi", namn, flags=re.I), flags=re.I), flags=re.I)
        namn = re.sub(r"\s*stormarknad\b", "", namn, flags=re.I) if namn.startswith("ICA Maxi") else namn
        if any(km(la, lo, a, o) < .08 and (n.lower() in namn.lower() or namn.lower() in n.lower()) for n, a, o in sedda[round(la, 2), round(lo, 2)]):
            continue  # samma butik finns ofta både som punkt och som hus
        sedda[round(la, 2), round(lo, 2)].append((namn, la, lo))
        plats = trakt(la, lo) or ort
        adress = f"{gata} {nr}".strip() if gata else ""
        kort = lambda s: re.sub(r"[^a-zåäö0-9]", "", s.lower())
        bara_kedja = kort(namn) in {kort(kedja), "ica", "icanära", "icasupermarket", "icakvantum", "icamaxi", "coop", "storacoop", "xtra", "willys", "hemma", "hemköp", "lidl", "citygross", "pressbyrån", "7eleven", "direkten"}
        if bara_kedja and (filial or plats) and kort(plats) not in kort(namn):
            namn = f"{namn} {filial if filial and len(filial) < 28 else plats}"
        elif plats and kort(plats) in kort(namn):
            plats = ort if ort and kort(ort) != kort(plats) else ""
        ut.append((id[0] + b36(int(id[1:])), namn[:60], ", ".join(x for x in (adress, plats if kort(plats) not in kort(namn) else (ort if kort(ort) not in kort(namn) else "")) if x)[:60], round(la, 4), round(lo, 4)))
    ut = EXTRA + ut
    ut.sort(key=lambda x: (x[3], x[4]))
    assert len({x[0] for x in ut}) == len(ut)
    (HAR / "app/src/main/assets/butiker.js").write_text("// Kartdata © OpenStreetMap-bidragsgivare, ODbL. Görs av spana/butiker.py\nwindow.HYLLBUTIKER=" + json.dumps("\n".join("|".join(map(str, x)) for x in ut), ensure_ascii=False) + ";\n", "utf-8")
    return ut


if __name__ == "__main__":
    b = main(*(json.loads(Path(f).read_text("utf-8")) for f in sys.argv[1:3]))
    print(len(b), "butiker")
