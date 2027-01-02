"""Förhandsbokningar: vad som går att boka nu, vad som kommer snart, och när det släpps.

Två delar. dela() körs i vakt.py på det som ändå lästs hos butikerna: allt som inte släppts än flyttas från lagret hit.
Kört för sig (python forbok.py <mapp>) läser programmet butikernas egna förbokningshyllor en gång i halvtimmen och sparar dem i minne.json.

Samma regel som i resten av Packtown: hellre utelämna en vara än visa fel. En vara utan datum visas bara när butiken själv skriver att den är en förhandsbokning.
"""
import calendar, json, re, sys, time, urllib.error, urllib.parse
from concurrent.futures import ThreadPoolExecutor
from datetime import date, datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

import sortera, spel

HAR = Path(__file__).parent
ORD = re.compile(r"förhandsbok|förhandsbest|förbokning|förboka|\bförköp|förbeställ|\bpre-? ?order|\bpreorder|forhandsbok|forbokning|forkop\b|forbestall", re.I)
# Hyllor som butiken själv kallar förhandsbokning. "Kommande" räknas bara som en ledtråd, varans egen sida avgör.
HYLLA = re.compile(ORD.pattern + r"|förbok|^kommande|kommande[- ](släpp|slapp|produkter)|kommer[- ]snart|coming[- ]soon", re.I)
MANAD = {n: i // 2 + 1 for i, n in enumerate("januari january februari february mars march april april maj may juni june juli july augusti august september september oktober october november november december december".split())}
MANAD |= {k[:3]: v for k, v in MANAD.items()} | {"sept": 9, "okt": 10, "maj": 5}
_M = r"(januari|january|februari|february|mars|march|april|maj|may|juni|june|juli|july|augusti|august|september|oktober|october|november|december|jan|feb|mar|apr|jun|jul|aug|sept|sep|okt|oct|nov|dec)\.?"
_EXAKT = [(re.compile(r"\b(20\d\d)-(\d\d)-(\d\d)\b"), "amd"), (re.compile(rf"\b(\d{{1,2}})(?:\s*(?:-|–|till|to)\s*\d{{1,2}})?(?::?[ea]|st|nd|rd|th)?\.?\s+(?:of\s+)?{_M}\s*,?\s*(20\d\d)?\b", re.I), "dma"),
          (re.compile(rf"\b{_M}\s+(\d{{1,2}})(?:st|nd|rd|th)?,?\s+(20\d\d)\b", re.I), "mda"), (re.compile(r"\b(\d{1,2})/(\d{1,2})(?:[-/ ](20\d\d))?\b"), "dm")]
_VAGT = [(re.compile(rf"\b(början|mitten|slutet|start|beginning|middle|end)\s+(?:av|of)\s+{_M}\s*(20\d\d)?", re.I), "del"), (re.compile(r"\bQ([1-4])[ -]*(20\d\d)", re.I), "kvartal"), (re.compile(rf"\b{_M}\s+(20\d\d)\b", re.I), "manad")]
# Orden före datumet. Släppdagen gäller framför dagen butiken tror att den får hem varan.
_NAR = [re.compile(r"släpps|släpp(?:s?datum|dag)?\b|release|lansering|lanseras|utgivning", re.I), re.compile(r"beräkna|förvänt|expected|anländ|ankomst|inkomma|leverans|levereras|skickas|finnas i lager|available", re.I)]


def idag():
    return datetime.now(ZoneInfo("Europe/Stockholm")).date()


def _dag(a, m, d):
    try:
        return date(a, m, d)
    except ValueError:
        return None


STARK = re.compile(rf"^\W*(?:{ORD.pattern})|\*\s*(?:{ORD.pattern})|\((?:{ORD.pattern})|\b(?:detta|denna|this)\b[^.!?]{{0,45}}(?:{ORD.pattern})|säljs som (?:en )?(?:{ORD.pattern})|(?:{ORD.pattern})\w*\W+(?:beräkna|release|släpp|förvänt)", re.I)
VERB = re.compile(r"\bförköp (din|ditt|dina)\b", re.I)  # Hobbykort skriver "Förköp din ..." även på sådant som ligger i lager


def _ar(m, d, nu, fram):
    """Datum utan år: nästa gång den dagen kommer, men bara om den är högst så här många dagar bort. Annars kan "release 18/5" vara förra våren. Den som nyss varit räknas som nyss."""
    for a in (nu.year, nu.year + 1):
        x = _dag(a, m, min(d, calendar.monthrange(a, m)[1]))
        if x and -75 <= (x - nu).days <= fram:
            return x
    return None


def _tolka(bit, nu, fram):
    """(dag, text) för det första datumet i en textbit. Text är ifylld när butiken bara skriver ungefär."""
    val = []
    for i, (m, sort) in enumerate(_VAGT + _EXAKT):
        t = m.search(bit)
        if not t:
            continue
        g, x, text = t.groups(), None, ""
        if sort == "amd":
            x = _dag(*map(int, g))
        elif sort == "dma":
            mm, d = MANAD[g[1].lower()[:3]], int(g[0])
            x = _dag(int(g[2]), mm, d) if g[2] else _ar(mm, d, nu, fram) if 0 < d < 32 else None
        elif sort == "mda":
            x = _dag(int(g[2]), MANAD[g[0].lower()[:3]], int(g[1]))
        elif sort == "dm" and 0 < int(g[1]) < 13 and 0 < int(g[0]) < 32:
            x = _dag(int(g[2]), int(g[1]), int(g[0])) if g[2] else _ar(int(g[1]), int(g[0]), nu, fram)
        elif sort == "kvartal":
            x, text = _dag(int(g[1]), int(g[0]) * 3, calendar.monthrange(int(g[1]), int(g[0]) * 3)[1]), f"kvartal {g[0]} {g[1]}"
        elif sort in ("del", "manad"):
            mm = MANAD[g[-2].lower()[:3]]
            nasta = None if g[-1] else _ar(mm, 28, nu, fram)
            if not g[-1] and not nasta:
                continue
            a = int(g[-1]) if g[-1] else nasta.year
            namn = "januari februari mars april maj juni juli augusti september oktober november december".split()[mm - 1]
            del_ = {"b": "början av ", "m": "mitten av ", "s": "slutet av ", "e": "slutet av "}[g[0][0].lower()] if sort == "del" else ""
            if sort == "del" and g[0].lower() == "start":
                del_ = "början av "
            x, text = _dag(a, mm, calendar.monthrange(a, mm)[1]), f"{del_}{namn} {a}"
        if x:
            val.append((t.start(), i, x, text))
    if not val:
        return None
    _, _, x, text = min(val, key=lambda v: (v[0], v[1]))
    return x, text


def datum_ur(text, nu=None, sakert=True, fram=120):
    """När varan släpps enligt butikens egen text: ("2027-02-06", "") eller ("2027-01-31", "slutet av januari 2027"). ("", "") om inget står.
    Är det inte säkert en förhandsbokning räknas bara ord som "släpps", med årtal. "Skickas 5 januari" kan stå på vad som helst."""
    nu = nu or idag()
    for ord_ in _NAR if sakert else _NAR[:1]:
        for t in ord_.finditer(text or ""):
            s = _tolka(text[t.end():t.end() + 70], nu, fram if sakert else -99)
            if s:
                return s[0].isoformat(), s[1]
    return "", ""


def tecken(titel, taggar="", text=""):
    """[säkert, text] när butiken antyder att varan är en förhandsbokning, annars None. Körs på varje vara, så det snabba kommer först."""
    if not re.search(r"f[öo]rhand|f[öo]rbok|f[öo]rk[öo]p|f[öo]rbest|pre-? ?order|sl[äa]pp|release|lanser", f"{titel} {taggar} {text}", re.I):
        return None
    text = VERB.sub(" ", re.sub(r"\s+", " ", re.sub(r"<[^>]+>|&nbsp;", " ", text or "")).strip()[:2500])
    sakert = bool(ORD.search(titel) or STARK.search(text))
    if sakert or ORD.search(f"{taggar} {text}"):
        return [sakert, text]
    d, t = datum_ur(text, sakert=False)
    return [False, "släpps " + d] if d and not t and date.fromisoformat(d) > idag() else None


# ---- Set som inte släppts än ----

def _lista():
    fil = HAR / "slapp.json"
    return [{**x, "m": re.compile(x["m"], re.I)} for x in json.loads(fil.read_text("utf-8"))] if fil.exists() else []


SLAPP = _lista()
_BORT = (r"\([^)]*\)|\b(tcg|ccg|cg|card game|trading card game|booster|boosters|display|dispaly|displayer|box|boxes|pack|packs|paket|bundle|case|sealed|sleeved|play|collector'?s?|commander|deck|decks|lek|starter|structure|spotlight|edition|premium|"
         r"extra|engelska?|english|eng|en|japanska?|japanese|jpn?|version|1st|first|unlimited|max|per|kund|person|st|kort|cards|forhands\w*|forbok\w*|forbest\w*|forkop|pre-?order|preorder|the league of legends|league of legends|set|vol|\d+)\b")
_KOD = re.compile(r"\b(op|eb|prb|peb|st|gd|bt|ex|fs|fb|lm|sb|me|sv)[ -]?0?(\d{1,2})(?!\d)", re.I)


def fras(g, namn):
    """Setets namn ur varans namn, "immortal phoenix" ur "Yu-Gi-Oh! Immortal Phoenix Booster Display (24)". Tomt om det inte går att veta."""
    s = sortera.enkel(spel.kortnamn(g, namn) if g != "pokemon" else namn)
    kod = _KOD.search(s)
    if kod and g in ("onepiece", "gundam", "digimon", "dragonball"):
        return f"{kod[1]}{int(kod[2]):02d}"
    if g == "ovriga":  # under Fler kortspel står spelets namn kvar i varans namn
        s = next(m for id, m in spel._I_NAMN if id == g).sub(" ", s)
    ord_ = re.sub(r"[^a-z0-9' ]+", " ", re.sub(_BORT, " ", s)).split()
    return " ".join(ord_) if 2 <= len(ord_) <= 5 and any(len(o) > 4 for o in ord_) else ""


def i_namn(f, g, namn):
    s = sortera.enkel(namn)
    if re.fullmatch(r"[a-z]+\d\d", f):
        return any(f"{a.lower()}{int(b):02d}" == f for a, b in _KOD.findall(s))
    return f" {f} " in " " + re.sub(r"[^a-z0-9']+", " ", s) + " "


def kalender(g, namn, nu=None):
    """(datum, set) när varan hör till ett set som inte släppts än, annars None."""
    nu, s = nu or idag(), sortera.enkel(namn)
    for x in SLAPP:
        if x["spel"] == g and x["m"].search(s):
            d = x.get("ja", x["datum"]) if sortera.sprak(s) == "ja" else x["datum"]
            return (d, x["set"]) if date.fromisoformat(d) > nu else None
    return None


# ---- Det som vakten ändå läst ----

class Bok:
    """Samlar förbokningarna under en runda."""

    def __init__(self, minne, nu=None):
        self.minne, self.nu, self.rader, self.kolla, self.osakra = minne or {}, nu or idag(), {}, [], []
        self.sidor, self.hyllor = self.minne.get("sidor", {}), {u for h in self.minne.get("hyllor", {}).values() for u in h.get("adresser", [])}

    def framtid(self, d):
        return bool(d) and date.fromisoformat(d) >= self.nu

    @staticmethod
    def for_tidigt(datum, vet, namn):
        """Skriver butiken en dag före tillverkarens egen släppdag gäller tillverkarens. Prerelease-paket släpps på riktigt tidigare."""
        return bool(vet) and datum < vet[0] and not re.search(r"pre-?re?lease|pre-?rift", namn, re.I)

    def lagg(self, b, v, g, boka, datum="", text="", set_=""):
        """Ligger samma adress redan där gäller den som säger att varan går att boka, och det exakta datumet."""
        gammal = self.rader.get(v["url"])
        if gammal and (gammal["boka"], bool(gammal["datum"])) >= (int(boka), bool(datum)):
            return
        self.rader[v["url"]] = {"spel": g, "namn": v["namn"], "bild": v.get("bild", ""), "pris": v["pris"], "url": v["url"], "butik": b["namn"], "stader": b["stader"], "boka": int(boka), "datum": datum, "text": text, "set": set_, **({"fraga": 1} if b.get("id") in FRAGA else {})}

    def dela(self, b, varor):
        """Plockar ut det som inte släppts än. Det räknas inte som i lager, för det går inte att få hem."""
        for v in varor.values():
            sakert, skrivet = v.pop("fb", None) or (False, "")
            kop, g = v.pop("kop", v["lager"] is True), v.get("spel") or "pokemon"
            vet, (datum, text) = kalender(g, v["namn"], self.nu), datum_ur(skrivet, self.nu, sakert) if skrivet else ("", "")
            sida = self.sidor.get(v["url"])
            if self.framtid(datum) and not self.for_tidigt(datum, vet, v["namn"]):
                pass
            elif vet:  # väntar sig butiken varan senare än släppet gäller butikens egen dag
                datum, text = (sida[2] if sida and not sida[3] and sida[2] > vet[0] else vet[0]), ""
                if skrivet and kop and not sida:
                    self.kolla.append(v["url"])
            elif datum:  # butiken skriver ett datum som redan varit, då är det ingen förbokning längre
                continue
            elif sida and sida[1]:
                v["lager"] = False
                if sida[1] == 2 and (self.framtid(sida[2]) or not sida[2]):
                    self.lagg(b, v, g, kop, sida[2], sida[3])
                elif kop:
                    self.osakra.append((b, {**v, "spel": g, "boka": True}))  # kan få sin dag av de andra butikerna
                continue
            elif not sakert:
                if (skrivet or v["url"] in self.hyllor) and kop and not sida:
                    self.kolla.append(v["url"])
                continue
            v["lager"] = False
            if kop or datum:
                self.lagg(b, v, g, kop, datum, text, vet[1] if vet else "")

    def klart(self, butiker, ilager):
        """Lägger till butikernas egna hyllor, fyller i datum som flera butiker är överens om och ger de färdiga raderna."""
        namn = {b["id"]: b for b in butiker}
        for id, h in self.minne.get("hyllor", {}).items():
            if id not in namn or time.time() - h["tid"] > 4 * 3600:
                continue
            for r in h["rader"]:
                sida, vet = self.sidor.get(r["url"]), kalender(r["spel"], r["namn"], self.nu)
                datum, text = (r["datum"], r["text"]) if self.framtid(r["datum"]) and not self.for_tidigt(r["datum"], vet, r["namn"]) else (vet[0], "") if vet else (sida[2], sida[3]) if sida and self.framtid(sida[2]) else ("", "")
                if r["datum"] and not datum or sida and not sida[1] and not datum:
                    continue
                if r.get("svag") and not datum and not (sida and sida[1] == 2):
                    self.osakra.append((namn[id], r))  # kan få sin dag av de andra butikerna
                    continue
                if r["boka"] or datum:
                    self.lagg(namn[id], r, r["spel"], r["boka"], datum, text, vet[1] if vet else "")
        self._samma_set(ilager)
        ut, finns = [], [(v["butik"], _ordet(v["namn"])) for v in ilager]
        for r in self.rader.values():
            if not r["boka"] and not r["datum"]:
                continue
            if not r["datum"]:  # finns varan redan i lager hos någon annan är butikens text gammal
                o = _ordet(r["namn"])
                if any(b != r["butik"] and o <= x for b, x in finns):
                    continue
            enkelt = re.sub(r"\(\d+ ?(st|pack|packs|kort|boosters?|cards)?\)", " ", rent(r["namn"]), flags=re.I)  # "(36 Packs)" gör den inte till en annan vara
            set_, sp, nyckel = sortera.tolka(enkelt) if r["spel"] == "pokemon" else spel.tolka(r["spel"], enkelt)
            typ = spel.typ(r["namn"]) if r["spel"] != "pokemon" else _poktyp(r["namn"])
            ut.append({**r, "namn": rent(r["namn"] if r["spel"] == "pokemon" else spel.kortnamn(r["spel"], r["namn"])), "typ": typ, "set": r["set"] or (set_ if r["spel"] in ("pokemon", "onepiece") and set_ not in sortera.SERIER else ""), "sprak": sp, "nyckel": nyckel, "kr": _tal(r["pris"])})
        grupper = {}
        for r in ut:
            if r["nyckel"] and r["kr"] and r["boka"]:
                grupper.setdefault(r["nyckel"], []).append(r)
        for g in grupper.values():
            sortera.jamforbara(g)  # samma skydd mot fel som i lagret: priser långt från de andras räknas inte
            jfr = [r for r in g if r.pop("jfr", None)]
            if len({r["butik"] for r in jfr}) > 1:
                min(jfr, key=lambda r: r["kr"])["lagst"] = 1
        return sorted(ut, key=lambda r: (r["datum"] or "9999", r["spel"], r["set"], r["typ"], r["kr"]))

    def _samma_set(self, ilager):
        """Står setet med samma dag hos minst två butiker gäller den även där butiken inte skrivit något datum. Finns setet redan i lager
        hos flera butiker är det släppt, och då kan en senare dag gälla en enda vara."""
        fraser = {}
        for r in self.rader.values():
            f = fras(r["spel"], r["namn"]) if r["datum"] and not r["text"] and not r["set"] else ""
            if f:
                fraser.setdefault((r["spel"], f), {}).setdefault(r["datum"], set()).add(r["butik"])
        for (g, f), dagar in fraser.items():
            if len({b for s in dagar.values() for b in s}) < 2 or len({v["butik"] for v in ilager if (v.get("spel") or "pokemon") == g and i_namn(f, g, v["namn"])}) > 1:
                continue
            dag = max(dagar, key=lambda d: (len(dagar[d]), d))
            visas = f.upper() if re.fullmatch(r"[a-z]+\d\d", f) else " ".join(o if o in ("of", "the", "and", "to") and i else o[:1].upper() + o[1:] for i, o in enumerate(f.split()))
            for b, r in self.osakra:
                if r["spel"] == g and self.framtid(dag) and i_namn(f, g, r["namn"]):
                    self.lagg(b, r, g, r["boka"], dag)
            for r in self.rader.values():
                if r["spel"] == g and i_namn(f, g, r["namn"]):
                    r["set"] = r["set"] or visas
                    if not r["datum"]:
                        r["datum"] = dag


def _ordet(namn):
    return {o for o in re.split(r"[^a-z0-9]+", sortera.enkel(namn)) if len(o) > 1} - {"pokemon", "tcg", "the", "booster", "box", "display", "pack", "deck", "starter", "1st", "edition", "eng", "engelsk", "forbokning", "forhandsbokning", "sealed", "original"}


def rent(namn):
    """Ordet förhandsbokning behöver inte stå i varans namn när hela fliken handlar om det."""
    ut = re.sub(rf"[\s–|:*-]*[(\[]?\*?\b(?:{ORD.pattern})\w*\*?[)\]]?[\s–|:*-]*", " ", " " + namn + " ", flags=re.I).strip(" -–|:*")
    return re.sub(r"\s{2,}", " ", ut) if len(ut) > 5 else namn


def _poktyp(namn):
    import vakt
    return vakt.typ(namn)


def _tal(pris):
    import vakt
    return vakt.tal(pris)


def nya(rader, lage, nu):
    """Vad som ska plinga: det som går att boka nu men inte gjorde det förra gången. En butik som är ny här plingar inte första rundan."""
    forsta, butiker, ut = not lage, set(lage.get("butiker", [])), []
    varor = {u: x for u, x in lage.get("varor", {}).items() if nu - x[2] < 14 * 86400}  # det som varit borta två veckor glöms
    for r in rader:
        x = varor.get(r["url"])
        if r["boka"] and not (x and x[1]) and not forsta and r["butik"] in butiker and nu - (x[3] if x else 0) > 6 * 3600:
            ut.append(r)
        varor[r["url"]] = [x[0] if x else int(nu), r["boka"], int(nu), int(nu) if r in ut else x[3] if x else 0]
        r["sedd"] = varor[r["url"]][0]
    borta = {r["url"] for r in rader}
    for u, x in varor.items():
        if u not in borta and nu - x[2] > 5400:  # borta i en och en halv timme: kommer den tillbaka är det en ny chans
            x[1] = 0
    return ut, {"butiker": sorted(butiker | {r["butik"] for r in rader}), "varor": varor}


def larm(rader, butiker, nu):
    """Ett larm per butik och kortspel. Dagen står i namnet, så att den syns i alla versioner av appen."""
    namn, ut = {b["namn"]: b for b in butiker}, []
    for but, g in sorted({(r["butik"], r["spel"]) for r in rader}):
        b, har = namn[but], [r for r in rader if (r["butik"], r["spel"]) == (but, g)]
        ut.append({"id": f"{b['id']}-forbok-{g}-{int(nu)}", "tid": int(nu * 1000), "butik": f"{but}, förbokning", "rubrik": f"Förboka hos {but}", "plats": "Skicka en förfrågan till butiken" if b["id"] in FRAGA else "Går att förhandsboka nu", "stader": b["stader"], "nat": True, "annons": False, "forbok": 1,
                   **({} if g == "pokemon" else {"spel": g}), "varor": [{**({} if g == "pokemon" else {"spel": g}), "namn": r["namn"] + (f" (släpps {dagnamn(r['datum'])})" if r["datum"] and not r["text"] else ""), "typ": r["typ"],
                                                                        "bild": r["bild"], "pris": r["pris"], "url": r["url"], "set": r["set"], "sprak": r["sprak"], "nyckel": ""} for r in har[:25]]})
    return ut


def dagnamn(d):
    d = date.fromisoformat(d)
    return f"{d.day} {'januari februari mars april maj juni juli augusti september oktober november december'.split()[d.month - 1]}"


def skriv(mapp, bok, butiker, ilager):
    """forbok.json till appen och hemsidan, och larmen för det som precis öppnat."""
    las = lambda f, tomt: json.loads((mapp / f).read_text("utf-8")) if (mapp / f).exists() else tomt
    spara = lambda f, d: (mapp / f).write_text(json.dumps(d, ensure_ascii=False, separators=(",", ":")), "utf-8")
    nu, rader = time.time(), bok.klart(butiker, ilager)
    fore = las("forbok.json", {}).get("varor", [])
    if len(fore) > 40 and len(rader) < len(fore) / 2:
        print(f"::warning::Bara {len(rader)} förbokningar mot {len(fore)} förra gången, behåller de gamla")
        return
    ny, lage = nya(rader, las("forboklage.json", {}), nu)
    for l in larm(ny, butiker, nu):
        f = "spellarm.json" if l.get("spel") else "larm.json"
        d = las(f, {"larm": []})
        d["larm"].insert(0, l)
        spara(f, d)
    spara("forbok.json", {"kollat": int(nu * 1000), "varor": rader, "lankar": [{**x, **({"spel": {g: f"https://alphaspel.se/{h}/upcoming/" for h, g in ALFA.items() if g != "ovriga"}} if x["namn"] == "Alphaspel" else {})} for x in LANKAR]})
    spara("forboklage.json", lage)
    spara("forbokkolla.json", sorted(set(bok.kolla)))
    print(f"Förbokningar: {sum(r['boka'] for r in rader)} går att boka, {sum(not r['boka'] for r in rader)} kommer snart, {len({r['butik'] for r in rader})} butiker, {len(ny)} nya, {len(set(bok.kolla))} att titta närmare på")


# ---- Butikernas egna förbokningshyllor, var för sig en gång i halvtimmen ----

def las_sida(html, nu=None):
    """[säger sidan att det är en förhandsbokning, datum, text]. 2 = ja, 1 = går inte att få hem nu men ingen dag framåt, 0 = nej."""
    from bs4 import BeautifulSoup
    nu, soppa = nu or idag(), BeautifulSoup(html, "html.parser")
    sakert = bool(re.search(r'availability"?\s*[:=]\s*"[^"]*PreOrder', html))
    for knapp in soppa.select("form[action*='/cart/add'] button, form[action*='/cart/add'] input, button[name=add], .add-to-cart"):
        sakert = sakert or bool(ORD.search(f"{knapp.get_text(' ')} {knapp.get('value', '')}"))
    for x in soppa(["script", "style", "noscript", "svg", "nav", "header", "footer"]):
        x.decompose()
    text = VERB.sub(" ", re.sub(r"\s+", " ", (soppa.find("main") or soppa.body or soppa).get_text(" ", strip=True)))[:4000]
    sakert = sakert or bool(STARK.search(text))
    datum, om = datum_ur(text, nu, sakert)
    if datum and date.fromisoformat(datum) >= nu:
        return [2, datum, om]
    if re.search(r"skickas efter släpp|innan du förhandsbokar", text, re.I):  # Nerdbutiken skriver det på allt de beställer hem
        return [1, "", ""]
    return [(1 if datum else 2) if sakert else 0, "", ""]


def _rad(g, v, boka, datum="", text="", svag=False):
    return {"namn": v["namn"], "bild": v.get("bild", ""), "pris": v["pris"], "url": v["url"], "spel": g, "boka": bool(boka), "datum": datum, "text": text, **({"svag": 1} if svag else {})}


def vilket_spel(namn, grupp="", standard=""):
    """Kortspelet, om varan är ett oöppnat kortpaket. Samma filter som i lagret."""
    import vakt
    g = spel.vilket(namn, grupp) or (standard if not spel._ANNAT.search(namn) else "")
    if not g and vakt.pokemon({"bara": "pok[eé]mon"}, namn, grupp):
        g = "pokemon"
    if g == "pokemon":
        return g if vakt.MED.search(namn) and not vakt.UTAN.search(re.sub(r"^pok[eé]mon( tcg)?\W*", "", namn, flags=re.I)) else ""
    return g if g and spel.duger(namn) else ""


# Butiker som tar förhandsbokningar men inte vill bli lästa av ett program. Dem länkar vi till i stället.
# Alphaspel visar en robotkontroll och Playoteket skriver i robots.txt att bara sökmotorerna får läsa.
LANKAR = [{"namn": "Alphaspel", "url": "https://alphaspel.se/947-kortspel/", "om": "Har förhandsbokningar för nästan alla kortspel. Välj kortspel och sedan Kommande."},
          {"namn": "Playoteket", "url": "https://playoteket.com/451-foerhandsboka", "om": "Har en egen sida för förhandsbokningar."}]
# Här skickar man en förfrågan och betalar först när butiken sagt ja. Det står på varan, så att ingen tror att den är bokad direkt.
FRAGA = {"monmon"}
# Läsaren finns kvar till den dag Alphaspel släpper in oss. Då räcker det att lägga butiken i butiker.json.
ALFA = {"1762-pokemon-tcg": "pokemon", "1760-magic-the-gathering": "magic", "3959-one-piece-card-game": "onepiece", "4544-star-wars-unlimited-ccg": "starwars", "3141-flesh-and-blood-tcg": "fab", "4447-disney-lorcana": "lorcana",
        "7964-riftbound-league-of-legends-tcg": "riftbound", "1763-yu-gi-oh": "yugioh", "5073-gundam-card-game": "gundam", "3153-digimon-card-game": "digimon", "1791-wei-schwarz-ccg": "weiss", "3166-dragon-ball-super-card-game": "dragonball",
        "2312-final-fantasy-tcg": "finalfantasy", "9522-cyberpunk-tcg": "cyberpunk", "9705-palworld-tcg": "palworld", "10010-naruto-card-game": "naruto", **{k: "ovriga" for k in (
            "1764-cardfight-vanguard-tcg", "9661-hellbreak-tcg", "9690-echoes-of-astra-tcg", "9935-jurassic-park-tcg", "4462-shadowverse-evolve", "6879-godzilla-card-game", "6871-hololive-official-card-game", "3971-grand-archive-tcg", "3999-sorcery-contested-realm-tcg", "2947-keyforge")}}


def alphaspel(hamta, vila):
    from bs4 import BeautifulSoup
    ut = {}
    for hylla, standard in ALFA.items():
        soppa = BeautifulSoup(hamta(f"https://alphaspel.se/{hylla}/upcoming/"), "html.parser")
        for p in soppa.select("div.product"):
            a, namn, knapp = p.find("a", href=True), re.sub(r"\s+", " ", p.select_one(".product-name").get_text(" ", strip=True)), p.select_one(".add-to-cart")
            lage, pris, bild = p.select_one(".stock").get_text(" ", strip=True), p.select_one(".price .price") or p.select_one(".price"), p.find("img", src=True)
            g = spel.vilket(namn) or standard
            if vilket_spel(namn, standard=g) != g or _tal(pris.get_text()) <= 0:
                continue
            datum, text = datum_ur(lage, fram=330)
            rad = {"namn": namn, "bild": urllib.parse.urljoin("https://alphaspel.se/", bild["src"]) if bild else "", "pris": _kronor(pris.get_text()), "url": urllib.parse.urljoin("https://alphaspel.se/", a["href"])}
            ut[rad["url"]] = _rad(g, rad, knapp and "Boka" in knapp.get_text() and "disabled" not in knapp.get("class", []), datum, text)
        time.sleep(vila)
    return list(ut.values())


def sfbok(hamta, vila):
    from bs4 import BeautifulSoup
    ut, m = {}, re.compile(r"^/sv/spel/samlarkortspel-tcg-ccg/(?:[^/]+/)?\d+/")
    for sida in range(1, 7):
        try:
            soppa = BeautifulSoup(hamta(f"https://www.sfbok.se/sv/spel/samlarkortspel-tcg-ccg?page={sida}"), "html.parser")
        except urllib.error.HTTPError as e:
            if e.code == 404 and sida > 1:
                break
            raise
        for a in soppa.find_all("a", href=m):
            kort = a
            while kort.parent is not None and len({x["href"] for x in kort.parent.find_all("a", href=m)}) < 2:
                kort = kort.parent
            text, bild = re.sub(r"\s+", " ", kort.get_text(" ", strip=True)), kort.find("img", alt=True)
            namn, pris = (bild or {}).get("alt", "").strip(), re.search(r"Pris\s*:\s*([\d \u00a0]+)\s*kr", text)
            g = vilket_spel(namn) if namn and pris else ""
            if not g or "Kommande" not in text:
                continue
            datum, om = datum_ur(text)
            import vakt
            ut[a["href"]] = _rad(g, {"namn": namn, "bild": vakt.bildlank(bild, "https://www.sfbok.se/"), "pris": _kronor(pris[1]), "url": "https://www.sfbok.se" + a["href"]}, "Förboka" in text, datum, om, svag=not datum)
        time.sleep(vila)
    return list(ut.values())


def wobg(hamta, vila):
    """World of Board Games skriver "Boka" men inget datum. Raden visas när dagen är känd från annat håll."""
    from bs4 import BeautifulSoup
    ut = []
    for p in BeautifulSoup(hamta("https://www.worldofboardgames.com/kommande/"), "html.parser").select("div.product-item"):
        a, pris, bild = next((a for a in p.find_all("a", href=True) if a.get_text(strip=True) and "preorder.php" not in a["href"]), None), p.find("strong"), p.find("img", src=re.compile("product_images"))
        namn = (a.get("title") or a.get_text(" ", strip=True)) if a else ""
        g = vilket_spel(namn) if namn and pris else ""
        if g:
            ut.append(_rad(g, {"namn": namn, "bild": bild["src"] if bild else "", "pris": _kronor(pris.get_text()), "url": a["href"]}, bool(p.find("a", href=re.compile(r"preorder\.php"))), svag=True))
    return ut


def bangerpack(hamta, vila):
    """Bangerpack visar vad som är på väg men säljer det inte i förväg."""
    from bs4 import BeautifulSoup
    ut = []
    for p in BeautifulSoup(hamta("https://bangerpack.se/kommer-snart"), "html.parser").select("[data-product-id][data-s-title]"):
        a, bild, namn = p.find("a", href=True), p.find("img", class_="bp-prod-img"), p["data-s-title"]
        g = vilket_spel(namn)
        if g and _tal(p.get("data-s-price", "")) > 0:
            ut.append(_rad(g, {"namn": namn, "bild": bild["src"] if bild else "", "pris": _kronor(p["data-s-price"]), "url": urllib.parse.urljoin("https://bangerpack.se/", a["href"])}, False, svag=True))
    return ut


def monmon(hamta, vila, b):
    """Sidan är tom mellan släppen. Ser den ut på ett nytt sätt ska det synas i loggen, inte tolkas som tomt."""
    import vakt
    from bs4 import BeautifulSoup
    url = "https://monmon.se/forbestall"
    html, ut = hamta(url), []
    soppa = BeautifulSoup(html, "html.parser")

    def text(vag):
        """All text i varans egen ruta."""
        kort = soppa.find("a", href=lambda h: h and urllib.parse.urlsplit(h).path == vag)
        while kort and kort.parent is not None and len({a["href"] for a in kort.parent.find_all("a", href=re.compile(r"^(https://monmon\.se)?/(produkt|forbestall)/"))}) < 2 and kort.parent.name not in ("main", "body"):
            kort = kort.parent
        return re.sub(r"\s+", " ", kort.get_text(" ", strip=True)) if kort else ""
    for v in vakt.varor_html(html, {**b, "url": url, "bara": "", "lank": r"^/(?:produkt|forbestall)/[^/]+$"}).values():
        g = vilket_spel(v["namn"])
        if g and v["pris"]:
            om = text(urllib.parse.urlsplit(v["url"]).path)
            ut.append(_rad(g, v, not vakt.SLUTSALD.search(om), *datum_ur(om)))
    if not ut and "Inga förbeställningar just nu" not in html:
        raise ValueError("förbeställningarna går inte att tolka, sidan ser ut på ett nytt sätt")
    return ut


monmon.b = True


def sida_html(url, saker=True, lank=None):
    """En vanlig sida som butiken själv kallar förhandsbokningar."""
    def f(hamta, vila, b):
        import vakt
        ut = []
        for v in vakt.varor_html(hamta(url), {**b, "url": url, "bara": "", **({"lank": lank} if lank else {})}).values():
            g = vilket_spel(v["namn"])
            if g and v["pris"]:
                d, t = datum_ur((v.get("fb") or [0, ""])[1])
                ut.append(_rad(g, v, v.get("kop"), d, t, svag=not saker))
        return ut
    f.b = True
    return f


# id: (läsare, så många timmar mellan besöken)
EGNA = {"alphaspel": (alphaspel, .4), "sfbok": (sfbok, .9), "wobg": (wobg, 1.9), "bangerpack": (bangerpack, 11), "swepoke": (sida_html("https://www.swepoke.se/pre-order-pokemon", lank=r"^/(?!pre-order|sidor)[^/?#]+/[^?#]*[a-z0-9]-[a-z0-9]+-[^/?#]+$"), .4), "coolcard": (sida_html("https://www.coolcard.se/category/forkopsprodukter"), .4),
        "mysteryshack": (sida_html("https://mysteryshack.se/products/forbokning"), .9), "shinycards": (sida_html("https://www.shinycards.se/forhandsboka"), .9), "monmon": (monmon, .4)}


def shopify(b, minne, hamta, vila):
    """Hyllorna som en Shopifybutik kallar förhandsbokning letas upp en gång om dagen och läses varje gång."""
    import vakt
    rot, m = "https://" + urllib.parse.urlsplit(b["url"]).netloc, minne.setdefault("kol", {}).get(b["id"], {})
    if time.time() - m.get("tid", 0) > 20 * 3600:
        hyllor = []
        for sida in range(1, 5):
            alla = json.loads(hamta(f"{rot}/collections.json?limit=250&page={sida}"))["collections"]
            hyllor += [c["handle"] for c in alla if HYLLA.search(c["handle"]) or HYLLA.search(c["title"])]
            time.sleep(vila)
            if len(alla) < 250:
                break
        m = minne["kol"][b["id"]] = {"tid": int(time.time()), "hyllor": hyllor[:10]}
    ut = {}
    for h in m["hyllor"]:
        try:
            varor = json.loads(hamta(f"{rot}/collections/{urllib.parse.quote(h)}/products.json?limit=250"))["products"]
        except urllib.error.HTTPError as e:
            if e.code == 404:
                continue
            raise
        for p in varor:
            taggar = p.get("tags") or []
            g = vilket_spel(p["title"], "|".join([p.get("vendor") or "", p.get("product_type") or "", *(taggar if isinstance(taggar, list) else taggar.split(","))]))
            if not g:
                continue
            v = vakt.rad_shopify(p, rot)
            sakert, text = v.pop("fb", None) or (False, "")
            if v["pris"]:
                d, t = datum_ur(text, sakert=sakert) if text else ("", "")
                ut[v["url"]] = _rad(g, v, v["kop"], d, t, svag=not sakert)
        time.sleep(vila)
    return list(ut.values())


def _kronor(t):
    import vakt
    return vakt.kronor(vakt.tal(t))


def main(mapp, kolla=None):
    import vakt
    mapp, nu = Path(mapp), time.time()
    fil = mapp / "minne.json"
    minne = json.loads(fil.read_text("utf-8")) if fil.exists() else {}
    butiker = {b["id"]: b for b in json.loads((HAR / "butiker.json").read_text("utf-8"))}
    hyllor, vilar = minne.setdefault("hyllor", {}), minne.setdefault("vila", {})
    minne["hyllor"] = hyllor = {k: h for k, h in hyllor.items() if k in butiker}

    def hylla(id):
        b, gammal = butiker[id], hyllor.get(id, {})
        las, timmar = EGNA.get(id, (None, .4))
        if vilar.get(id, 0) > nu or nu - gammal.get("tid", 0) < timmar * 3600:
            return
        try:
            rader = shopify(b, minne, vakt.hamta, b.get("vila", 2.2)) if not las else las(vakt.hamta, 2.2, b) if getattr(las, "b", False) else las(vakt.hamta, 2.2)
            hyllor[id] = {"tid": int(time.time()), "rader": rader, "adresser": [r["url"] for r in rader]}
            if rader:
                print(f"{b['namn']}: {len(rader)} på förbokningshyllan, {sum(r['boka'] for r in rader)} går att boka")
        except Exception as e:
            print(f"::warning::{b['namn']}: {e}")
            if getattr(e, "code", 0) in (403, 429):
                vilar[id] = int(time.time()) + getattr(e, "vila", 3600)

    with ThreadPoolExecutor(20) as p:
        list(p.map(hylla, [id for id, b in butiker.items() if id in EGNA or b["typ"] == "shopify"]))
    # Varor som antyder att de är förbokningar men inte säger när. Varans egen sida läses, högst var tredje dag.
    sidor, ko = minne.setdefault("sidor", {}), {}
    for u in dict.fromkeys([*(json.loads(Path(kolla).read_text("utf-8")) if kolla and Path(kolla).exists() else []),
                            *(r["url"] for id, h in hyllor.items() if id not in EGNA for r in h["rader"] if r["boka"] and not r["datum"] and not kalender(r["spel"], r["namn"]))]):
        s = sidor.get(u)
        if not s or nu - s[0] > (24 if s[1] == 2 and not s[2] else 72) * 3600:
            ko.setdefault(urllib.parse.urlsplit(u).netloc, []).append(u)

    def titta(adresser):
        for u in adresser[:45]:
            try:
                sidor[u] = [int(time.time()), *las_sida(vakt.hamta(u))]
            except Exception as e:
                if getattr(e, "code", 0) in (403, 429):
                    return print(f"::warning::{u}: {e}")
            time.sleep(2.2)
    with ThreadPoolExecutor(20) as p:
        list(p.map(titta, ko.values()))
    for u in [u for u, s in sidor.items() if nu - s[0] > 10 * 86400]:
        del sidor[u]
    minne["tid"] = int(time.time())
    fil.write_text(json.dumps(minne, ensure_ascii=False, separators=(",", ":")), "utf-8")
    print(f"{len(hyllor)} butiker lästa, {sum(len(h['rader']) for h in hyllor.values())} rader, {sum(min(len(x), 45) for x in ko.values())} varusidor lästa nu, {len(sidor)} i minnet")


if __name__ == "__main__":
    sys.modules.setdefault("forbok", sys.modules[__name__])
    main(*sys.argv[1:3])
