"""Kör vakten om och om igen på en egen server, lägger ut resultatet och väcker telefonerna direkt vid larm.

Serverns egen Google-identitet används, så inga hemliga nycklar finns i repot eller på disken.
"""
import gzip, json, os, re, subprocess, sys, time, unicodedata, urllib.parse, urllib.request
from pathlib import Path

RUNDA = int(os.environ.get("RUNDA", "300"))  # sekunder från start till start
HAR = Path(__file__).parent


def nyckel():
    q = urllib.request.Request("http://metadata.google.internal/computeMetadata/v1/instance/service-accounts/default/token", headers={"Metadata-Flavor": "Google"})
    return json.loads(urllib.request.urlopen(q, timeout=10).read())["access_token"]


def skicka(url, data, typ, nyckel):
    q = urllib.request.Request(url, data, {"Authorization": "Bearer " + nyckel, "Content-Type": typ})
    return urllib.request.urlopen(q, timeout=30).read()


def lagg_ut(hink, namn, data, nyckel):
    """En fil till den publika hinken. Får inte mellanlagras, för då kommer telefonen åt gamla larm."""
    om = json.dumps({"name": namn, "contentType": "application/json; charset=utf-8", "contentEncoding": "gzip", "cacheControl": "no-store"}).encode()
    kropp = b"--packtown\r\nContent-Type: application/json\r\n\r\n" + om + b"\r\n--packtown\r\nContent-Type: application/json\r\n\r\n" + gzip.compress(data) + b"\r\n--packtown--"
    skicka(f"https://storage.googleapis.com/upload/storage/v1/b/{hink}/o?uploadType=multipart", kropp, "multipart/related; boundary=packtown", nyckel)


def amne(stad):
    """Samma namn som Push.amne i appen."""
    s = "".join(t for t in unicodedata.normalize("NFD", stad) if not unicodedata.combining(t)).lower()
    return "stad-" + re.sub(r"[^a-z0-9]+", "-", s)


def villkor(larm):
    """Vilka telefoner som ska väckas. Google tar högst fem ämnen åt gången."""
    a = sorted({x for l in larm for x in ([] if not l.get("nat") else ["nat"]) + [amne(s) for s in l.get("stader", [])]})
    return [" || ".join(f"'{x}' in topics" for x in a[i:i + 5]) for i in range(0, len(a), 5)]


def vack(projekt, larm, nyckel, mer={}):
    vack_villkor(projekt, villkor(larm), nyckel, mer)


def vack_amnen(projekt, a, nyckel, mer={}):
    vack_villkor(projekt, [" || ".join(f"'{x}' in topics" for x in a[i:i + 5]) for i in range(0, len(a), 5)], nyckel, mer)


def vack_villkor(projekt, alla, nyckel, mer):
    # Bara en väckning. Appen hämtar larmen själv och väljer dem som gäller, så inget om användaren skickas hit.
    for v in alla:
        m = {"message": {"condition": v, "data": {"nytt": "1", **mer}, "android": {"priority": "HIGH", "ttl": "3600s"}}}
        skicka(f"https://fcm.googleapis.com/v1/projects/{projekt}/messages:send", json.dumps(m).encode(), "application/json", nyckel)


def id_i(fil):
    return {l["id"] for l in json.loads(fil.read_text("utf-8"))["larm"]} if fil.exists() else set()


def runda(mapp, projekt, hink, minne):
    larmfil = mapp / "larm.json"
    # Larm som inte hann skickas förra gången ligger kvar i "vantar" och prövas igen.
    fore = id_i(larmfil)
    if subprocess.run([sys.executable, str(HAR / "vakt.py"), str(mapp)], timeout=900).returncode:
        raise RuntimeError("ingen butik svarade")
    larm = json.loads(larmfil.read_text("utf-8"))["larm"]
    minne.setdefault("vantar", set()).update({l["id"] for l in larm} - fore)
    k = nyckel()
    for namn in ("larm.json", "varor.json"):
        data = (mapp / namn).read_bytes()
        if minne.get(namn) != data:
            lagg_ut(hink, namn, data, k)
            minne[namn] = data
    nya = [l for l in larm if l["id"] in minne["vantar"]]
    if nya:
        vack(projekt, nya, k)
        print(f"Väckte telefonerna för {len(nya)} larm", flush=True)
    minne["vantar"].clear()


def main():
    mapp, projekt, hink = Path(os.environ["DATA"]), os.environ["PROJEKT"], os.environ["HINK"]
    mapp.mkdir(parents=True, exist_ok=True)
    minne = {}
    while True:
        start = time.time()
        try:
            runda(mapp, projekt, hink, minne)
        except Exception as e:  # nätet kan svaja, servern ska aldrig stanna
            print(f"Rundan gick fel: {e!r}", flush=True)
        # Butikerna får alltid minst en minuts vila mellan rundorna.
        time.sleep(max(60, RUNDA - (time.time() - start)))


if __name__ == "__main__":
    main()
