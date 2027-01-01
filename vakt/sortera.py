"""Förstår vad en vara är av dess namn: set, språk och vilka andra butiker som säljer exakt samma sak.

Hellre osäker än fel. Allt i namnet som inte känns igen måste vara lika hos båda butikerna för att varorna ska räknas som samma.
"""
import json, re, unicodedata
from pathlib import Path
from statistics import median

# Bara på engelska. Står inget språk i namnet är de engelska.
ENG = """Prismatic Evolutions|Destined Rivals|Journey Together|Surging Sparks|Stellar Crown|Shrouded Fable|Twilight Masquerade|Temporal Forces|Paldean Fates|Paradox Rift
Obsidian Flames|Paldea Evolved|Crown Zenith|Silver Tempest|Lost Origin|Astral Radiance|Brilliant Stars|Fusion Strike|Celebrations|Evolving Skies|Chilling Reign|Battle Styles
Shining Fates|Vivid Voltage|Champion's Path|Darkness Ablaze|Rebel Clash|Cosmic Eclipse|Hidden Fates|Unified Minds|Unbroken Bonds|Team Up|Lost Thunder|Dragon Majesty|Celestial Storm
Forbidden Light|Ultra Prism|Crimson Invasion|Shining Legends|Burning Shadows|Guardians Rising|Phantasmal Flames|Ascended Heroes|Perfect Order|Chaos Rising|Pitch Black|Delta Reign|Flowing Fists|Pokemon GO""".replace("\n", "|").split("|")
# Säljs på flera språk under samma namn, eller bara i Asien. Då måste språket stå i namnet.
FLER = """30th Celebration|Black Bolt|White Flare|151|First Partner|Storm Emeralda|Abyss Eye|Aura Seeker|Ninja Spinner|Munikis Zero|Nihil Zero|Mega Dream|Inferno X|Mega Brave|Mega Symphonia|Glory of Team Rocket|Battle Partners
Heat Wave Arena|Terastal Festival|Super Electric Breaker|Paradise Dragona|Stellar Miracle|Night Wanderer|Mask of Change|Crimson Haze|Cyber Judge|Wild Force|Shiny Treasure|Future Flash|Ancient Roar|Raging Surf
Ruler of the Black Flame|Snow Hazard|Clay Burst|Triplet Beat|VSTAR Universe|Paradigm Trigger|Incandescent Arcana|Lost Abyss|Dark Phantasma|Space Juggler|Time Gazer|Battle Region|Star Birth|VMAX Climax|Eevee Heroes
Terastal Grand Gathering|Gem Pack|Dark Crystal Blazing|Stellar Crystal|Chasing Glory Together|Blade Awakening|Brilliant Fantasy|Triple Beat|Fearless Terastal""".replace("\n", "|").split("|")
# Nya set lär sig Packtown själv, se lar_set.py. De räknas som FLER: språket måste stå i namnet innan priserna jämförs. Hellre osäker än fel.
NYA = Path(__file__).with_name("nya_set.json")
if NYA.exists():
    FLER += [n for n in json.loads(NYA.read_text("utf-8")) if n not in ENG + FLER]
SERIER = ["Mega Evolution", "Scarlet & Violet", "Sword & Shield", "Sun & Moon"]  # också namnet på seriens första set
KODER = {"me02": "Phantasmal Flames", "me2.5": "Ascended Heroes", "me025": "Ascended Heroes", "me03": "Perfect Order", "me04": "Chaos Rising", "me05": "Pitch Black", "me06": "Delta Reign",
         "sv02": "Paldea Evolved", "sv03": "Obsidian Flames", "sv04": "Paradox Rift", "sv4.5": "Paldean Fates", "sv05": "Temporal Forces", "sv06": "Twilight Masquerade", "sv6.5": "Shrouded Fable",
         "sv07": "Stellar Crown", "sv08": "Surging Sparks", "sv8.5": "Prismatic Evolutions", "sv09": "Journey Together", "sv10": "Destined Rivals"}
# Koder som bara upprepar vilket set det är. Står en annan kod i namnet räknas den som en skillnad.
SAMMA = {"30th Celebration": "m6a", "Storm Emeralda": "m6", "Aura Seeker": "m7", "Abyss Eye": "m5", "Ninja Spinner": "m4", "Munikis Zero": "m3", "Nihil Zero": "m3", "Mega Dream": "m2a", "Inferno X": "m2", "Mega Brave": "m1l", "Mega Symphonia": "m1s",
         "Black Bolt": "sv11b", "White Flare": "sv11w", "Glory of Team Rocket": "sv10", "Heat Wave Arena": "sv9a", "Battle Partners": "sv9", "Terastal Festival": "sv8a", "Super Electric Breaker": "sv8", "Paradise Dragona": "sv7a", "Stellar Miracle": "sv7",
         "Night Wanderer": "sv6a", "Mask of Change": "sv6", "Crimson Haze": "sv5a", "Cyber Judge": "sv5m", "Wild Force": "sv5k", "Shiny Treasure": "sv4a", "Future Flash": "sv4m", "Ancient Roar": "sv4k", "Raging Surf": "sv3a", "Ruler of the Black Flame": "sv3",
         "151": "sv2a", "Snow Hazard": "sv2p", "Clay Burst": "sv2d", "Triplet Beat": "sv1a", "VSTAR Universe": "s12a", "Paradigm Trigger": "s12", "Incandescent Arcana": "s11a", "Lost Abyss": "s11", "Dark Phantasma": "s10a", "Space Juggler": "s10p", "Time Gazer": "s10d",
         "Battle Region": "s9a", "Star Birth": "s9", "VMAX Climax": "s8b", "Eevee Heroes": "s6a"}
FYLLNAD = {"Mega Dream": "ex", "Terastal Festival": "ex", "Shiny Treasure": "ex", "Inferno X": "mega", "Storm Emeralda": "mega", "Ninja Spinner": "mega", "Abyss Eye": "mega", "Aura Seeker": "mega", "Munikis Zero": "mega", "30th Celebration": "mega"}
SPRAK = [("ja", r"\bjapan\w*|\bjpn?\b"), ("ko", r"\bkorean\w*|\bkor?\b"), ("zh", r"\b(forenklad |traditionell )?kinesisk\w*|\b(simplified |traditional |s-)?chinese\b|\b(ch|chn|cn|s-?ch)\b"), ("en", r"\bengelsk\w*|\beng?\b|\benglish\b")]
FORM = [("upc", r"(\bupc\b[ (]*)?ultra[ -]?premium[ -]collection( ?\(?upc\)?)?( box)?|\bupc\b( box)?"), ("pcetb", r"pokemon center elite trainer box( etb)?"), ("etb", r"elite trainer box( etb)?|\betb\b"), ("bundle", r"booster bundle( box)?|\bbundle\b"),
        ("case", r"(booster (box|display) )?(sealed )?case"), ("halva", r"half booster box|booster box half"), ("box", r"booster ?(display box|box display|box|display)"),
        ("trepack", r"\b(3|three|tre)[ -]?pack(s)?( booster)?( premium)?( blister)?|triple (booster )?blister"), ("check", r"(premium )?(booster )?checklane( blister)?( ?pack)?"),
        ("slim", r"slim booster( ?pack(et)?)?"), ("sleeved", r"sleeved booster( ?pack(et)?)?"), ("pack", r"\b1 booster\b|booster ?(pack(et|s)?|paket)?")]
DAGNATT = {"espeon": "day", "umbreon": "night"}  # de två lådorna i 30th Celebration har två namn var
SKRAP = r"\b(pokemon|tcg|trading card game|sealed|serien|the|and|och|series)\b"


def enkel(s):
    s = "".join(c for c in unicodedata.normalize("NFD", s) if not unicodedata.combining(c)).lower().replace("’", "'")
    return s.replace("evolutions, me", "evolution me").replace("mega evolutions", "mega evolution")


# Andra sätt att skriva samma set, som butikerna använder. Bara sådant som inte kan betyda något annat bland Pokémonkort.
SKRIVS = [(re.compile(a), b) for a, b in (
    (r"\b(sword & shield|scarlet & violet) \d{1,2}(\.\d)?(?=[:,])", r"\1"), (r"\bcelebrations - 30th\b", "30th celebration"), (r"\b30(th|:th|-ars?)?[ -]+(anniversary|aniversary|annivers\w*)([ :-]+celebrations?)?\b", "30th celebration"), (r"\b30th\b(?! celebration)", "30th celebration"),
    (r"\bstorm es?m[ea]ralda?\b", "storm emeralda"), (r"\bterastral\b", "terastal"), (r"\bterastal fest\b", "terastal festival"), (r"\bmega: (?=dream\b|symphonia\b|brave\b|nihil\b)", "mega "),
    (r"(?<!class )\bprismatic evolution\b", "prismatic evolutions"), (r"\bprismatic (?=booster bundle|elite trainer|etb\b)", "prismatic evolutions "), (r"\bdestined rivalas\b", "destined rivals"),
    (r"\bphantsmal flames\b", "phantasmal flames"), (r"\bdark crystal blaze\b", "dark crystal blazing"), (r"\binfernox\b", "inferno x"))]


def lika(s):
    """Samma set skrivet på samma sätt, så att 30th ETB hamnar bland de andra 30th Celebration Elite Trainer Box."""
    s = re.sub(r"\*?\s*\bmax(imalt)? \d+( st)?( \w+)? per (hushall|kund|person|order)\b\s*\*?|\(pok\d+[-\w]*\)", " ", s)  # köpgräns och artikelnummer säger inget om varan
    for m, till in SKRIVS:
        s = m.sub(till, s)
    return s


def monster(namn):
    return re.compile(r"\b" + re.sub(r"\\ ", r"[ -]+", re.escape(enkel(namn))).replace(r"\&", "(?:&|and|och)?").replace("(?:&|and|och)?[ -]+", "(?:(?:&|and|och)[ -]+)?") + r"\b")


_ENG, _FLER, _SERIER = ([(n, monster(n)) for n in sorted(l, key=len, reverse=True)] for l in (ENG, FLER, SERIER))


# Namn på set som andra också använder. De räcker inte för att veta att det är Pokémon.
_VANLIGA = {"Celebrations", "Team Up", "Battle Partners", "151", "First Partner", "Lost Thunder"}


def kant_set(namn):
    """Står ett av Pokémons egna set i namnet?"""
    s = enkel(namn)
    return any(m.search(s) for n, m in _ENG + _FLER + _SERIER if n not in _VANLIGA) or bool(re.search(r"\bcsv\d|\bcbb\d|\bcollect 151|\b151 ?c\b|\bstorm es?m[ea]ralda|\b25th anniversary collection|^\W*151 booster|\bblue sky stream|\bfusion arts|\bscarlet ex\b|\bviolet ex\b|\binferno ?x\b|\bshiny star v\b|\bazure shadow|\btemporal forcess", s))


def tolka(namn):
    """(set, språk, nyckel). Nyckeln är tom när varan inte säkert går att jämföra med andra."""
    s = lika(enkel(namn))
    traffar = [(n, m) for n, m in _ENG + _FLER if m.search(s)]
    # "151" kan vara ett antal, och två set i samma namn går inte att reda ut.
    traffar = [(n, m) for n, m in traffar if n != "151" or re.search(r"\b151\b(?! ?(kort|cards|st|pack|/))", s)]
    kod = next(((k, v) for k, v in KODER.items() if re.search(rf"\b{re.escape(k)}\b|\b{re.escape(k.replace('0', '', 1) if re.match('[a-z]+0', k) else k)}\b", s)), None)
    if not traffar and kod:
        traffar = [(kod[1], re.compile(rf"\b{re.escape(kod[0])}\b"))]
    if len(traffar) == 1:
        set_ = traffar[0][0]
    elif not traffar:
        serier = [(n, m) for n, m in _SERIER if m.search(s)]
        set_, traffar = (serier[0][0], serier) if len(serier) == 1 else ("", [])
    else:
        return "", sprak(s), ""
    if not set_:
        return "", sprak(s), ""
    ordnat, sp = s, sprak(s)
    for _, m in SPRAK:
        ordnat = re.sub(m, " ", ordnat)
    ordnat = traffar[0][1].sub(" ", ordnat)
    for n, m in _SERIER:
        ordnat = m.sub(" ", ordnat)
    if kod and kod[1] == set_:
        ordnat = re.sub(rf"\b{kod[0][:2]}0?{re.escape(kod[0][2:].lstrip('0'))}\b", " ", ordnat)
    ordnat = re.sub(r"[^a-z0-9.&'-]+", " ", ordnat)
    form = ""
    for f, m in FORM:
        ny = re.sub(m, " ", re.sub(r"\s+", " ", ordnat), count=1)
        if ny != re.sub(r"\s+", " ", ordnat):
            form, ordnat = f, ny
            break
    if not form:
        return set_, sp, ""
    rester = sorted(t for t in (x.strip("-.'&") for x in re.sub(SKRAP, " ", ordnat).split()) if t)
    bort = {SAMMA.get(set_, ""), FYLLNAD.get(set_, "")} | {k[2:].lstrip("0") for k, v in KODER.items() if v == set_}
    rester = [t for t in rester if t not in bort]
    if form == "box" and (sp == "en" or not sp and (set_ in ENG or set_ in SERIER)) and any(re.fullmatch(r"36(-booster|-pack)?s?", t) for t in rester):  # en engelsk box har alltid 36 paket
        rester = [t for t in rester if not re.fullmatch(r"36(-booster|-pack)?s?|packs?|boosters?|paket|st", t)]
    if form == "box":  # "Display / Booster box" är samma sak sagd två gånger
        rester = [t for t in rester if t != "display"]
    if form == "etb":
        rester = [t for t in rester if t not in ("9", "pack")] if {"9", "pack"} <= set(rester) else rester  # antalet paket i lådan är alltid detsamma
    if form == "upc":
        rester = [t for t in rester if t not in ("ex", "pack", "packs", "boosters", "30") or set_ != "30th Celebration"]
        if set_ == "30th Celebration":
            rester = sorted({DAGNATT.get(t, t) for t in rester})
    if not sp and (set_ in ENG or (set_ in SERIER and not rester) or form in ("etb", "pcetb", "bundle", "trepack", "check", "upc")):
        sp = "en"  # de produkterna finns bara på engelska
    if not sp:
        return set_, "", ""
    return set_, sp, "|".join([set_, sp, form, *rester])


def sprak(s):
    traff = [k for k, m in SPRAK if re.search(m, s)]
    return traff[0] if len(traff) == 1 else ""


def marke(varor):
    """Lägger till set, språk och nyckel. jfr sätts där minst två butiker säljer exakt samma sak till rimligt lika pris."""
    grupper = {}
    for v in varor:
        v.pop("jfr", None)
        v["set"], v["sprak"], v["nyckel"] = tolka(v["namn"])
        if v["nyckel"] and v.get("kr"):
            grupper.setdefault(v["nyckel"], []).append(v)
    for g in grupper.values():
        jamforbara(g)
    return varor


def jamforbara(g):
    """Märker varorna i en grupp med samma nyckel, om minst två butiker har dem."""
    mitt = median(v["kr"] for v in g)
    lagst, hogst = (.6, 1.8) if "|s-" in g[0].get("nyckel", "") else (.5, 2.5)  # snävare för nycklarna från lika.py, där är priserna jämnare
    # Avviker priset mer än så är det troligen något annat som bara heter likadant.
    g = [v for v in g if mitt * lagst <= v["kr"] <= mitt * hogst]
    if len({v["butik"] for v in g}) > 1:
        for v in g:
            v["jfr"] = 1
