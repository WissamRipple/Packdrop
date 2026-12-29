"""Provar varje länk på packtown.se och i appen, och att sidan har färska uppgifter: python tester/lankar.py <mapp för resultatet>

Trasig betyder att sidan är borta, svarar med serverfel eller inte går att nå efter tre försök. En butik som nekar robotar (401, 403, 429)
räknas som oklar, den kan fungera för en människa. Körs flera gånger om dygnet. Är samma länk trasig två gånger i rad avslutas med fel, då mejlar GitHub.
"""
import html, json, re, socket, ssl, sys, time, urllib.error, urllib.parse, urllib.request
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HAR = Path(__file__).parents[1]
SAJT = "https://packtown.se"
UA = {"User-Agent": "Mozilla/5.0 (Linux; Android 16) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/143.0 Mobile Safari/537.36 PacktownLankkoll/1.0 (+https://packtown.se)", "Accept-Language": "sv-SE,sv", "Accept": "text/html,application/xhtml+xml,*/*;q=0.8"}
# Appen är inte släppt för alla än. Då visar Play sidan bara för testarna, och alla andra får 404.
BARA_TESTARE = {"https://play.google.com/store/apps/details?id=com.egmt.packtown"}
NEKAR = {401, 403, 405, 406, 429, 451, 999}
# Egna sidor som måste gå att öppna och vad som ska stå där. Ändras texten på dem märks det här.
MASTE = {"https://play.google.com/store/apps/details?id=se.rarefinds.app": "Rare Finds", "https://github.com/WissamRipple/Packdrop/blob/main/play/integritetspolicy.md": "Integritetspolicy för Packtown"}


def hamta(url, forsok=3, storlek=600_000):
    """(kod, slutadress, början av innehållet). Kod 0 betyder att det inte gick att nå sidan."""
    fel = ""
    for n in range(forsok):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=40) as s:
                return s.status, s.geturl(), s.read(storlek)
        except urllib.error.HTTPError as e:
            if e.code < 500 and e.code != 429:
                return e.code, e.geturl() or url, b""
            fel = e.code
        except (urllib.error.URLError, socket.timeout, ssl.SSLError, ConnectionError, OSError, ValueError) as e:
            fel = str(getattr(e, "reason", e))[:120]
        time.sleep(4 * (n + 1))
    return (fel, url, b"") if isinstance(fel, int) else (0, fel, b"")


def egna_lankar(rot):
    """{adress: {sidor den finns på}} och fel i sidornas egna länkar."""
    ut, fel, idn = defaultdict(set), [], {}
    sidor = {("/" + str(f.relative_to(rot)).replace("index.html", "")): f.read_text("utf-8") for f in rot.rglob("*.html")}
    for vag, s in sidor.items():
        idn[vag] = set(re.findall(r'\bid="([^"]+)"', s))
    # Flikarna i mobilens skärm: startsidan öppnar dem från adressen, till exempel /#nara.
    flikar = re.search(r"FLIK=\{([^}]*)\}", sidor.get("/app/", ""))
    if flikar:
        idn["/"] |= set(re.findall(r"(\w+):", flikar.group(1)))
    for vag, s in sidor.items():
        for a in re.findall(r'\b(?:href|src|poster|action)="([^"]+)"', re.sub(r"<script>.*?</script>", "", s, flags=re.S)):
            a = html.unescape(a)
            if a.startswith(("mailto:", "data:")):
                if a.startswith("mailto:") and not re.fullmatch(r"mailto:[\w.+-]+@[\w-]+\.[\w.]+(\?subject=[\w%.-]+(&body=[\w%.-]+)?)?", a):
                    fel.append(f"{vag}: konstig mejladress {a}")
                continue
            hel = urllib.parse.urljoin(SAJT + vag, a)
            bas, _, ankare = hel.partition("#")
            if bas.startswith(SAJT):
                mal = urllib.parse.urlsplit(bas).path
                fil = rot / (mal.lstrip("/") + ("index.html" if mal.endswith("/") else ""))
                if not fil.is_file():
                    fel.append(f"{vag}: {a} finns inte")
                elif ankare and ankare not in idn.get(mal, set()):
                    fel.append(f"{vag}: {a} pekar på en del som inte finns")
            if bas:
                ut[bas].add(vag)
        for a in re.findall(r'https://[^\s"\'<>\\`)]+', s):  # butikerna på kartan och annat som skrivs ut av skript
            if "${" not in a and not re.search(r"w3\.org|sitemaps\.org|schema\.org", a) and not a.endswith(("/data/", "dir/?api=1&destination=")):
                ut[html.unescape(a).partition("#")[0]].add(vag)
    for f in [*rot.rglob("*.js"), HAR / "app/src/main/assets/index.html", *(HAR / "app/src/main/java").rglob("*.java")]:
        for a in re.findall(r'https://[^\s"\'<>\\`)]+', f.read_text("utf-8")):
            if "${" not in a and not re.search(r"w3\.org|example\.com|googleapis\.com|raw\.githubusercontent|google\.com/(maps|search)|cdn\.shopify\.com/s/files/1/$", a):
                ut[a.partition("#")[0]].add(f.name)
    return ut, fel, sidor


def prova(url):
    kod, slut, text = hamta(url, storlek=4_000_000 if url in MASTE else 600_000)  # på Play står namnet först långt ner i koden
    if kod == 0:
        return url, "trasig", f"går inte att nå: {slut}"
    if url in BARA_TESTARE and kod == 404:
        return url, "ok", "syns bara för testarna"
    if kod in NEKAR:
        return url, "oklar", f"nekar robotar ({kod})"
    if kod >= 400:
        return url, "trasig", f"svarar {kod}"
    fran, till = urllib.parse.urlsplit(url), urllib.parse.urlsplit(slut)
    if url in MASTE and MASTE[url] not in text.decode("utf-8", "replace"):
        return url, "trasig", f"'{MASTE[url]}' står inte på sidan längre"
    if fran.path.strip("/") and not till.path.strip("/") and "accounts.google" not in till.netloc:
        return url, "trasig", f"skickas till startsidan {slut}, sidan är borta"
    if re.search(rb"<title>[^<]{0,60}(404|sidan (hittades|finns) inte|page not found|sidan kunde inte hittas)", text, re.I):
        return url, "trasig", "sidan säger själv att den inte finns"
    return url, "ok", slut if slut.rstrip("/") != url.rstrip("/") else ""


def farskt():
    """Uppgifterna som sidan hämtar när någon öppnar den, och certifikatet."""
    fel = []
    for f, max_h in (("larm.json", 3), ("spellarm.json", 3)):
        kod, _, text = hamta("https://raw.githubusercontent.com/WissamRipple/Packdrop/data/" + f, storlek=20_000_000)
        try:
            h = (time.time() - json.loads(text)["kollat"] / 1000) / 3600
            if h > max_h:
                fel.append(f"{f}: butikerna har inte kollats på {h:.0f} timmar")
        except (ValueError, KeyError):
            fel.append(f"{f}: gick inte att läsa ({kod})")
    for f, minst in (("varor.json", 800), ("spelvaror.json", 500)):
        _, _, text = hamta("https://raw.githubusercontent.com/WissamRipple/Packdrop/data/" + f, storlek=30_000_000)
        try:
            n = len(json.loads(text))
            if n < minst:
                fel.append(f"{f}: bara {n} varor")
        except ValueError:
            fel.append(f"{f}: gick inte att läsa")
    with socket.create_connection(("packtown.se", 443), 20) as s, ssl.create_default_context().wrap_socket(s, server_hostname="packtown.se") as t:
        dagar = (ssl.cert_time_to_seconds(t.getpeercert()["notAfter"]) - time.time()) / 86400
        if dagar < 14:
            fel.append(f"certifikatet går ut om {dagar:.0f} dagar")
    return fel


def main(mapp):
    mapp = Path(mapp)
    mapp.mkdir(parents=True, exist_ok=True)
    fil = mapp / "lankar.json"
    fore = json.loads(fil.read_text("utf-8"))["trasiga"] if fil.exists() else {}
    lankar, fel, sidor = egna_lankar(HAR / "docs")
    for vag, s in sidor.items():
        lankar.setdefault(SAJT + vag, set()).add("sajten")
    grupper = defaultdict(list)  # en i taget hos varje sajt, så att ingen överbelastas
    for u in lankar:
        grupper[urllib.parse.urlsplit(u).netloc].append(u)

    def grupp(us):
        ut = []
        for u in us:
            ut.append(prova(u))
            time.sleep(.15 if "packtown.se" in u else 1.2)
        return ut
    with ThreadPoolExecutor(24) as p:
        svar = [x for g in p.map(grupp, grupper.values()) for x in g]
    try:
        fel += farskt()
    except Exception as e:
        fel.append(f"färskhetskollen gick inte: {e}")
    trasiga = {u: [fore.get(u, [0])[0] + 1, vad, sorted(lankar[u])[:4]] for u, l, vad in svar if l == "trasig"}
    oklara = {u: [vad, sorted(lankar[u])[:2]] for u, l, vad in svar if l == "oklar"}
    vidare = {u: vad for u, l, vad in svar if l == "ok" and vad}
    fil.write_text(json.dumps({"nar": time.strftime("%Y-%m-%d %H:%M UTC", time.gmtime()), "ok": sum(l == "ok" for _, l, _ in svar), "trasiga": trasiga, "fel": fel, "oklara": oklara, "vidare": vidare}, ensure_ascii=False, indent=1), "utf-8")
    print(f"{len(svar)} länkar på {len(sidor)} sidor: {sum(l == 'ok' for _, l, _ in svar)} fungerar, {len(trasiga)} trasiga, {len(oklara)} oklara")
    for u, (n, vad, var) in trasiga.items():
        print(f"::warning::TRASIG ({n} gånger) {u}: {vad}. Finns på {', '.join(var)}")
    for f in fel:
        print("::warning::FEL", f)
    for u, (vad, var) in oklara.items():
        print("oklar", u, vad)
    return 1 if fel or any(n >= 2 for n, *_ in trasiga.values()) else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
