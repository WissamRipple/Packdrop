"""Skriver om adresserna och antalet i docs/automater/index.html efter automater.json.

Kartan och listan i appen och på hemsidan läser själva grenen automater. Det här är bara texten som Google läser och som syns innan listan hunnit laddas.
Körs efter varje ändring i automater.json: python3 vakt/automatsida.py   (--kolla ändrar inget, utan säger bara till om sidan är gammal)
"""
import collections, html, json, re, sys
from pathlib import Path

ROT = Path(__file__).parent.parent
SIDA = ROT / "docs/automater/index.html"
esc = lambda s: html.escape(str(s), quote=True)


def bygg(sida, platser):
    s = [p for p in platser if "snart" not in p]
    n, o = sum(p.get("antal", 1) for p in s), len({p["ort"] for p in s})
    lan = collections.Counter(p["lan"] for p in s)
    lista = "".join(f"<h2>{esc(k)}</h2><ul>" + "".join(f'<li><b>{esc(p["namn"])}</b> {esc(p["adress"])}, {esc(p["postnr"])} {esc(p["ort"])}</li>'
                    for p in sorted(s, key=lambda p: (p["ort"], p["namn"])) if p["lan"] == k) + "</ul>" for k, _ in lan.most_common())
    sida, a = re.subn(r'(<section id="automater"><div class="astat">).*?(</div></section>)', lambda m: m[1] + lista + m[2], sida, count=1, flags=re.S)
    sida, b = re.subn(r"\d+ automater med Pokémonkort och andra samlarkort i \d+ svenska orter", f"{n} automater med Pokémonkort och andra samlarkort i {o} svenska orter", sida)
    if a != 1 or b < 1:
        raise SystemExit("Hittar inte rätt ställe i docs/automater/index.html")
    return sida, n, o


if __name__ == "__main__":
    fore = SIDA.read_text("utf-8")
    ny, n, o = bygg(fore, json.loads((ROT / "vakt/automater.json").read_text("utf-8"))["platser"])
    if "--kolla" in sys.argv:
        raise SystemExit(0 if ny == fore else "Sidan är gammal: kör python3 vakt/automatsida.py")
    SIDA.write_text(ny, "utf-8")
    print(n, "automater i", o, "orter.", "Sidan uppdaterad." if ny != fore else "Sidan stämde redan.")
