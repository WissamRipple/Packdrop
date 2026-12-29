"""Underlag till månadskollen av kortautomaterna. Ändrar inget i listan, utan samlar bara det som behövs för att göra det.

Skriver i <mapp>: sidor/<namn>.txt (texten på ägarnas sidor; HIKU är inte med, deras automater läses redan live av automater.py), andrat.txt (rader som tillkommit eller försvunnit sedan förra gången) och
lage.json (läge på kartan för adresser som skickas in med ADRESSER="Storgatan 1, Kalmar | Torget 2, Umeå"). Körs: python automatkoll.py <mapp>
"""
import html, json, os, re, sys, time, urllib.parse, urllib.request, urllib.robotparser
from pathlib import Path

BOT = "PacktownBot/1.0 (+https://packtown.se)"
SIDOR = """https://lootboxen.se/ https://kortvalvetab.se/ https://cardhubsweden.se/pages/vara-automater https://pokespot.se/ https://pokespot.se/platser.php
https://svenskatcg.se/hitta-automat https://elliecollectables.se/automat-i-arninge/ https://raredrop.se/ https://pakku.se/
https://nordicsign.se/automater https://samlarvalvet.com/ https://gottidalarna.se/ https://ripstation.se/ https://acotcg.se/ https://cardspot.se/
https://melinapokeworld.se/ https://arkencollect.se/om-oss https://www.vndy.se/nyheter/""".split()


def hamta(url):
    with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": BOT, "Accept-Language": "sv"}), timeout=40) as r:
        return r.read(3_000_000).decode("utf-8", "replace")


def far(url):
    """Säger sajten nej i robots.txt läses den inte."""
    r = urllib.robotparser.RobotFileParser()
    try:
        r.parse(hamta(urllib.parse.urljoin(url, "/robots.txt")).splitlines())
    except Exception:
        return True
    return r.can_fetch("PacktownBot", url)


def rader(s):
    if s.lstrip()[:1] in "[{":  # PokéSpot lämnar sina platser som data: en rad per plats
        try:
            return [json.dumps({k: v for k, v in x.items() if isinstance(v, (str, int, float, bool)) and len(str(v)) < 200}, ensure_ascii=False) for x in json.loads(s)][:300]
        except (ValueError, AttributeError, TypeError):
            pass
    s = re.sub(r"(?is)<(script|style|noscript|svg)\b.*?</\1>", " ", s)
    s = html.unescape(re.sub(r"<[^>]+>", " ", re.sub(r"(?i)</?(p|div|li|h\d|br|tr|td|section|article|a|button)\b[^>]*>", "\n", s)))
    ut = []
    for r in s.splitlines():
        r = re.sub(r"\s+", " ", r).strip()
        if len(r) > 1 and r not in ut:
            ut.append(r[:300])
    return ut[:600]


def main(mapp):
    ut = Path(mapp); (ut / "sidor").mkdir(parents=True, exist_ok=True)
    diff = [time.strftime("Läst %Y-%m-%d %H:%M UTC", time.gmtime())]
    for u in SIDOR:
        f = ut / "sidor" / (re.sub(r"[^a-z0-9]+", "-", u.split("//")[1].lower()).strip("-") + ".txt")
        try:
            if not far(u):
                diff.append(f"\n## {u}\nSajten vill inte bli läst av robotar"); continue
            ny = rader(hamta(u))
        except Exception as e:
            diff.append(f"\n## {u}\nGick inte att läsa: {type(e).__name__} {str(e)[:80]}"); continue
        fore = f.read_text("utf-8").splitlines() if f.exists() else None
        if fore is None:
            diff.append(f"\n## {u}\nFörsta läsningen, {len(ny)} rader")
        elif fore != ny:
            diff.append(f"\n## {u}\n" + "\n".join(["+ " + r for r in ny if r not in fore][:80] + ["- " + r for r in fore if r not in ny][:80]))
        f.write_text("\n".join(ny), "utf-8")
        time.sleep(1)
    (ut / "andrat.txt").write_text("\n".join(diff) + "\n", "utf-8")
    lage = {}
    for q in [a.strip() for a in os.environ.get("ADRESSER", "").split("|") if a.strip()][:25]:
        try:
            lage[q] = [{"la": float(x["lat"]), "lo": float(x["lon"]), "vad": x["display_name"][:160]} for x in json.loads(hamta("https://nominatim.openstreetmap.org/search?" + urllib.parse.urlencode({"q": q, "format": "jsonv2", "limit": 3, "countrycodes": "se"})))]
        except Exception as e:
            lage[q] = str(e)[:80]
        time.sleep(1.2)
    (ut / "lage.json").write_text(json.dumps(lage, ensure_ascii=False, indent=1), "utf-8")
    print("\n".join(diff)); print(json.dumps(lage, ensure_ascii=False)[:3000])


if __name__ == "__main__":
    main(sys.argv[1])
