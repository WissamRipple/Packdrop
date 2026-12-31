"""Vilka butiker säljer exakt samma sak? Gäller alla kortspel utom Pokémon (sortera.py) och One Piece (spel.py).

Namnet delas i tre: vilket set, vilken sorts förpackning och det som blir över. Allt som blir över måste vara lika
hos båda butikerna. Hellre osäker än fel: står det något i namnet som inte går att tyda jämförs varan inte alls.
Nyckeln är "Namn som visas|språk|s-form". Namnet är detsamma hos alla butiker eftersom det byggs av delarna.
"""
import re

import sortera

# Skrivs "Namn som visas = andra sätt att skriva det". Mellanslag, kolon, bindestreck och apostrofer spelar ingen roll.
SET = {
    "magic": """Aetherdrift
Aether Revolt
Assassin's Creed
Avatar: The Last Airbender = Avatar = The Last Airbender
Bloomburrow
Commander Legends: Battle for Baldur's Gate
Commander Masters
Doctor Who
Dominaria United
Dragon's Maze
Duskmourn: House of Horror = Duskmourn
Edge of Eternities
Fallout
Final Fantasy
Foundations
Innistrad Remastered
Kaldheim
Kamigawa: Neon Dynasty
Lorwyn Eclipsed
The Lord of the Rings: Tales of Middle-earth = The Lord of the Rings
The Hobbit = Hobbit
March of the Machine: The Aftermath
March of the Machine
Marvel: Darkhold Destiny
Marvel Super Heroes
Marvel's Spider-Man = Spider-Man
Modern Horizons 2
Modern Horizons 3
Murders at Karlov Manor
Nauctis: The Sunken Realm = Nauctis = The Sunken Realm
Outlaws of Thunder Junction = Thunder Junction
Phyrexia: All Will Be One
Ravnica Remastered
Reality Fracture
Rivals of Ixalan
The Lost Caverns of Ixalan = The Lost Cavern of Ixalan
Ixalan
Secrets of Strixhaven
Strixhaven: School of Mages
Star Trek
Streets of New Capenna
Tarkir: Dragonstorm
Teenage Mutant Ninja Turtles = TMNT
The Brothers' War
War of the Spark
Wilds of Eldraine
Throne of Eldraine
Zendikar Rising""",
    "lorcana": """The First Chapter
Rise of the Floodborn
Into the Inklands = Inklands
Ursula's Return
Shimmering Skies
Azurite Sea
Archazia's Island
Reign of Jafar
Fabled
Whispers in the Well
Winterspell
Wilds Unknown
Attack of the Vine
Hyperia City
Into the Inkdark = Into the Dark""",
    "yugioh": """25th Anniversary Rarity Collection II = 25th Anniversary Rarity Collection 2 = Rarity Collection II = Rarity Collection 2
Rarity Collection 5 = 25th Anniversary Rarity Collection 5 = 25th Anniversary Rarity Collection V = Rarity Collection V
Alliance Insight
Amazing Defenders
Ancient Guardians
Battles of Legend: Glorious Gallery = Battle of Legend Glorious Gallery = Battle of Legends Glorious Gallery = Battles of Legends Glorious Gallery
Battles of Legend: Monster Mayhem = Battle of Legend Monster Mayhem = Battle of Legends Monster Mayhem = Battles of Legends Monster Mayhem
Battles of Legend: Monstrous Revenge = Battle of Legend Monstrous Revenge = Battle of Legends Monstrous Revenge
Beyond the Brave
Blazing Dominion
Blazing Vortex = Blazing Wortex
Burst of Destiny
Burst Protocol
Crossover Breakers
Crystal Revenge
Cyberstorm Access
Dawn of Majesty
Dimension Force
Doom of Dimensions = Doom of Dimension
Duelist Nexus
Duelist's Advance
Genesis Impact
Glorious Victors
The Grand Creators
Justice Hunters
Immortal Phoenix
Legendary Duelists: Synchro Storm
Legendary Duelists: Soulburning Volcano
Legendary Duelists: Duels from the Deep = Legendary Duelists 9 Duels from the Deep
Lightning Overdrive
Light of Destruction
Limit Over Collection: The Heroes
Limit Over Collection: The Rivals
Maze of Memories
Maze of Muertos
Maze of the Master
Phantom Revenge
Photon Hypernova
Power of the Elements
Quarter Century Bonanza
Quarter Century Stampede
Rage of the Abyss
Retro Pack 2
Supreme Darkness
Tactical Masters
The Infinite Forbidden
Valiant Smashers
Wild Survivors""",
    "starwars": """Spark of Rebellion
Shadows of the Galaxy
Twilight of the Republic
Jump to Lightspeed
Legends of the Force
Secrets of Power
A Lawless Time = Lawless Time = Tid Utan Lagar
Ashes of the Empire
Homeworlds
Icons 2027 = Icons""",
    "riftbound": """Origins
Spiritforged
Unleashed
Vendetta
Radiance
Legacy""",
    "cyberpunk": "Welcome to Night City = Welcome to Night",
    "naruto": "Konoha Shido\nShinobi Shiren",
}
# Spel där setet har en kod i namnet. Koden räcker, och namn och kod får inte säga emot varandra.
KOD = {
    "gundam": {"gd01": "Newtype Rising", "gd02": "Dual Impact", "gd03": "Steel Requiem", "gd04": "Phantom Aria", "gd05": "Freedom Ascension", "gd06": "Stardust Trails", "eb01": "Eternal Nexus",
               "st05": "Iron Bloom", "st06": "Clan Unity", "st08": "Flash of Radiance", "st09": "Destiny Ignition", "st11": "Aquatic Assault", "st12": "Raging Onslaught", "st13": "Silent Barrage", "st14": "Heavy Dominion"},
    "digimon": {"bt21": "World Convergence", "bt22": "Cyber Eden", "bt23": "Hackers' Slumber", "bt24": "Time Stranger", "bt25": "Dual Revolution", "bt26": "Timeless Bonds", "bt27": "Ignition of X", "bt04": "Great Legend", "bt10": "Xros Encounter",
                "ex02": "Digital Hazard", "ex03": "Draconic Roar", "ex11": "Dawn of Liberator", "ex12": "Digital World Shambala", "ad01": "Digimon Generation", "lm06": "Billion Bullet", "lm07": "Another Knight", "lm08": "Final Crest", "lm09": "Distancia Cero",
                "st21": "Hero of Hope", "st22": "Amethyst Mandala", "st23": "Beatbreak", "st24": "Data Squad", "st25": "Rubeusdramon", "st26": "Yukinamon"},
    "palworld": {"bp01": "Dawn of Palpagos", "bp02": "Legends Awaken"},
}
# Enstaka varor som butikerna skriver på många sätt men som bara finns i ett utförande.
FAST = {
    "yugioh": [(r"legendary arc[- ]?v\b.*\bdecks?", "Legendary Arc-V Decks"), (r"legendary modern decks?\b", "Legendary Modern Decks 2026"), (r"2025 mega[- ]?pack tin", "2025 Mega-Pack Tin"), (r"2025 mega[- ]?pack bundle", "2025 Mega-Pack Bundle"),
               (r"battles of legend:? chapter 1 box", "Battles of Legend: Chapter 1 Box"), (r"magnificent maestros[ -]*(tuck ?)?box", "Magnificent Maestros Box"), (r"magnificent monsters[ -]*box", "Magnificent Monsters Box"), (r"legendary collection kaiba", "Legendary Collection Kaiba"), (r"chronicles decks?:? spirit charmers", "The Chronicles Deck: Spirit Charmers")],
    "riftbound": [(r"evelynn vs\.? seraphine", "Evelynn vs Seraphine Showdown Deck"), (r"zed vs\.? shen", "Zed vs Shen Showdown Deck"), (r"champion deck:?(?: \(?vi\)?)$|\bvi champion deck", "Vi Champion Deck"), (r"gift of the rift", "Gift of the Rift Bundle"),
                  (r"proving grounds", "Origins Proving Grounds"), (r"1st anniversary (set )?gift box", "1st Anniversary Gift Box"), (r"secret garden gift box", "Secret Garden Gift Box")],
}
# Här säljs bara engelska om inget annat står. I de andra spelen måste språket stå i namnet.
ENGELSKA = {"magic", "lorcana", "yugioh", "riftbound", "starwars", "fab", "digimon", "gundam", "cyberpunk", "finalfantasy", "naruto", "ovriga"}
_INTE_SAKERT = re.compile(r"hololive|kayou|shadowverse|vanguard|solo leveling|nivel|battle spirits|haikyu|jujutsu|detective|buddyfight", re.I)

# (form, hur den skrivs, vad den heter). Första träffen gäller. Formerna i VAL finns i flera olika, så där måste det stå vilken.
_COM = r"commander decks?"
FORM = {
    "magic": [("commanderbox", rf"{_COM} display( box)?", "Commander Deck Display"), ("startcommander", rf"starter {_COM}|commander starter decks?", "Starter Commander Deck"), ("commander", _COM, "Commander Deck"),
              ("theme", r"(60[ -]cards? )?theme decks?", "Theme Deck"), ("scenebox", r"scene box display", "Scene Box Display"), ("scene", r"scene box", "Scene Box"), ("lair", r"secret lair (gift )?bundle", "Secret Lair Bundle"),
              ("draftnight", r"draft night( bundle| box)?", "Draft Night"), ("pizza", r"pizza bundle|bundle:? pizza edition", "Pizza Bundle"), ("gift", r"(beam me up )?gift (edition )?bundle( collection box)?|bundle:? gift edition|beam me up bundle", "Gift Bundle"),
              ("bundle", r"bundle", "Bundle"), ("beginnerbox", r"beginner box display", "Beginner Box Display"), ("beginner", r"beginner box", "Beginner Box"), ("prerelease", r"pre-?release (pack|kit|box)", "Prerelease Pack"),
              ("startkit", r"starter kit", "Starter Kit"), ("startcol", r"starter collection", "Starter Collection"), ("commander", r"(?<!intro )(?<!theme )(?<!starter )(?<!challenger )\bdeck$", "Commander Deck")],
    "lorcana": [("trove", r"illumineer'?s'? trove|\btrove\b", "Illumineer's Trove"), ("tva", r"(two|2)[ -]player starter( set)?", "2-Player Starter Set"), ("gift", r"gift set", "Gift Set"), ("prerelease", r"pre-?release (pack|kit|box)", "Prerelease"),
                ("starter", r"(?<!player )starter decks?", "Starter Deck")],
    "yugioh": [("structurebox", r"structure decks? display", "Structure Deck Display"), ("structure", r"structure decks?", "Structure Deck"), ("tuck", r"tuck ?box", "Tuckbox")],
    "starwars": [("spotlight", r"spotlight decks?", "Spotlight Deck"), ("twin", r"twin suns decks?", "Twin Suns Deck"), ("prerelease", r"pre-?release (pack|kit|box)", "Prerelease Box"), ("tva", r"(two|2)[ -]player[ -]starter( set| kit| box)?|starter box", "2-Player Starter"),
                 ("spotlight", r"\bdeck$", "Spotlight Deck")],
    "riftbound": [("vault", r"vault( bundle)?", "Vault")],
    "fab": [("armory", r"armory decks?( origins)?", "Armory Deck"), ("blitz", r"blitz decks?", "Blitz Deck"), ("silver", r"silver age:? (chapter \d )?decks?", "Silver Age Deck"), ("prerelease", r"pre-?release (pack|kit|box)", "Pre-Release Kit")],
    "digimon": [("starterbox", r"starter decks? display|starter deck.*display", "Starter Deck Display"), ("starter", r"(advanced )?(starter decks?|deck set)( starter)?", "Starter Deck")],
    "gundam": [("starter", r"starter decks?", "Starter Deck")],
    "cyberpunk": [("starter", r"starter ?decks?", "Starter Deck")],
    "naruto": [("team", r"team set( box)?", "Team Set"), ("special", r"special collection box|starter pack( collection box)?", "Special Collection Box")],
}
VAL = {"commander", "commanderce", "startcommander", "theme", "scene", "starter", "structure", "structurebox", "spotlight", "twin", "armory", "blitz", "silver", "team", "special", "starterbox"}
ENDA = {("magic", "commander", "Teenage Mutant Ninja Turtles"): r"turtle power", ("magic", "scene", "Marvel's Spider-Man"): r"$^"}  # set med bara en sådan
# Olika sorters booster i samma set. Kostar olika, så sorten är en del av varan.
SORT = {"magic": [("play", r"play"), ("draft", r"draft"), ("set", r"set(?= booster)"), ("collector", r"collector'?s?"), ("jumpstart", r"jumpstart"), ("epilogue", r"epilogue"), ("beyond", r"beyond(?= booster)")],
        "lorcana": [("sleeved", r"sleeved"), ("collector", r"collector'?s?")], "starwars": [("carbonite", r"carbonite( edition)?")], "riftbound": [("jumbo", r"jumbo"), ("slim", r"slim")]}
SMA = {"collector", "carbonite", "jumbo"}  # de lådorna har 12 paket

_ANDRA_SPRAK = re.compile(r"\brysk\w*|\brussian\b|\bfransk\w*|\bfrench\b|\btysk\w*|\bgerman(?! |y)\b|\bitalien\w*|\bitalian\b|\bspansk\w*|\bspanish\b|\bportug\w*|[(\[–-] ?(fr|de|it|es|pt|ru)[)\]]?$|\((fr|de|it|es|pt|ru)\)")
_NEJ = re.compile(r"\b(oppnad|oppnat|plastad|samlarskick|notera|obs|halv\w*|half|skadad|damaged|random|multiple|slumpad\w*|promo|olika|alla \d|complete set|deck set|case|foil edition|begagnad)\b|\bx ?\d+\b|\+|\[contains")
_KOPGRANS = re.compile(r"[(\[]?\s*\b(?:max\w*|limit(?= \d))\b[^)\]]*?(\b(per|/)\s*\w+|/\s*\w+)!?\s*[.)\]]*|\(\s*\d+ per \w+\s*\)")
_ANTAL = re.compile(r"\b(\d+)[ -]?(?:stycken|st(?! ?(?:edition|anniversary|wave|series|set\b))|booster packs?|booster ?pack|packs?|paket|boosters?|sleeved? packs?|forpackningar)\b|\((\d+)\)|\bdisplay (\d+)\b|\b(\d+)(?= (?:play|draft|set|collector|jumpstart|epilogue|sleeved|carbonite) boosters?\b)")
_KORT = re.compile(r"\b(?:med |a )?\d+[ -]?(kort|cards?|kortlekar|lekar|decks|boxar|boxes|tuckboxes)\b( per pack(et)?)?")
_FARG = re.compile(r"[(\[]\s*(?:[wubrg]{2,5}|(?:\d )?(?:white|blue|black|red|green|colou?r|gul|bla)(?:[\s/,&]+(?:white|blue|black|red|green|colou?r))*)\s*[)\]]")
_BRUS = {"magic": r"\bthe gathering\b|\bmagic:?(?= |$)|\bmtg\b|\buniverses beyond\b|\bcommander:|\bfinal fantasy [ivx]+\b(?!.*\bfinal fantasy\b(?! [ivx]))", "lorcana": r"\bdisney\b|\blorcan\b:?|\bset \d+:?|\btcg\b|\bthe ink splash\b", "yugioh": r"\b1st edition\b|\bspecial(?= booster)|\btcg\b",
         "starwars": r"\bffg\b|\bstar wars\W*(unlimited)?|\bunlimited\b|\bset \d+\b:?|\bmark\b|\btcg\b", "riftbound": r"\briftbound\b|\bleague of legends\b|\blol\b|\btcg\b|\bset (\d|one)\b|\b202\d\b", "fab": r"\bfab\b|\bflesh (and )?blood\b|\bp\d{5}\b|\btcg\b",
         "digimon": r"\bdigimon (?!generation)|\bcard game\b|\btcg\b|\bextra\b|\blimited( card pack)?\b|\balysion\b|\bcdu\b", "gundam": r"\bgundam\b|\bcard game\b|\btcg\b|\bextra\b", "cyberpunk": r"\bretail\b|\bset(?= booster)|\barasaka\b|\bcyberpunk( tcg)?\b",
         "naruto": r"\bnaruto\b|\bmythos\b|\btcg\b|\b(set 0?\d|\dnd set)\b|\(\d\w\w wave\)", "palworld": r"\bofficial card game\b|\bocg\b|\bpalworld\b|\btcg\b", "ovriga": r"\bthe card game\b|\b(tcg|ccg|trading card game|card game|official|contested realm)\b", "finalfantasy": r"\bfinal fantasy\b|\btcg\b"}
_STAVAT = [(re.compile(a), b) for a, b in ((r"\bavengers? assemble\b|\bavenges assemble\b", "avengers assemble"), (r"\bdivergent timelines\b", "divergent timeline"), (r"\benterprise[ -]q\b", "enterprise-q"), (r"\b(the )?fantastic four\b", "fantastic four"),
                                           (r"\bgrand moff tarkin\b", "tarkin"), (r"\bqui-?gon-? ?jinn\b", "qui-gon jinn"), (r"\bsecond edition\b", "2nd edition"), (r"\bfirst edition\b", "1st edition"), (r"\brubeusmon\b", "rubeusdramon"), (r"\b(unlimited )?reprint\b", "unlimited"),
                                           (r"\bfoundations?( -)? jumpstart 2025\b", "foundations jumpstart"), (r"\bstarter pack\b(?=.*collection box)", "special"), (r"\bboosterforpackning\w*", "booster pack"), (r"\bdispaly\b", "display"), (r"\bceasar\b", "caesar"), (r"\bmenance\b", "menace"), (r"\bspel booster\b", "play booster"), (r"[-(]*\s*\bincl\.? box topper\b", " "), (r"\bboosterpack\b", "booster pack"), (r"\b(mastery|history|retro|mega) pack\b", r"\1 p4ck"), (r"\bicons 2027 edition\b", "icons 2027"))]
_FINARE = [(re.compile(rf"\b{a} {b}\b"), rf"{a} & {b}") for a, b in (x.split("/") for x in """Scions/Spellcraft,Belle/Beast,Iago/Jafar,Pongo/Peter Pan,Moana/Mcduck,Scar/Kronk,Merlin/Tiana,Wicked Queen/Gaston,Emerald/Sapphire,Amber/Amethyst,Sapphire/Steel,Emerald/Steel,Ruby/Amber,Amethyst/Ruby,Amber/Sapphire,Amber/Emerald,Ruby/Sapphire,Itachi/Kisame,Master/Apprentice,Anna/Hercules,Judy/Robin""".split(","))]
_TOMT = r"\b(boosters?|display|box|hel box|cdu|packs?|paket|1(?= display)|trading|sealed|engelsk version|version|utgava|pa|med|och|and|st|forsta|new|english)\b"
SMAORD = {"by", "till", "on", "with", "of", "the", "and", "to", "in", "at", "for", "from", "vs", "a"}


def _monster(namn):
    ord_ = [o for o in re.split(r"[^a-z0-9']+", sortera.enkel(namn)) if o]
    if len(ord_) > 1 and ord_[0] == "the":
        ord_ = ord_[1:]
    return re.compile(r"\b(?:the )?" + r"[\s:,&–—-]+".join(re.escape(o).replace("'", "'?") for o in ord_) + r"(?![a-z0-9])")


_SET = {g: sorted(((rad.split("=")[0].strip(), a.strip(), _monster(a)) for rad in t.split("\n") for a in rad.split("=")), key=lambda x: -len(x[1])) for g, t in SET.items()}


def _snyggt(s):
    ut = [o if o in SMAORD and i else o.upper() if re.fullmatch(r"[ivx]{2,}|ufo", o) else "-".join(d[:1].upper() + d[1:] for d in o.split("-")) for i, o in enumerate(s.split())]
    return " ".join(ut)


def _set(spel, s):
    """(set, det som blir över), eller None när två set står i samma namn."""
    traff = ""
    for namn, _, m in _SET.get(spel, []):
        ny = m.sub(" ", s)
        if ny != s:
            if traff and traff != namn:
                return None
            traff, s = namn, ny
    for kod, namn in KOD.get(spel, {}).items():
        a, b = re.compile(rf"[(\[]?\b{kod[:-2]}[ -]?{kod[-2:]}\b[)\]]?"), _monster(namn)
        ny = b.sub(" ", a.sub(" ", s))
        if ny != s:
            if traff and traff != namn:
                return None
            traff, s = namn, ny
    return traff, s


def tolka(spel, namn):
    """(set, språk som står i namnet, nyckel). Nyckeln är tom när varan inte säkert går att jämföra."""
    s = re.sub(r"[™®*⭐🎯🛸│|!\"“”]", " ", sortera.enkel(namn).replace("´", "'").replace("`", "'"))
    s = re.sub(r"\s+", " ", re.sub(r"[–—]", "-", s))
    sp = sortera.sprak(s)
    antal_sprak = sum(bool(re.search(m, s)) for _, m in sortera.SPRAK)
    if antal_sprak > 1 or _ANDRA_SPRAK.search(s):
        return "", sp, ""
    i_nyckel = sp or ("en" if spel in ENGELSKA and not _INTE_SAKERT.search(namn) else "")
    for _, m in sortera.SPRAK:
        s = re.sub(m, " ", s)
    s = re.sub(r"\bsprak\b|\(\s*\)|\[\s*\]", " ", _KOPGRANS.sub(" ", s))
    if re.search("draft night|bundle", s):
        s = re.sub(r"\([^)]*\+[^)]*\)", " ", s)
    for m, till in _STAVAT:
        s = m.sub(till, s)
    if spel in _BRUS:
        ny = re.sub(_BRUS[spel], " ", s)
        s = ny if re.search(r"[a-z]{3}", ny) else s
    s = re.sub(r"\s+", " ", re.sub(r"[(\[]\s*final fantasy [ivx]+\s*[)\]]", " ", _FARG.sub(" ", s))).strip(" -:,")
    hittat = _set(spel, s)
    set_ = hittat[0] if hittat else ""
    if hittat is None or _NEJ.search(s) or not i_nyckel:
        return set_, sp, ""
    for m, visas in FAST.get(spel, []):
        if re.search(m, s) and "display" not in s:
            return set_, sp, f"{visas}|{i_nyckel}|s-vara"
    rest = re.sub(r"\s+", " ", re.sub(r"[(\[]\s*[)\]]", " ", _KORT.sub(" ", hittat[1]))).strip(" -:,")
    form = etikett = ""
    for f, m, e in FORM.get(spel, []):
        ny = re.sub(rf"(?:\b(?:{m})(?![a-z]))", " ", rest, count=1)
        if ny != rest:
            form, etikett, rest = f, e, ny
            break
    ce = r"\bcollector'?s?( editions?| ed\b\.?)?"
    if form in ("commander", "commanderbox") and re.search(ce, rest):
        form, etikett, rest = form + "ce", "Collector's Edition " + etikett, re.sub(ce, " ", rest)
    antal = [int(next(x for x in t if x)) for t in _ANTAL.findall(rest)]
    rest = _ANTAL.sub(lambda t: " booster " if "booster" in t[0] else " ", rest)
    if not form:
        lada = bool(re.search(r"\bdisplay\b|\bbooster\b.*\bbox\b|\bbox\b.*\bbooster|\bcdu\b", s)) or bool(antal) and max(antal) in (24, 30, 36) and "booster" in s
        if "booster" not in s and not lada or re.search(r"\b(decks?|bundle|tins?|blister|kit|collection box|gift|starter|set box|mini box|theme)\b", rest):
            return set_, sp, ""
        sorter = [(k, m) for k, m in SORT.get(spel, []) if re.search(rf"\b{m}\b", rest)]
        if len(sorter) > 1:
            return set_, sp, ""
        sort = sorter[0][0] if sorter else ""
        if sorter:
            rest = re.sub(rf"\b{sorter[0][1]}\b", " ", rest)
        if not lada and any(a != 1 for a in antal):  # tre paket i en förpackning är inte ett paket
            return set_, sp, ""
        udda = [a for a in antal if a not in ((12, 24) if sort in SMA else {"digimon": (24, 6), "fab": (24, 12)}.get(spel, (24, 30, 36)))]
        form = sort + ("box" if lada else "pack")
        etikett = " ".join(x for x in (sort.capitalize(), "Booster Box" if lada else "Booster", f"({udda[0]} paket)" if lada and udda else "") if x)
    elif "display" in rest:  # en hel låda med lekar är inte en lek
        return set_, sp, ""
    if form == "gift":
        rest = re.sub(r"\bbeam me up\b", " ", rest)
    enda = ENDA.get((spel, form, set_))
    if enda:
        rest = re.sub(enda, " ", rest)
    rest = re.sub(_TOMT, " ", rest) if form not in VAL else re.sub(r"\b(1|english|new|202[67]|version|retail|and)\b", " ", rest)
    rest = " ".join(x for x in (o.strip("'.-") for o in re.split(r"[^a-z0-9'.-]+", rest)) if x)
    rest = re.sub(r"^the (?=\w)", "", rest) if set_ and spel != "cyberpunk" else rest
    med_kod = form in VAL and set_ in KOD.get(spel, {}).values()
    if form in VAL and not re.search("[a-z]", rest) and not enda and not med_kod or not set_ and not re.search(r"[a-z]{3}", re.sub(r"\b(\d\w\w edition|set|beta)\b", "", rest)):
        return set_, sp, ""  # "Commander Deck" utan att det står vilken kan vara vilken som helst
    if spel == "cyberpunk" and form == "starter":
        set_visas = ""  # lekarna heter samma sak med och utan setets namn
    else:
        set_visas = set_
    visas = " ".join(x for x in (set_visas, _snyggt(rest), etikett) if x)
    visas = visas.replace("p4ck", "Pack").replace("P4ck", "Pack")
    for m, till in _FINARE:
        visas = m.sub(till, visas)
    return "" if med_kod else set_, sp, f"{visas}|{i_nyckel}|s-{form}"

