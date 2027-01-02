"""Sportkort: hockey, fotboll och de andra sporterna.

Samma regel som för kortspelen: hellre utelämna en vara än visa fel. Bara oöppnade paket, boxar och tins, inga enstaka kort.
"Football" är det svåra. På svenska butikers hyllor är det ibland fotboll och ibland amerikansk fotboll, se vilket().
"""
import re

NAMN = {"hockey": "Hockeykort", "fotboll": "Fotbollskort", "sport": "Andra sportkort"}
# Samma tillverkare gör kort om film, serier och spel. Det är inte sport.
_INTE = re.compile(r"marvel|\bdc\b|batman|superman|spider-?man|avengers|x-men|transformers|star wars|disney|pixar|dune\b|pok[eé]mon|one ?piece|magic|minecraft|harry potter|mumin|moomin|brainrot|turtles|super mario|dragon ?ball|naruto|"
                   r"hot wheels|garbage pail|stranger things|wednesday|barbie|godzilla|lorcana|yu-?gi|\balien\b|james bond|\b007\b|sonic|fortnite|\bbluey\b|wonder woman|hello kitty|sanrio|rick and morty|jurassic|ghostbusters|cobra kai|lord of the rings|witcher|\bnasa\b|taylor swift|ferengi|star trek|"
                   r"tv-?spel|playstation|\bps[2345]\b|\bxbox|nintendo|\bwii\b|\bpc\b|switch|subbuteo|lego|funko|\bpop!?\b|minix|figur|monopol|pussel|puzzle|kortlek\b|playing cards|mugg|bordshockey|bordsspel|brädspel|stiga|streethockey|streetsurf|\bboll(ar)?\b|strl|\bklubba|mål(vakt|bur)|leksaksbil|radiostyrd|racerbil", re.I)
_NHLLAG = r"kraken|bruins|red wings|new york rangers|maple leafs|canadiens|blackhawks|oilers|penguins|canucks|flyers|avalanche|golden knights|islanders|capitals|connor bedard|gretzky"
_HOCKEY = re.compile(r"hockey|\bnhl\b|\bpwhl\b|\bshl\b|\bahl\b|\bkhl\b|\bchl\b(?! (drx|mma))|o-?pee-?chee|\bopc\b(?![- ]?\d)|young guns|sportzoo|\belitset\b|tim hortons|parkhurst|be a player|in the game|upper deck\W+(?:(?:\d+|hobby|retail)\W+)*"
                     r"(?:series|s[12]\b|mvp|artifacts|allure|ice\b|spx?\b|sp authentic|credentials|synergy|trilogy|ultimate|stature|extended|the cup|premier|engrained|black diamond|clear cut|compendium|skybox|metal universe|fleer|honor roll|signature legends|tribute|flair|overtime|full force|splendor|portfolio|star rookies|team canada|usa team|world juniors|national hockey)|" + _NHLLAG, re.I)
_KLUBB = (r"manchester|\bman\.? (city|utd|united)\b|(?<!hidden )arsenal|liverpool|chelsea|tottenham|newcastle|aston villa|west ham|everton|celtic|rangers fc|barcelona|\bbarça|real madrid|atl[eé]tico|bayern|dortmund|\bbvb\b|leverkusen|juventus|\bmilan\b|\binter (milan|miami)|napoli|as roma|paris saint|\bpsg\b|paris sg|ajax|benfica|sporting cp|fc porto|galatasaray|"
          r"flamengo|boca juniors|\baik\b|hammarby|malmö ff|ifk göteborg|djurgården|internazionale|argentina|brasil|brazil|portugal|messi|ronaldo|mbapp[eé]|yamal|maradona|pel[eé]\b|zlatan|neymar|haaland")
_FOTBOLL = re.compile(r"fotboll(?!s-?automat)|soccer|\buefa\b|\bucc\b|\bucl\b|\buwcl\b|champions league|club competitions|europa league|premier league|\bepl\b|la ?liga|bundesliga|serie a\b|ligue 1|eredivisie|\bfifa\b|match attax(?!.*(formula|\bf1\b|ufc|nba|wwe))|adrenalyn|megacracks|\beuro ?(20\d\d|\d\d)\b|world cup|\bvm[ -]?(20)?\d\d\b|copa am[eé]rica|nations league|"
                      r"\bmls\b|\bnwsl\b|allsvensk|damallsvensk|superliga|eliteserien|k league|j\.? ?league|saudi|futera|\bdaka\b|club legacyz|road to (fifa|uefa|world|euro)|\bwsl\b|\bu-?21\b|\bcalcio|calciatori|" + _KLUBB, re.I)
_SPORT = re.compile(r"\bnba\b|\bwnba\b|basket|\bnfl\b|amerikansk fotboll|american football|super bowl|\bncaa\b|\bufc\b|\bmma\b|formul[ae] ?(1|one)|\bf1\b|turbo attax|\bmlb\b|baseball|baseboll|\bbowman\b|allen (&|and) ginter|\bgypsy queen\b|\bwwe\b|\baew\b(?!.*njpw)|wrestling|tennis|\bgolf|\bpga\b|\bliv\b|nascar|motogp|boxing|boxning|olympic|olympisk|goodwin|multi-?sport|cricket|rugby|handboll|innebandy|friidrott|sports illustrated|sportkort|world of sports|\bpfl\b|season review|williams racing|mclaren|aston martin|leaf .*sport", re.I)
_BARA_FOOTBALL = re.compile(r"\bfootball\b", re.I)
_TILLVERKARE = re.compile(r"topps|panini|upper deck|donruss|\bleaf\b|futera|sportzoo|bowman|score\b|prizm|daka|select\b", re.I)
_TVA_AR = re.compile(r"(?<!\d)(?:20)?(\d\d) ?[/–-] ?(?:20)?(\d\d)(?!\d)")
_ETT_AR = re.compile(r"(?<![\d#])(?:19[5-9]\d|20[0-3]\d)(?!\d)")
# Något oöppnat. Utan ett av de här orden är det nästan alltid ett enstaka kort.
_PAKET = re.compile(r"\bbox(ar|en|es)?\b|\bhobby(box)?\b|blaster|\bretail\b|\bpaket(et)?\b|löspaket|löspack|\bpacks?\b|booster|display|\btins?\b|\bmega(box)?\b|hanger|\bfat ?packs?\b|jumbo|multipack|starter|\bbundle\b|(team|fan) ?set\b|box ?set\b|update set|complete set|factory set|adventskalender|advent calendar|countdown calendar|holiday calendar|flow ?pack|eco-?pack|lagset|lagpaket|collector kit|\bdelight\b|golden boot|startpaket|presentbox|gift ?box|blister|megacracks.*\bkit\b", re.I)
_UTAN = re.compile(r"#(?!\d\b)|\bpsa ?\d|\bbgs ?\d|\bcgc ?\d|gradera|graded|\b\d{1,4}/\d{1,4}\b(?<!\d\d/\d\d)|\bauto(graf|graph)?\b(?!.*\b(box|pack|paket)\b)|\bpatch\b|\bjersey\b|near mint|\bsingel|\bsingles\b|löskort|\bbreak(?!er)|\brip\b|öppnas|\bspot\b|\blive\b|sleeve|toploader|^(?!.*start(er|paket)).*(pärm|binder|album)|klisterm|sticker|mystery|\bcase\b|\btom(t|ma)?\b|\bempty\b|"
                   r"begagnad|skadad|damaged|poster|affisch|blandade|nyckelring|tröja|halsduk|magnet|gosedjur|plush|one-?touch|playmat|spelmatta|presentkort|\bstativ|hylla|biljett|turnering|\bevent\b", re.I)


def vilket(namn, kategori=""):
    """hockey, fotboll, sport eller tomt. kategori är butikens hylla, märke och etiketter."""
    if _INTE.search(namn):
        return ""
    if re.search(r"multi-?sport|goodwin", namn, re.I):
        return "sport"
    amerikansk = re.search(r"\bnfl\b|amerikansk fotboll|american football", namn, re.I)
    if amerikansk:
        return "sport"
    traff = {g: bool(m.search(namn)) for g, m in (("hockey", _HOCKEY), ("fotboll", _FOTBOLL), ("sport", _SPORT))}
    if sum(traff.values()) == 1:
        return next(g for g, t in traff.items() if t)
    if sum(traff.values()) > 1:
        if re.search(r"\buwcl\b|\bucl\b|\bucc\b|uefa", namn, re.I) and not traff["sport"]:
            return "fotboll"  # en butik har skrivit Hockey på en låda från Champions League
        # "Topps Chrome NBA ... Barcelona"? Sporten som står utskriven gäller, inte klubben.
        if traff["sport"]:
            return "fotboll" if re.search(r"bowman.*(uefa|u-?21)|(uefa|u-?21).*bowman", namn, re.I) else "sport"
        return "hockey" if re.search(r"hockey|\bnhl\b|\bshl\b|upper deck|o-?pee-?chee", namn, re.I) else ""
    if not _TILLVERKARE.search(namn):
        return ""
    k = kategori or ""
    if _BARA_FOOTBALL.search(namn):
        # Amerikansk fotboll spelas ett kalenderår och heter "2026 Topps Chrome Football". Fotbollen går över två år, "2026/27".
        if re.search(r"amerikansk|\bnfl\b", k, re.I):
            return "sport"
        return "fotboll" if sasong(namn)[2:4] == "" else "sport" if "-" not in sasong(namn) and sasong(namn) else "fotboll" if "-" in sasong(namn) else ""
    for g, m in (("hockey", r"hockey|\bnhl\b|\bshl\b"), ("sport", r"amerikansk|\bnfl\b|basket|\bnba\b|baseb|\bf1\b|formel|\bufc\b|tennis|golf|wrestling|ovrig.?sport|övrig.? sport"), ("fotboll", r"fotboll|soccer|match.?attax|champions.?league|premier.?league")):
        if re.search(m, k, re.I):
            return g
    return ""


def hor_till(namn):
    """Ser namnet ut som sport, även när det inte går att säga vilken? Då gäller reglerna här i stället för kortspelens."""
    return not _INTE.search(namn) and bool(_HOCKEY.search(namn) or _FOTBOLL.search(namn) or _SPORT.search(namn) or _TILLVERKARE.search(namn) and _BARA_FOOTBALL.search(namn) or re.search(r"topps|panini|upper deck", namn, re.I))


# "Servett Fotboll 16-Pack" och "Whiskyglas Chelsea 2-Pack" har både sport och pack i namnet men är inga kort.
_KORTORD = re.compile(_TILLVERKARE.pattern + r"|kort(?!byxor)|\bcards?\b|attax|adren|365|elitset|legacyz|team set|world cup|allsvensk|megacracks|hobby|blaster|booster|\btins?\b|o-?pee-?chee|\bshl\b.*(pack|paket|box)|\bnhl\b.*(pack|paket|box)", re.I)


def duger(namn):
    return bool(_PAKET.search(namn)) and bool(_KORTORD.search(namn)) and not re.search(r"glas\b|tallrik|servett|ballong|bollar\b|kalas|handduk|strump", namn, re.I) and not _UTAN.search(_TVA_AR.sub(" ", namn))


def typ(namn):
    n = re.sub(r"\([^)]*\b(packs?|paket|kort|cards?|boosters?|st)\b[^)]*\)", " ", namn, flags=re.I)
    if re.search(r"\btins?\b|\bset\b|start(er|paket)|presentbox|kalender|calendar|multi-?pack|bundle|lagpaket|\bkit\b|golden boot|gift", n, re.I):
        return "ovrigt"
    if re.search(r"\bbox|\blåda\b|hobbybox|display|blaster(?! (booster|pack|paket))|megabox|\bdelight\b", n, re.I):
        return "display"
    if re.search(r"\bpaket|\bpacks?\b|booster|hanger", n, re.I):
        return "booster"
    return "display" if re.search(r"\bhobby\b|\bretail\b|\bmega\b|jumbo", n, re.I) else "ovrigt"


def sasong(namn):
    """"2025-26" för 2025/26, 25/26 och 2025-2026. "2026" när det bara står ett år."""
    for a, b in _TVA_AR.findall(namn):
        if int(b) == (int(a) + 1) % 100:
            return f"{'19' if int(a) > 50 else '20'}{a}-{b}"
    ar = _ETT_AR.findall(namn)
    return ar[0] if len(set(ar)) == 1 else ""


_SAMMA = [(r"o-?pee-?chee|\bopc\b", "opc"), (r"formul[ae] ?(1|one)", "f1"), (r"\bucc\b|uefa club competitions?|club competitions?", "ucc"), (r"uefa champions league|champions league|\bucl\b", "ucl"), (r"basketball|basketboll|\bnba\b|basketkort", "nba"), (r"american football|amerikansk fotboll|\bfootball\b|\bnfl\b", "nfl"),
          (r"baseball|baseboll|\bmlb\b", "mlb"), (r"paris saint[- ]germain|paris sg", "psg"), (r"manchester united|man\.? (utd|united)", "manutd"), (r"manchester city|man\.? city", "mancity"), (r"borussia dortmund|\bbvb\b( dortmund)?", "dortmund"), (r"bayern (münchen|munchen|munich)", "bayern"), (r"fc barcelona|barça", "barcelona"),
          (r"world cup|\bvm\b", "worldcup"), (r"series (one|1)|\bs1\b", "series1"), (r"series (two|2)|\bs2\b", "series2"), (r"hobbybox", "hobby box"), (r"megabox", "mega box"), (r"fatpack", "fat pack"), (r"eco-pack", "eco pack"), (r"flow ?packs?", "flowpack"), (r"multi-?pack", "multipack"), (r"women'?s|womens|damer", "women"), (r"stadium club chrome", "stadiumchrome")]
_BRUS = re.compile(r"\b(trading|cards?|kort|samlarkort|fotbollskort|hockeykort|basketkort|sportkort|hel|hela|st|1st|sealed|obruten|the|of|and|och|med|från|for|in|fc|cf|max|per|kund|ny|nyhet|officiell|official|tcg|edition|engelsk[at]?|eng|box(?=.*display)|uefa|ligue|sweden|swedish|unopened)\b|[&+]")
_FORM = [("fatpack", r"fat pack"), ("ecopack", r"eco pack"), ("multipack", r"(?:mega )?multipack"), ("starter", r"starter (?:pack|kit|paket)|starter\b|startpaket"), ("teamset", r"team set"), ("fanset", r"fan set"), ("megatin", r"mega tin"), ("supertin", r"super tin"), ("pockettin", r"pocket tin"), ("collectortin", r"collectors? tin"), ("tin", r"\btins?\b"),
         ("jumbobox", r"jumbo box"), ("jumbopack", r"jumbo (?:pack|paket|booster)"), ("hangerbox", r"hanger box"), ("hangerpack", r"hanger (?:pack|paket)"), ("blasterpack", r"blaster (?:pack|paket|booster)"), ("blaster", r"blaster(?: box)?"), ("megabox", r"mega box"), ("valuepack", r"value (?:booster pack|booster|pack|paket)"), ("valuebox", r"value box"), ("delight", r"(?:breakers? )?delight(?: box)?"),
         ("hobbypack", r"hobby (?:booster pack|booster|pack|paket)|(?:pack|paket) hobby"), ("hobbybox", r"hobby box|box hobby"), ("retailbox", r"retail box|box retail"), ("display", r"booster (?:box|display)|display"), ("pack", r"booster pack|booster|pack|paket|löspaket|löspack")]


def tolka(sport, namn):
    """(set, språk, nyckel). Två varor jämförs bara när säsong, serie och förpackning är exakt samma ord."""
    ar = sasong(namn)
    if not ar or sport not in NAMN:
        return "", "", ""
    s = " " + namn.lower().replace("’", "'").replace("™", "").replace("®", "") + " "
    ett = bool(re.search(r"\b1 ?(st )?(paket|pack)\b|, 1st\b", s))
    s = re.sub(r"\([^)]*\b\d+[^)]*\b(packs?|paket|kort|cards?|boosters?|st|boxar)\b[^)]*\)|\b\d+ ?(packs?|paket|kort|cards?|boosters) per \w+|\(\d+\)", " ", s)
    s = _ETT_AR.sub(" ", _TVA_AR.sub(" ", s))
    for m, till in _SAMMA:
        s = re.sub(m, f" {till} ", s)
    s = re.sub(r"\s+", " ", re.sub(r"[^a-z0-9åäöé]+", " ", _BRUS.sub(" ", re.sub(r"[()\[\]:,–—/|'.!-]", " ", s)))).strip()
    form = ""
    for f, m in _FORM:
        ny = re.sub(rf"\b(?:{m})\b", " ", s, count=1)
        if ny != s:
            form, s = f, ny
            break
    ord_ = s.split()
    if not form:
        if "hobby" in ord_ or "retail" in ord_:
            form = ("hobby" if "hobby" in ord_ else "retail") + ("pack" if ett else "box")
        else:
            return "", "", ""
    if form in ("pack", "display") and "hobby" in ord_:
        form = "hobbypack" if form == "pack" else "hobbybox"
    if form == "teamset" and {"booster", "pack", "paket"} & set(ord_):
        form = "teamsetpack"
    bort = {*(["hobby"] if form.startswith("hobby") else []), "box", "boxar", "pack", "packs", "paket", "booster", "1"} | {"hockey": {"hockey", "nhl", "upper", "deck"}, "fotboll": {"fotboll", "soccer", "nfl", "trading"}, "sport": set()}[sport]
    if "match" in ord_ or "turbo" in ord_:
        bort |= {"topps"}
    if "adrenalyn" in ord_ or "megacracks" in ord_:
        bort |= {"panini", "xl"}
    kvar = sorted(set(ord_) - bort)
    if form not in ("retailbox", "pack", "display"):
        kvar = [o for o in kvar if o != "retail"]
    if not kvar or any(o.isdigit() for o in kvar) or len(kvar) > 7:
        return "", "", ""
    return "", "", f"{ar} {' '.join(o.capitalize() for o in kvar)}|en|s-{form}|{form}"
