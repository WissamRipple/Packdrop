"""Frakten till korgen. frakt.json är läst för hand från butikernas egna sidor. Varje dag kollas att samma ord står kvar där.
Står de inte kvar två dagar i rad slutar korgen att visa priset och skriver att frakten visas i kassan, tills någon läst sidan igen.
python vakt/frakt.py <mapp med förra resultatet> skriver frakt.json och logg.txt i samma mapp."""
import datetime
import json
import re
import sys
import time
from pathlib import Path
from zoneinfo import ZoneInfo

from bs4 import BeautifulSoup

import vakt

MANAD = "januari februari mars april maj juni juli augusti september oktober november december".split()
OKAND = [[0, None]]


def ren(t):
    return re.sub(r"\s+", " ", re.sub("[\u2060\u200b\u00ad]", "", t)).strip().lower()


def sidtext(html):
    s = BeautifulSoup(html, "html.parser")
    for t in s(["script", "style", "noscript", "svg"]):
        t.decompose()
    return ren(s.get_text(" ", strip=True))


def kolla(butiker, forra, hamta, idag, vila=3):
    ut, logg = {}, []
    for namn, b in butiker.items():
        gammal = forra.get(namn, {})
        # Läses frakt.json om för hand börjar räkningen om.
        samma = gammal.get("prov") == b["prov"]
        missar, sedd = (gammal.get("missar", 0), gammal.get("sedd", "")) if samma else (0, "")
        try:
            text = sidtext(hamta(b["kalla"]))
            borta = [p for p in b["prov"] if ren(p) not in text]
            if borta:
                missar += 1
                logg.append(f"{namn}: hittar inte \"{borta[0]}\" på {b['kalla']} ({missar} dag i rad)")
            else:
                missar, sedd = 0, idag.isoformat()
        except Exception as e:  # sidan svarade inte, det säger inget om priset
            logg.append(f"{namn}: {str(e)[:80]}")
        steg = b["steg"]
        if b.get("tom") and idag.isoformat() > b["tom"]:
            steg = b["sedan"]
        if missar >= 2 or not sedd:
            steg = OKAND
        elif (idag - datetime.date.fromisoformat(sedd)).days > 14:
            steg = OKAND
        ut[namn] = {"steg": steg, "kalla": b["kalla"], "prov": b["prov"], "missar": missar, "sedd": sedd, **{k: b[k] for k in ("minst", "brev") if k in b and steg != OKAND}}
        time.sleep(vila)
    return ut, logg


if __name__ == "__main__":
    mapp = Path(sys.argv[1])
    fil = mapp / "frakt.json"
    forra = json.loads(fil.read_text("utf-8"))["butiker"] if fil.exists() else {}
    idag = datetime.datetime.now(ZoneInfo("Europe/Stockholm")).date()
    butiker = json.loads(Path(__file__).with_name("frakt.json").read_text("utf-8"))

    def hamta(u):
        for n in range(3):
            try:
                return vakt.hamta(u)
            except Exception as e:
                if "429" not in str(e) or n == 2:
                    raise
                time.sleep(30 * (n + 1))

    ut, logg = kolla(butiker, forra, hamta, idag)
    kanda = sum(b["steg"][0][1] is not None for b in ut.values())
    logg.insert(0, f"{idag}: {len(ut)} butiker lästa, {kanda} med fraktpris, {sum(b['steg'] == OKAND for b in ut.values())} okända")
    fil.write_text(json.dumps({"dag": f"{idag.day} {MANAD[idag.month - 1]} {idag.year}", "butiker": ut}, ensure_ascii=False, separators=(",", ":")), "utf-8")
    (mapp / "logg.txt").write_text("\n".join(logg) + "\n", "utf-8")
    print("\n".join(logg))
