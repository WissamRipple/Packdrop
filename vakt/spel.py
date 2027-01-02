"""De andra kortspelen: vilket spel en vara hör till, om den är oöppnad och vilket set det är.

Pokémon går en egen väg i vakt.py och sortera.py. Här gäller samma regel: hellre utelämna en vara än visa fel.
"""
import re

import lika
import sortera
import sport

# id, namn i appen, hur det syns i varans namn, hur det syns i butikens kategori eller märke
SPEL = [("magic", "Magic", r"^(?!.*(battle spirits|little pony)).*\bmagic\b|\bmtg\b", r"\bmagic\b|\bmtg\b"), ("onepiece", "One Piece", r"\bone ?piece\b", r"one ?piece (tcg|card game|booster|starter)|^one ?piece$"),
        ("weiss", "Weiss Schwarz", r"\bwei(ss|ß) ?-?schwart?z", r"\bwei(ss|ß) ?-?schwart?z"), ("lorcana", "Lorcana", r"\blorcana?\b", r"\blorcana?\b"),
        ("yugioh", "Yu-Gi-Oh!", r"\byu[- ]?gi[- ]?oh\b|\bygo\b", r"\byu[- ]?gi[- ]?oh\b|\bygo\b"), ("riftbound", "Riftbound", r"\briftbound\b", r"\briftbound\b"),
        ("starwars", "Star Wars Unlimited", r"\bstar wars\W*unlimited\b|\bswu\b", r"\bstar wars\W*unlimited\b"),
        ("dragonball", "Dragon Ball", r"\bdragon ?ball\b", r"\bdragon ?ball (super|card|tcg)"), ("digimon", "Digimon", r"\bdigimon\b", r"\bdigimon (tcg|card game|booster|starter)"),
        ("gundam", "Gundam", r"\bgundam (cg|tcg|card|gd|st)|\bgundam\b.*\b(gd|st)-?\d\d", r"\bgundam (cg|tcg|card|booster|starter)"),
        ("finalfantasy", "Final Fantasy", r"\bfinal fantasy (tcg|trading card)|\bfftcg\b", r"\bfinal fantasy (tcg|trading card)"), ("fab", "Flesh and Blood", r"\bflesh (and |& |och )?blood\b", r"\bflesh (and |& |och )?blood\b"),
        ("unionarena", "Union Arena", r"\bunion arena\b", r"\bunion arena\b"),
        ("palworld", "Palworld", r"\bpalworld\b", r"\bpalworld\b"), ("naruto", "Naruto", r"\bnaruto\b", r"\bnaruto (mythos|kayou|tcg)|kayou naruto"),
        ("cyberpunk", "Cyberpunk", r"\bcyberpunk\b(?!.*(dice|tärning))", r"\bcyberpunk (tcg|trading)"),
        ("ovriga", "Fler kortspel", r"\baltered\b|\bsorcery\b|\bhololive\b|cardfight|\bshadowverse\b|\buniversus\b|my hero academia ccg|battle spirits|\bmetazoo\b|\bkeyforge\b|godzilla card game|\bhellbreak\b|echoes of astra|solo leveling|azuki tcg|detective conan|"
                                    r"haiky[uū]+\W*(tcg|card|trading card game)|jujutsu kaisen (tcg|trading card game)|jurassic park tcg|alpha clash|vibes tcg|oshi push|neverrift tcg|cardsmiths|grand archive|my little pony.*(booster|deck|pack|box)|kayou|mission arena|\bufs\b|solforge|buddyfight|weiss blau|build divide|force of will|elestrals|k-?pop demon hunters?.*(booster|blister)|\bhro\b|nivel arena|world'?s monarchs|world of tanks(: the card| tcg)|transformers 3d battle|eternal struggle|\bvtes\b|lord of the rings (trading card|tcg)", r"\baltered\b|\bsorcery\b|\bhololive\b|cardfight|\bshadowverse\b|\buniversus\b|battle spirits|metazoo|keyforge")]
# Koder och ord som bara ett spel använder. Används när inget spel står i vare sig namnet eller kategorin.
_BARA_KOD = [("onepiece", re.compile(r"\b(op|eb|prb)-?\d\d\b", re.I)), ("dragonball", re.compile(r"\bfb-?\d\d\b", re.I)),
        ("magic", re.compile(r"\b(play|draft|collector) boosters?\b|\bcommander deck\b|\bjumpstart booster|epilogue booster", re.I)),
        ("lorcana", re.compile(r"attack of the vine|hyperia city|wilds unknown|azurite sea|archazia'?s island|ursula'?s return|into the ink|rise of the floodborn|reign of jafar|shimmering skies|whispers in the well", re.I))]
NAMN = {**{id: namn for id, namn, *_ in SPEL}, **sport.NAMN}
_I_NAMN = [(id, re.compile(m, re.I)) for id, _, m, _ in SPEL]
_I_KAT = [(id, re.compile(m, re.I)) for id, _, _, m in SPEL]
MED = re.compile(r"booster|\bdisplay|\bbundle\b|\bdeck|\bstarter|\btrove\b|\btins?\b|gift ?(set|box)|\bbox\b|collection|\bvault\b|pre-?release|proving grounds|\bblister|premium pack|draft night|battle set|expansion (set|pack)|card pack|startpaket|starter kit|\bprecon|\b1 paket\b|\(\d+ packs?\b|core set|team set|premium (card|heroines) set|anniversary set", re.I)
UTAN = re.compile(r"sleeve(?!d| pack\))|playmat|spelmatt|\bmatta|\bmat\b|gosedjur|plush|pärm|album|portfolio|binder(?! collection)|blind ?box|toploader|deck ?box|deck ?boxar|deck (case|pro\b|protector|holder)|flip deck|leklåd|card ?box|storage|förvaring|"
                  r"akryl|acrylic|protector|magnet|badge|monopol|lego\b|nyckelring|key ?(ring|chain)|figur|funko|banpresto|statue?y?\b|tote|väska|\bmugg|\bskål|\bmanga\b|\bbok\b|\bvol(ym)?\.? ?\d+ \(manga|pussel|puzzle|"
                  r"ultimate guard|ultra ?pro\b|gamegenic|dragon shield|\(kopia\)|\bkopia av\b|\breverse\b|\bfoil (singel|single)|öppnas live|live ?break|(?<!limit )\bbreak\b|spot i|prenumeration|bukett|skumclips|gelpenn|väskor|protective|protection|skyddsfick|biljett|turnering|\bevent\b|inträde|\bticket|(?<!true )mystery|candle|gamemat|betalas|\b(mån|tis|ons|tors|fre|lör|sön)dag\b|ship collection|pennor|\bpenna\b|\bpvc\b|bag clip|\bop bundle\b|gundam assemble|slumpmässig påse|kortskydd|skyddsfodral|insats\b|\blåda för|anslutningslåda|one-?touch|slider|\b\d+ ?ct\b|\d+ count\b|cardbox|fold-out|\(\d{1,3}\) - [a-z0-9]{3}$|löskort|\bsingel(kort)?\b|\bsingles\b|single card|"
                  r"\b(psa|bgs|cgc|rauk) ?\d|gradera|graded|#\d\d+|^(?!.*(booster|starter)).*#\d|\b\d{1,3}/\d{2,3}\b|\b(op|eb|st|prb|gd|bt|ex|fb)-?\d\d-\d{3}\b|display case|\b(box|inner) case\b|\bcase \(|sealed case|\bcase$|\btom(t|ma)?\b|\bempty\b|"
                  r"great age of pirates|tärning|\bdice\b|\btokens?\b|minatyr|miniature|\bttrpg\b|\brpg\b|rollspel|brädspel|sällskapsspel|labyrinth|\bkinder\b|godis|tamagotchi|plånbok|poster|affisch|klistermärk|sticker|t-shirt|klocka|"
                  r"damaged|skadad|begagnad|\bpromo ?(kort|card)|\bpokemon\b|pokémon|topps|panini|hockey|fotboll|\bdon!! card|\bdivider|gatherer.?s tavern|domaru|millen+ium items|coin (set|collection)|^(?!.*(deck|booster)).*counter\b|\b[a-z0-9]{2,5}-(en|jp|de|se)?\d{3}\b|life ?pad|händelse", re.I)


# Andra kortserier som ibland ligger i fel kategori hos butiken. Då räcker inte kategorin.
_ANNAT = re.compile(r"altered|sorcery|palworld|naruto|cyberpunk|topps|panini|universus|kayou|lamincard|hololive|vanguard|shadowverse|godzilla|keyforge|grand archive|adrenalyn|match attax|upper deck|donruss|brainrot|hot wheels|\bfifa\b|\bnhl\b|sportzoo", re.I)


def vilket(namn, kategori=""):
    """Kortspelet varan hör till, eller tomt. Namnet väger tyngst. Står det två spel i namnet gäller det första i listan (Magic har Final Fantasy-set)."""
    namn = namn.replace("\u2011", "-")  # vissa butiker skriver Yu-Gi-Oh med ett streck som ser likadant ut
    traff = next((id for id, m in _I_NAMN if m.search(namn)), "")
    if traff:
        return traff
    traff = sport.vilket(namn, kategori)
    if traff or _ANNAT.search(namn):
        return traff
    return next((id for id, m in _I_KAT if any(m.search(k.strip()) for k in kategori.split("|"))), "") or next((id for id, m in _BARA_KOD if m.search(namn) and MED.search(namn)), "")


def reserv(namn, hylla):
    """Hyllans spel gäller när namnet inte säger något. För sport räcker inte hyllan, där avgör alltid namnet."""
    return hylla if hylla not in sport.NAMN and not _ANNAT.search(namn) else ""


# Löskort heter "Kortets namn [Setet]" hos vissa butiker. "Vault of Champions [Star Trek Commander]" är alltså ett kort, ingen låda.
_LOSKORT = re.compile(r"^(?!.*\b(deck|booster|box|display|set|collection|edition|bundle|blister|pack|tin)s?\b.*\[).*\[[^\]]+\]\s*$", re.I)


def duger(namn):
    if not any(m.search(namn) for _, m in _I_NAMN) and sport.hor_till(namn):
        return sport.duger(namn)
    return bool(MED.search(namn)) and not UTAN.search(namn) and not _LOSKORT.search(namn)


def typ(namn):
    """Samma fyra sorter som för Pokémon. Lekar, bundles och presentboxar är ovrigt."""
    if not any(m.search(namn) for _, m in _I_NAMN) and sport.hor_till(namn):
        return sport.typ(namn)
    if re.search(r"booster.*\b(display|dispaly|box)\b|\bdisplay\b|\b(japansk|engelsk) box\b|\bbox\b.*booster|\(\d\d boosters\)", namn, re.I) and not re.search(r"\b(gift|starter|prerelease|illustration|carbonite tin)\b", namn, re.I):
        return "display"
    return "booster" if re.search(r"booster", namn, re.I) and not re.search(r"\bdeck|\bbundle|\btin\b|\bbox\b", namn, re.I) else "ovrigt"


def kortnamn(spel, namn):
    """Spelets namn och tillverkarens tillägg tas bort först i namnet, det står redan ovanför varan."""
    m = {"magic": r"magic:? ?-? ?(the gathering)?|mtg", "onepiece": r"one ?piece", "weiss": r"wei(?:ss|ß) ?-?schwart?z", "lorcana": r"disney lorcana|lorcana", "yugioh": r"yu[- ]?gi[- ]?oh!?|ygo",
         "riftbound": r"riftbound(:? (?:the )?league of legends)?|league of legends:? riftbound", "starwars": r"star wars\W*unlimited|swu", "dragonball": r"dragon ?ball", "digimon": "digimon", "gundam": "gundam",
         "finalfantasy": r"final fantasy|fftcg", "fab": r"flesh (?:and |& |och )?blood", "unionarena": "union arena", "palworld": "palworld", "naruto": "naruto", "cyberpunk": r"cyberpunk(?: 2077)?"}.get(spel)
    namn = namn.replace("\u2011", "-")
    if not m:  # under Fler kortspel måste spelets namn stå kvar
        return namn.strip()
    ut = re.sub(rf"^(?:{m})(?![a-z])(?:[\s:–-]*\(?(?:tcg|ccg|cg|card game|trading card game)\b\)?)?[\s:,|–-]*", "", namn.strip(), flags=re.I).strip()
    kort = re.sub(rf"[\s:,|–-]+(?:{m})$", "", ut, flags=re.I).strip()  # vissa skriver spelets namn sist
    ut = kort if len(kort) > 5 else ut
    if re.match(r"(19|20)\d\d\b", ut):  # Magic 2013, årtalet är setets namn
        return namn.strip()
    ut = ut[:1].upper() + ut[1:] if len(ut) > 5 else namn.strip()
    return " ".join(o if re.search(r"\d", o) else o.capitalize() for o in ut.split()) if ut.isupper() else ut


# One Piece har en kod på varje set. Det gör dem säkra att känna igen, även när namnet skrivs på olika sätt.
OP = {"OP-01": "Romance Dawn", "OP-02": "Paramount War", "OP-03": "Pillars of Strength", "OP-04": "Kingdoms of Intrigue", "OP-05": "Awakening of the New Era", "OP-06": "Wings of the Captain", "OP-07": "500 Years in the Future",
      "OP-08": "Two Legends", "OP-09": "Emperors in the New World", "OP-10": "Royal Blood", "OP-11": "A Fist of Divine Speed", "OP-12": "Legacy of the Master", "OP-13": "Carrying on His Will", "OP-14": "The Azure Sea's Seven",
      "OP-15": "Adventure on Kami's Island", "OP-16": "The Time of Battle", "OP-17": "The World's Strongest Warriors", "OP-18": "The Dominance of God", "EB-01": "Memorial Collection", "EB-02": "Anime 25th Collection",
      "EB-03": "Heroines Edition", "EB-04": "Egghead Crisis", "EB-05": "Heroines Edition Vol. 2", "PRB-01": "The Best", "PRB-02": "The Best Vol. 2"}
_ANDRA = {"OP-07": ["500 years into the future"], "OP-09": ["the four emperors"], "OP-10": ["royal bloodline", "royal lineage"], "OP-12": ["legacy of the masters"], "OP-15": ["adventure on kami island"], "OP-16": ["the moment of decisive battle", "the time of battle", "time of battle"],
          "OP-17": ["world's strongest warriors", "the worlds strongest warriors"], "EB-03": ["heroines"], "EB-05": ["heroines edition vol 2", "heroines edition vol.2"], "PRB-02": ["the best vol 2", "the best vol.2"], "OP-14": ["azure sea's seven"], "OP-04": ["kingdom of intrigue"]}
_KOD = re.compile(r"\b(op|eb|prb)[ -]?(\d\d)\b", re.I)
_BRUS = (r"\b(one ?piece|tcg|ccg|cg|card game|trading|extra|premium|booster|pack(et|s)?|paket|display|box|boosters|bandai|version|edition|utgåva|sealed|the|"
         r"(24|20|10|12|6)[ -]?(st|packs?|boosters?|kort|cards)|max \d+ ?(st)?( per (person|kund|hushåll))?|\d+ ?st)\b")


def op_set(namn):
    koder = {f"{a.upper()}-{b}" for a, b in _KOD.findall(namn)}
    return next(iter(koder)) if len(koder) == 1 and next(iter(koder)) in OP else ""


def tolka(spel, namn):
    """(set, språk, nyckel) som i sortera.py. One Piece jämförs bara när språket står i namnet: en japansk låda
    kostar hälften av en engelsk, så en gissning vore ett felaktigt pris. De andra spelen tyds i lika.py."""
    if spel in sport.NAMN:
        return sport.tolka(spel, namn)
    if spel != "onepiece":
        return lika.tolka(spel, namn)
    s = sortera.enkel(namn)
    sp = sortera.sprak(s)
    kod = op_set(namn)
    if not kod:
        return "", sp, ""
    set_ = f"{kod} {OP[kod]}"
    rest = _KOD.sub(" ", s)
    for n in sorted([sortera.enkel(OP[kod]), *_ANDRA.get(kod, [])], key=len, reverse=True):
        rest = rest.replace(n, " ")
    for _, m in sortera.SPRAK:
        rest = re.sub(m, " ", rest)
    rest = re.sub(r"[^a-z0-9åäö ]+", " ", re.sub(_BRUS, " ", rest))
    form = "box" if re.search(r"\bbox\b|\bdisplay\b", s) else "pack" if "booster" in s else ""
    if not sp or not form or re.sub(_BRUS, " ", rest).split():
        return set_, sp, ""
    return set_, sp, f"{set_}|{sp}|{form}"
