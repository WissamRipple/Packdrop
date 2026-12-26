"""Besked från oss till alla som har appen, till exempel att det finns en uppdatering: python besked.py <mapp>

Beskeden står i besked.json och visas som en notis och högst upp under Drops. De tas bort när tiden gått ut.
Körs efter vakt.py. Sättet fungerar i alla versioner av appen, även de som inte kan säga till själva.
"""
import json, sys, time
from datetime import datetime
from pathlib import Path


def lagg_in(larm, besked, nu):
    """larm.json med de besked som gäller nu. Ett besked behåller tiden det först gick ut, så det plingar bara en gång."""
    fore = {l["id"]: l for l in larm if l["id"].startswith("besked-")}
    ut = [l for l in larm if not l["id"].startswith("besked-")]
    for b in besked:
        if datetime.fromisoformat(b["till"]).timestamp() <= nu:
            continue
        ut.append({"id": b["id"], "tid": fore.get(b["id"], {}).get("tid", int(nu * 1000)), "butik": "Packtown", "rubrik": b["rubrik"], "plats": "", "stader": [], "nat": True, "annons": False,
                   "varor": [{"namn": b["text"], "typ": "booster", "bild": b.get("bild", ""), "pris": "", "url": b["url"], "set": "", "sprak": "", "nyckel": ""}]})
    return sorted(ut, key=lambda l: -l["tid"])


if __name__ == "__main__":
    fil = Path(sys.argv[1]) / "larm.json"
    d = json.loads(fil.read_text("utf-8"))
    d["larm"] = lagg_in(d["larm"], json.loads(Path(__file__).with_name("besked.json").read_text("utf-8")), time.time())
    fil.write_text(json.dumps(d, ensure_ascii=False, separators=(",", ":")), "utf-8")
    print(sum(l["id"].startswith("besked-") for l in d["larm"]), "besked")
