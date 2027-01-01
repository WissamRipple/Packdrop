"""Väcker telefonerna direkt när GitHub hittat nya larm: python notis.py <förra larm.json> <nya larm.json> <commit på data>

GitHub byter sitt eget kortlivade intyg mot en identitet hos Google som bara får skicka notiser. Ingen nyckel sparas.
"""
import json, os, sys, time, urllib.parse, urllib.request
from pathlib import Path

import server

PUSH = json.loads((Path(__file__).parents[1] / "app/push.json").read_text("utf-8"))
KOPPLING = f"//iam.googleapis.com/projects/{PUSH['avsandare']}/locations/global/workloadIdentityPools/github/providers/github"


def fraga(url, data=None, nyckel=None):
    h = {"Content-Type": "application/json"} | ({"Authorization": "Bearer " + nyckel} if nyckel else {})
    return json.loads(urllib.request.urlopen(urllib.request.Request(url, data and json.dumps(data).encode(), h), timeout=30).read())


def nyckel():
    intyg = fraga(os.environ["ACTIONS_ID_TOKEN_REQUEST_URL"] + "&audience=" + urllib.parse.quote("https:" + KOPPLING, safe=""), nyckel=os.environ["ACTIONS_ID_TOKEN_REQUEST_TOKEN"])["value"]
    lan = fraga("https://sts.googleapis.com/v1/token", {
        "grantType": "urn:ietf:params:oauth:grant-type:token-exchange", "audience": KOPPLING, "scope": "https://www.googleapis.com/auth/cloud-platform",
        "requestedTokenType": "urn:ietf:params:oauth:token-type:access_token", "subjectTokenType": "urn:ietf:params:oauth:token-type:jwt", "subjectToken": intyg})["access_token"]
    konto = f"packtown-vakt@{PUSH['projekt']}.iam.gserviceaccount.com"
    return fraga(f"https://iamcredentials.googleapis.com/v1/projects/-/serviceAccounts/{konto}:generateAccessToken",
                 {"scope": ["https://www.googleapis.com/auth/firebase.messaging"], "lifetime": "600s"}, lan)["accessToken"]


def main(fore, nu, sha, ids=None):
    fore = set() if ids else server.id_i(Path(fore))
    larm = [l for l in json.loads(Path(nu).read_text("utf-8"))["larm"] if (l["id"] in ids if ids else l["id"] not in fore)]
    if not larm:
        return print("Inga nya larm")
    # De andra kortspelen har ett ämne var. Bara de telefoner som valt spelet väcks.
    amnen = sorted({"spel-" + l["spel"] for l in larm if l.get("spel")})
    for forsok in range(3):
        try:
            if amnen:
                server.vack_amnen(PUSH["projekt"], amnen, nyckel(), {"sha": sha})
            else:
                server.vack(PUSH["projekt"], larm, nyckel(), {"sha": sha})
            return print(f"Väckte telefonerna för {len(larm)} larm")
        except Exception as e:
            fel = f"{e} {e.read()[:500] if hasattr(e, 'read') else ''}"
            time.sleep(3)
    print(f"::warning::Direktnotisen gick inte iväg, apparna hittar larmet vid nästa koll: {fel}")


def pris(fore, nu, sha):
    """Väcker bara telefoner som har ett prislarm. Vilket pris de väntar på vet ingen annan än telefonen."""
    las = lambda p: {(s["url"], s["tid"]) for s in json.loads(Path(p).read_text("utf-8"))["sankt"]} if Path(p).exists() else set()
    nya = las(nu) - las(fore)
    if not nya:
        return print("Inga nya prissänkningar")
    try:
        server.vack_amnen(PUSH["projekt"], ["pris"], nyckel(), {"sha": sha, "pris": "1"})
        print(f"Väckte prislarmen för {len(nya)} sänkningar")
    except Exception as e:
        print(f"::warning::Prislarmen väcktes inte, apparna hittar sänkningen vid nästa koll: {e}")


if __name__ == "__main__":
    if sys.argv[1] == "--prov":  # väcker bara telefoner i en viss stad, används av emulatorprovet
        try:
            server.vack(PUSH["projekt"], [{"stader": [sys.argv[2]]}], nyckel())
            print("skickat")
        except Exception as e:
            sys.exit(f"{e} {e.read()[:500] if hasattr(e, 'read') else ''}")
    elif sys.argv[1] == "--pris":
        pris(*sys.argv[2:5])
    elif sys.argv[1] == "--ids":
        main(None, sys.argv[3], sys.argv[4], set(sys.argv[2].split(",")))
    else:
        main(*sys.argv[1:4])
