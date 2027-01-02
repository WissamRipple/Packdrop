import json, sys, time, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parents[1] / "vakt"))
import besked, flode, historik, sankt, sortera, spel, tillbehor, tips, vakt

B = {b["id"]: b for b in json.loads((Path(vakt.__file__).with_name("butiker.json")).read_text("utf-8"))}

def cool(*rader):
    return "<nav><a href='/category/pokmon'>Pokémon</a></nav><div class='grid'>" + "".join(
        f"<div class='p'><a href='/product/{s}'><img src='x.jpg'></a><div><a href='https://www.coolcard.se/product/{s}?ref=1'>{n}</a>"
        f"<span>{pr}</span><em>{l}</em><button>{k}</button></div></div>" for s, n, pr, l, k in rader) + "</div>"

class Varulistor(unittest.TestCase):
    """Leksaksaffärens lista innehåller hela leksaksbutiken. Bara oöppnade kort får komma med."""
    L = flode.LISTOR["leksaksaffaren"]

    def rad(self, namn, marke, **k):
        return {"title": f"{namn} - {marke} -  Leksaksaffären", "brand": marke, "price": 229, "sale_price": 229, "currency": "SEK", "availability": "in_stock", "hidden": "0",
                "original_link": f"https://leksaksaffaren.com/oevriga-samlarkort/{abs(hash(namn))}.html", "image_link": "https://leksaksaffaren.b-cdn.net/1/x.jpg", **k}

    def test_bara_korten(self):
        r = [self.rad("Pokemon Delta Reign Booster Display 36st (Max 1 per kund/Hushåll)", "Pokemon TCG", price=3199, sale_price=3199), self.rad("Yu-Gi-Oh! Burst Protocol Booster", "Yu-Gi-Oh!", price=69, sale_price=59),
             self.rad("Star Wars Unlimited Jump to Lightspeed Booster Samlarbilder Hel Box 24-pack", "Panini", availability="out_of_stock"),
             self.rad("One Piece The Great Age of Pirates Booster Hel Box 18 paket", "One Piece"), self.rad("One Piece Stickers 5-Pack Hel Box 30 paket", "One Piece"), self.rad("Pokemon pärm 9-pocket Trick Room", "Pokemon TCG"),
             self.rad("Pokemon Mini Portfolio med Booster Pitch Black", "Pokemon TCG"), self.rad("Pokemon Mjukdjur (20cm) Emolga", "Pokemon", sale_price=160), self.rad("Funko POP! Animation Yu-Gi-Oh! Jaden Yuki 1603", "Funko!"),
             self.rad("Decoden Magic Classic Trinket Box Creator", "Decoden Magic", original_link="https://leksaksaffaren.com/skapande/1.html"), self.rad("Pokemon Delta Reign Booster", "Pokemon TCG", original_link="https://annan.se/oevriga-samlarkort/x"), self.rad("Pokemon Pitch Black Booster", "Pokemon TCG", hidden="1")]
        self.assertEqual([(v["namn"], v["spel"], v["kr"], v["lager"]) for v in flode.kort(r, self.L)],
                         [("Pokemon Delta Reign Booster Display", "", 3199, True), ("Yu-Gi-Oh! Burst Protocol Booster", "yugioh", 59, True), ("Star Wars Unlimited Jump to Lightspeed Booster Hel Box 24-pack", "starwars", 229, False)])
        with self.assertRaises(vakt.Fel):
            flode.kort([self.rad("Pokemon Delta Reign Booster", "Pokemon TCG", currency="EUR")], self.L)

    def test_tillbehor_ur_listan(self):
        r = [self.rad("Pokemon pärm 9-pocket Pitch Black", "Pokemon TCG", price=179, sale_price=149, original_link="https://leksaksaffaren.com/pokemonpaermar/1.html"), self.rad("Ultra Pro 4-Pocket Pro-Binder Eclipse Arctic White", "Ultra Pro", availability="out_of_stock"),
             self.rad("Pokemon Delta Reign Booster Display 36st", "Pokemon TCG"), self.rad("Pokemon Mjukdjur (20cm) Emolga", "Pokemon"), self.rad("Pennor i pärm", "Kontor", original_link="https://leksaksaffaren.com/skapande/2.html")]
        self.assertEqual([(x["sort"], x["namn"], x["kr"]) for x in flode.skydd(r, self.L)], [("parm", "Pokemon pärm 9-pocket Pitch Black", 149)])

    def test_adressen(self):
        self.assertEqual(flode.adress(" https://addrevenue.io/productfeed?c=1&a=987009&m=SE&f=xml&k=prov ", "987009"), "https://addrevenue.io/productfeed?c=1&a=987009&m=SE&f=json&k=prov")
        for u in ("", "https://addrevenue.io/productfeed?c=1&a=988665&f=xml&k=prov", "https://annan.se/productfeed?a=987009&k=prov"):
            with self.assertRaises(vakt.Fel) as f:
                flode.adress(u, "987009")
            self.assertNotIn("prov", str(f.exception))

    def test_vakten_laser_listan(self):
        import tempfile
        b, spara = B["leksaksaffaren"], vakt.MAPP
        with tempfile.TemporaryDirectory() as m:
            vakt.MAPP = Path(m)
            skriv = lambda tid, *r: (Path(m) / b["url"]).write_text(json.dumps({"tid": tid, "alla": 10000, "varor": flode.kort(r, self.L)}))
            try:
                skriv(time.time(), self.rad("Pokemon Delta Reign Booster Display 36st", "Pokemon TCG", price=3199, sale_price=3199), self.rad("Yu-Gi-Oh! Burst Protocol Booster", "Yu-Gi-Oh!"))
                andra = {}
                v, = vakt.skanna(b, None, 0, andra=andra).values()
                self.assertEqual((v["namn"], vakt.tal(v["pris"]), v["lager"], [x["spel"] for x in andra.values()]), ("Delta Reign Booster Display", 3199, True, ["yugioh"]))
                self.assertEqual(vakt.bekrafta(b, [v], None), [v])  # får inte försöka öppna butikens sida
                self.assertEqual(len(vakt.i_lager(b, andra)), 1)
                skriv(time.time())
                self.assertEqual(vakt.skanna(b, None, 0), {})
                skriv(time.time() - 4 * 3600)
                with self.assertRaises(vakt.Fel):
                    vakt.skanna(b, None, 0)
            finally:
                vakt.MAPP = spara

    def test_tom_korthylla(self):
        """HobbyHeroes har tomma korthyllor. Det är inget fel, och det första kortet ska larma."""
        b = B["hobbyheroes"]
        p = lambda n: {"name": n, "permalink": "https://www.hobbyheroes.se/" + n.lower().replace(" ", "-") + "/", "is_in_stock": True, "is_purchasable": True, "categories": [{"name": "Samlarkort &amp; tillbehör"}], "images": [],
                       "prices": {"price": "6900", "currency_code": "SEK", "currency_minor_unit": 2}}
        sida = lambda *n: lambda u: json.dumps([p(x) for x in n]) if "wc/store" in u else '"priceCurrency":"SEK" "price":"69.00"'
        self.assertEqual(vakt.skanna(b, sida("Vattentätt samlarkortsalbum 20 x 25 cm med blå drakar"), 0), {})
        lage, larm = vakt.jamfor(None, {}, 1e6, True)
        self.assertEqual((lage, larm), ({}, []))
        _, larm = vakt.jamfor(lage, vakt.skanna(b, sida("Pokémon Delta Reign Booster"), 0), 2e6, True)
        self.assertEqual([v["namn"] for v in larm], ["Delta Reign Booster"])


class Tillbehor(unittest.TestCase):
    def test_sorter(self):
        for namn, sort in {"Akrylskydd för Pokémon Elite Trainer Box (ETB) – 6 mm": "akryl", "The Acrylic Box: Pokemon Booster Bundle v2": "akryl", "Dragon Shield Matte Sleeves (100) – Black": "sleeves", "Penny Sleeves – 100-pack · 66 × 91 mm": "sleeves",
                           "Dragon Shield Perfect Fit Toploader Sleeve (100-pack)": "sleeves", "Ultra Pro Regular Toploader (25-pack)": "toploader", "Ultra PRO: ONE-TOUCH UV Magnetic Holder - 55pt": "toploader", "Toploader-pärm – 9-Pocket · 288 kort": "parm",
                           "Ultra Pro 9-Pocket Platinum Pages Standard - Clear (10-pack)": "parm", "Deck Box – 100 dubbelsleevade kort": "deckbox", "Ultimate Guard Sidewinder 100+ Xenoskin Orange": "deckbox", "Ultra PRO: Pokémon Spelmatta - Charmander": "matta",
                           "Förvaringslåda för samlarkort – ca 4 000 kort": "forvaring", "Team Bags – 100-pack · 130 × 90 mm": "forvaring", "Slab Case – för PSA, Beckett och CGC": "forvaring",
                           # Allt det här ligger bland tillbehören hos någon butik men är något annat.
                           "AK Interactive - 3GEN Acrylics - Graphite": "", "Pokémon TCG: 151 Ultra-Premium Collection + akrylskydd (Engelsk)": "", "Delta Reign - Sleeved Booster Display (24)": "", "Pokemon Card 151 Booster Display Box (sv2a) (Japansk)": "",
                           "Pokémon 30th Celebration Binder Collection": "", "Panini FIFA World Cup 2026 Officiellt Sticker Album": "", "Ebon Stronghold": "", "Savvy Profiteer (171) - TRK": "", "Demon Slayer - Holografisk Akryl Ställ - Tanjiro - 15cm": "",
                           "Hot Wheels Akrylfodral för Premium Card i 1:64": "", "Pokemon 30th Celebration set Sylveon EX Card Box (Kinesisk)": "", "7 Wonders Duel Insats V2 – Effektiv Förvaring": "",
                           "Codex: Space Marines (11TH Edition)": "", "Codie, Ravenous Codex": "", "Belly Binder Magstöd Svart L/Xl": "", "Genshin Impact - Klee - Acrylic Mobilställ - 17cm": "", "Metal Earth Displaykub i Akryl 1 – 10,15×12,7×10,15 cm": "",
                           "Förvaringsflaska 2 Fack Croco Green": "", "Paladin Sleeves - Marcus 67x67": "", "One Piece Manga Sleeve Logo 21 x 16 cm": "", "One Piece Korthållare Luffy Jolly Roger Svart 10 cm": "",
                           "Evoretro korthållare 50-pack semi-rigid 8 x 12 cm": "toploader", "Evoretro akrylställ för PSA-graderade kort 3 mm": "akryl", "Pokemon 151 Sleeves / Deck Protectors - 65st [Från Elite Trainer Box]": "sleeves", "Dragon Shield Card Codex 360 Portfolio": "parm"}.items():
            self.assertEqual(tillbehor.sort(namn), sort, namn)

    def test_samma_vara(self):
        lika = lambda kod, *namn: [self.assertEqual(tillbehor.samma(n), kod, n) for n in namn]
        lika("ULT81222", 'Ultra Pro: Clear Regular 3" x 4" Toploaders (25st)', "Ultra PRO – Regular Toploaders (25-pack)", 'Ultra PRO: 3" x 4" Clear Regular TOPLOADER (25ct)')
        lika("", "Ultra PRO: Toploader Rookie (25st)", "Ultra Pro Toploaders 100pt (25-pack)", "Ultra Pro Regular Toploaders & Card Sleeves (100 pack)", 'Ultra Pro ULTRA CLEAR PLATINUM 3" x 4" Toploader (25-pack)', "Beckett Shield: Toploaders 35pt - 25st")
        lika("ULT81126", "Ultra Pro Penny Sleeves (100st)", "Ultra PRO: Card Sleeves (Penny Sleeves) - 100st")
        lika("DSMBLACK", "Dragon Shield: Matte Black Sleeves (100 ST)", "Dragon Shield Matte Sleeves (100) – Black")
        self.assertNotEqual(tillbehor.samma("Dragon Shield - Matte Midnight Blue (100 Sleeves)"), tillbehor.samma("Dragon Shield - Matte Blue (100 Sleeves)"))
        lika("", "Dragon Shield Matte Dual Sleeves (100-pack) – Blue", "Dragon Shield Japanese size Matte Black (60)", "Dragon Shield Non Glare Matte Black (100)")
        lika("TABETB", "The Acrylic Box - Premium Case for Pokemon Elite Trainer Box (ETB)", "The Acrylic Box: Pokemon Elite Trainer Box")
        self.assertEqual((tillbehor.titel("DSMBLUEMIDNIGHT"), tillbehor.titel("UPOT35"), tillbehor.titel("GGS1")), ("Dragon Shield Matte Midnight Blue, 100-pack", "Ultra Pro One-Touch 35pt", ""))
        self.assertEqual([tillbehor.kod(x) for x in ("AT-11002", "UGD-010108", "GGS40182ML", "12345", "LAGER-0001")], ["AT11002", "UGD010108", "GGS40182ML", "", ""])

    def test_varianter_och_filen(self):
        b = {"namn": "X", "url": "https://x.se/collections/a", "typ": "shopify"}
        v = lambda t, pris, sku="", finns=True, id=1: {"id": id, "title": t, "price": pris, "sku": sku, "available": finns}
        p = lambda titel, *vs: {"title": titel, "handle": tillbehor.sortera.enkel(titel).replace(" ", "-"), "product_type": "", "images": [{"src": "https://cdn.shopify.com/s/files/1/a.jpg"}], "variants": list(vs)}
        r = tillbehor.shopify(json.dumps({"products": [p("Dragon Shield Matte Sleeves (100)", v("Black", "119.00", "AT-11002", id=5), v("Ruby", "109.00", "AT-11037", id=6), v("Blue", "119.00", "AT-11003", False)),
                                                       p("Ultra Pro Toploader (st/flerpack)", v("1st", "4.00"), v("25-pack", "45.00")), p("FÖRHANDSBOKNING – Akrylskydd för ETB", v("Default Title", "199.00")), p("Akrylskydd för ETB", v("Default Title", "199.00", id=9))]}), b)
        self.assertEqual([(x["namn"], x["kr"], x["kod"]) for x in r], [("Dragon Shield Matte Sleeves (100) – Black", 119, "DSMBLACK"), ("Dragon Shield Matte Sleeves (100) – Ruby", 109, "DSMRUBY"), ("Ultra Pro Toploader (st/flerpack) – 1st", 4, ""), ("Akrylskydd för ETB", 199, "")])
        ihop = tillbehor.ihop([dict(x) for x in r] + [{**r[0], "butik": "Y", "kr": 89, "url": "https://y.se/1", "grund": "https://y.se/1"}])
        self.assertEqual(sorted((x["butik"], x["kr"], bool(x.get("jfr"))) for x in ihop if x["kod"] == "DSMBLACK"), [("X", 119, True), ("Y", 89, True)])
        fil = tillbehor.packa(ihop, 2)
        self.assertEqual((fil["butiker"], fil["titlar"]), ([["X", "https://x.se"], ["Y", "https://y.se"]], {"DSMBLACK": "Dragon Shield Matte Black, 100-pack"}))
        self.assertIn(["akryl", 0, "Akrylskydd för ETB", 199, "/products/akrylskydd-for-etb", "~a.jpg", 9], fil["varor"])


class OppnasLive(unittest.TestCase):
    def test_bara_i_sandning(self):
        """Paket som butiken öppnar i sin sändning är inte till salu oöppnade. Får kunden välja själv är de kvar."""
        rad = lambda namn, h: {"title": namn, "handle": h, "vendor": "Pokémon", "variants": [{"id": 1, "available": True, "price": "179"}], "images": []}
        text = json.dumps({"products": [rad("Black Bolt Booster Pack", "black-bolt-oppnas-live"), rad("White Flare Booster Pack", "white-flare-booster-pack"), rad("One Piece OP13 Booster Pack", "op13-oppnas-live")]})
        andra, svar = {}, lambda u, *a: text if "products.json" in u else '<meta property="og:price:currency" content="SEK">'
        self.assertEqual([v["namn"] for v in vakt.skanna(B["tcgcardhouse"], svar, 0, andra).values()], ["White Flare Booster Pack"])
        self.assertEqual(andra, {})
        self.assertEqual(len(vakt.skanna(B["spelparken"], svar, 0)), 2)


class Besked(unittest.TestCase):
    def test_en_gang_och_slut(self):
        b = [{"id": "besked-1", "till": "2026-12-28T20:00:00+01:00", "rubrik": "R", "text": "T", "url": "https://packtown.se/"}]
        nu, l = 1798300000, [{"id": "x-1", "tid": 1798200000000}]
        ett = besked.lagg_in(l, b, nu)
        self.assertEqual([x["id"] for x in ett], ["besked-1", "x-1"])
        tva = besked.lagg_in([{"id": "x-2", "tid": 1798300500000}, *ett], b, nu + 600)
        self.assertEqual([(x["id"], x["tid"]) for x in tva], [("x-2", 1798300500000), ("besked-1", 1798300000000), ("x-1", 1798200000000)])  # samma tid, plingar inte igen
        self.assertEqual([x["id"] for x in besked.lagg_in(tva, b, nu + 9e5)], ["x-2", "x-1"])
        self.assertFalse(vakt.UTAN.search(json.loads(Path(besked.__file__).with_name("besked.json").read_text("utf-8"))[0]["text"]))


class Tips(unittest.TestCase):
    def test_vackning(self):
        nu, hus = 1e9, {"n1": ("ICA Maxi Torslanda", "Gatan 1", 57.71, 11.77), "n2": ("Coop Kiruna", "", 67.86, 20.22)}
        orter = {"Göteborg": [57.707, 11.967], "Kungälv": [57.871, 11.98], "Malmö": [55.6, 13.0]}
        r = lambda b, h, l="finns", s="pokemon", min=5: {"b": b, "s": s, "l": l, "v": [], "t": int((nu - min * 60) * 1000), "h": h}
        ut = tips.ihop([r("n1", "a"), r("okand", "a"), r("n2", "b", min=400)], hus, orter, nu)
        self.assertEqual((list(ut["hus"]), ut["hus"]["n1"]["o"], len(ut["tips"])), (["n1"], ["Göteborg", "Kungälv"], 1))
        self.assertEqual(tips.amnen({}, ut), ["tips-goteborg", "tips-kungalv"])
        self.assertEqual(tips.amnen(ut, tips.ihop([r("n1", "a"), r("n1", "b", min=1)], hus, orter, nu)), [])        # en bekräftelse väcker ingen
        self.assertEqual(tips.amnen({}, tips.ihop([r("n1", "a"), r("n1", "b", "slut", min=1)], hus, orter, nu)), [])  # sist sedd tom
        self.assertEqual(len(tips.amnen(ut, tips.ihop([r("n1", "a"), r("n1", "a", s="onepiece")], hus, orter, nu))), 2)

    def test_rad(self):
        d = {"name": "x/tips/n1_pokemon_abc", "fields": {"butik": {"stringValue": "n1"}, "spel": {"stringValue": "pokemon"}, "lage": {"stringValue": "slut"}, "varor": {"arrayValue": {}}, "tid": {"timestampValue": "2026-12-26T17:09:06.384Z"}}}
        self.assertEqual(tips.rad(d), {"b": "n1", "s": "pokemon", "l": "slut", "v": [], "t": 1798304946384, "h": "abc"})
        self.assertGreater(len(tips.butiker()), 8000)

    def test_gekas_nar_hela_vastkusten(self):
        orter = json.loads((Path(__file__).parents[1] / "spana/orter.json").read_text("utf-8"))
        nu = time.time()
        rad = lambda b: {"b": b, "s": "pokemon", "l": "finns", "v": [], "t": int(nu * 1000) - 60000, "h": "a"}
        ut = tips.ihop([rad("wotig1"), rad("w22g78e")], tips.butiker(), orter, nu)["hus"]
        self.assertLessEqual({"Ullared", "Göteborg", "Varberg", "Falkenberg", "Halmstad", "Borås"}, set(ut["wotig1"]["o"]))
        self.assertNotIn("Malmö", ut["wotig1"]["o"])
        self.assertNotIn("Göteborg", ut["w22g78e"]["o"])   # Ica i samma by väcker bara de nära


class AndraSpel(unittest.TestCase):
    def test_ratt_spel(self):
        for namn, kat, v in (("One Piece Card Game: OP16 - The Time of Battle Booster Box", "", "onepiece"), ("Weiß Schwarz – Frieren Booster Box - Japansk", "", "weiss"), ("Magic: The Gathering - Final Fantasy Play Booster", "Final Fantasy", "magic"),
                             ("Pixar Characters Booster Pack", "Disney|Weiss Schwarz", "weiss"), ("Final Fantasy TCG - Starter Deck 2025", "", "finalfantasy"), ("Altered TCG: Trial by Frost Booster", "Magic", "ovriga"), ("Pitch Black Booster", "Pokemon", ""),
                             ("Star Wars: Unlimited - Homeworlds Booster Box", "", "starwars"), ("Topps Star Wars Booster", "", "")):
            self.assertEqual(spel.vilket(namn, kat), v, namn)

    def test_loskort_ar_ingen_lada(self):
        for n in ("Vault of Champions [Star Trek Commander]", "Gandalf, Spark Starter (Borderless) [The Hobbit]", "Potioner's Trove [Secrets of Strixhaven]"):
            self.assertFalse(spel.duger(n), n)
        for n in ("Starter Deck Heavy Dominion [ST-14]", "Shadow Specters, Special Edition [3 Boosters + Promo i en liten låda]", "Premium Heroines Set [PB-18]", "Into the Inklands - Deck - Ruby/Sapphire [ Moana & Scrooge McDuck ]"):
            self.assertTrue(spel.duger(n), n)

    def test_nya_spel_och_koder(self):
        for namn, kat, v in (("Star Wars™: Unlimited - Icons Booster Pack", "", "starwars"), ("OP-18 The Dominance of God – Booster Box (JP)", "Booster Box|Bandai Namco", "onepiece"), ("EB-05 Heroines Edition Vol. 2 – Booster Pack (ENG)", "", "onepiece"),
                             ("Gundam Card Game EB01 Booster", "", "gundam"), ("Raging Roar (FB03) Booster Pack", "", "dragonball"), ("Lorcan: Ursula's Return Booster Pack", "", "lorcana"), ("Secrets of Strixhaven Play Booster Pack", "", "magic"),
                             ("Palworld – Dawn of Palpagos Booster Pack", "Bushiroad", "palworld"), ("KAYOU Naruto: Smriti Collectible Cards Booster", "", "naruto"), ("Cyberpunk TCG Welcome to Night City Booster", "", "cyberpunk"), ("Cyberpunk Red Dice Set: Wet Work", "", ""),
                             ("Sorcery: Contested Realm TCG - Booster Box", "", "ovriga"), ("Hololive: Volume Vortex Booster Display", "", "ovriga"), ("Battle Spirits Saga: Forbidden Magic [ST04] - Starter Deck Yellow", "Magic", "ovriga"), ("Attack of the Vine Sleeved Booster Pack", "", "lorcana"), ("Topps Merlin Chrome Booster", "", ""), ("Delta Reign Booster Bundle", "", "")):
            self.assertEqual(spel.vilket(namn, kat), v, namn)
        for n in ("Magic Final Fantasy Limit Break Commander Deck", "Magic Final Fantasy Commander Deck - Counter Blitz", "Flesh and Blood TCG: Monarch, 1 paket", "Magic The Gathering: Star Trek Draft Night (12 Packs)", "Edge of Eternities Commander Deck - Counter Intelligence", "Dragon Ball Super: Masters Ultra Bout #7 (B34) Booster Display", "Shadowverse Evolve: Starter Deck - #3 Mysteries", "Magic the Gathering: Streets of New Capenna Draft Booster", "Naruto Mythos TCG: Akatsuki Team Set 1st Edition"):
            self.assertTrue(spel.duger(n), n)
        for n in ("Blue-Eyes White Dragon SKE-001 – Starter Deck: Kaiba", "Dragon Ball Z 3D-skumclips för väskor display", "TcgLab Premium Protective Case for One Piece Booster Box", "Q, Stacking the Deck (165) - TRK", "2 PIECE SLIDER BOX - 25 COUNT", "Magic Christmas Chaos Draft Night Torsdag - 300 kr Betalas på plats", "Luffy #112 starter"):
            self.assertFalse(spel.duger(n), n)
        self.assertEqual(spel.kortnamn("ovriga", "Altered TCG: Trial by Frost Booster"), "Altered TCG: Trial by Frost Booster")
        self.assertEqual(spel.kortnamn("palworld", "Palworld: Dawn of Palpagos Booster Box"), "Dawn of Palpagos Booster Box")

    def test_namnet_stadas(self):
        self.assertEqual([spel.kortnamn("magic", n) for n in ("Magic The Gathering | Star Trek Bundle (engelsk)", "Magic 2013 Booster Pack", "Magic: The Gathering - Star Trek Play Booster")] + [spel.kortnamn("yugioh", "Yu\u2011Gi\u2011Oh! TCG - Amazing Defenders - Booster"), spel.kortnamn("yugioh", "Blazing Dominion Booster Yu Gi Oh"), spel.kortnamn("fab", "Flesh Blood Tcg High Seas Booster Flesh Blood")], ["Star Trek Bundle (engelsk)", "Magic 2013 Booster Pack", "Star Trek Play Booster", "Amazing Defenders - Booster", "Blazing Dominion Booster", "High Seas Booster"])
        kort = lambda n: f"<div><a href='/p/x'><h3>{n}</h3></a><p>1 899 kr</p><p>Köp</p></div>"
        b = {**B["packdrop"], "lank": "^/p/"}
        for n, v in (("30th Celebration Elite Trainer Box 1 899 kr", "30th Celebration Elite Trainer Box"), ("Ultra Premium Collection: Day 4 999 kr", "Ultra Premium Collection: Day"), ("Venusaur EX Premium Collection | VB-EX-PC-001", "Venusaur EX Premium Collection"), ("Scarlet & Violet 151 Booster", "Scarlet & Violet 151 Booster")):
            self.assertEqual([x["namn"] for x in vakt.varor_html(kort(n), b).values()], [v])

    def test_felmarkt_lada(self):
        """Butiken kallar ett paket för 89 kr "booster box". Det skulle se ut som ett jättefynd."""
        rad = lambda n, p, **k: {"namn": n, "bild": "", "pris": p, "lager": True, "url": "u" + n + p, **k}
        b = B["kortarkivet"]
        self.assertEqual([x["namn"] for x in vakt.i_lager(b, dict(enumerate([rad("Mega Brave Booster Box", "89 kr"), rad("Mega Brave Booster Box", "899 kr"), rad("Mega Brave Booster Pack", "39 kr"), rad("One Piece OP-16 Booster Box", "99 kr", spel="onepiece")])))],
                         ["Mega Brave Booster Box", "Mega Brave Booster Pack"])

    def test_borttagen_butik(self):
        """CDON togs bort 27 december. Inget av den får ligga kvar någonstans."""
        for f in ("butiker.json", "spelbutiker.json", "frakt.json"):
            self.assertNotIn("cdon", (Path(vakt.__file__).with_name(f)).read_text("utf-8").lower())

    def test_tyst_lista(self):
        """När listan inte säger något om lagret får varan inte visas förrän dess egen sida är läst."""
        rad = lambda n: {"namn": f"Booster {n}", "pris": "89 kr", "lager": True, "flera": False, "url": f"https://x.se/{n}"}
        sida = '<script type="application/ld+json">{"@type":"Offer","price":"89.00","priceCurrency":"SEK","availability":"InStock"}</script>'
        for tyst, vantat in ((True, None), (False, True)):
            varor = {n: rad(n) for n in range(80)}
            vakt.redda_priser(varor, {}, lambda u, *_: sida, 1e9, vila=0, lita=True, tyst=tyst)
            self.assertEqual([varor[0]["lager"], varor[79]["lager"]], [True, vantat])

    def test_pokemon_utan_ordet(self):
        """Många butiker skriver bara setets namn. Kända set räcker, men inget annat kortspel får smyga med."""
        b = {"bara": "pok[eé]mon"}
        for n in ("Delta Reign Booster Bundle", "Scarlet & Violet Base Booster Pack", "Gem Pack Vol. 7 Booster pack (Kinesisk)", "151C: Collect 151 Jumbo Journey Booster Box (CHN)", "Black bolt booster pack (S-Chinese)", "Storm Esmaralda booster pack", "151 Booster Pack (Japansk)"):
            self.assertTrue(vakt.pokemon(b, n, "Booster Pack"), n)
        for n, g in (("OP-16 Booster Pack: The Time of Battle", ""), ("Naruto Mythos Booster Pack", ""), ("Topps Perfect Order Booster", "Topps"), ("Attack of the Vine Sleeved Booster Pack", ""), ("Delta Reign Charizard ex 199/165", ""), ("Secrets of Strixhaven Play Booster Pack", "")):
            self.assertFalse(vakt.pokemon(b, n, g), n)

    def test_filtren_slapper_fram(self):
        ja = lambda n: bool(vakt.MED.search(n)) and not vakt.UTAN.search(n)
        for n in ("Delta Reign Sleeved Booster Pack", "30th Celebration Binder Collection", "Mega Lucario ex League Battle Deck", "Chasing Glory Together Jumbo Booster Box (6 Pack) (CH)", "MEGA Starter Set ex Eevee ex (JP)", "30th Celebration Card Set First Partner Gen 9 (JPN)", "Paldea Evolved Fun Pack",
                  "Black Bolt & White Flare Card File Set (Japansk)", "Stellar Crystal Coin Set (Kinesisk)", "Super-Premium-samlingsbox", "Dream League Sun & Moon SM11b: Booster Pack – japanska", "Chasing Glory Together Jumbo Box (Kinesisk)", "30th Celebration Mini Tin – Slumpmässigt motiv (1 st)", "Storm Emeralda (M6) – japanskt paket", "30th Celebration Figure Collection Mew", "30th Celebration Classic Collection Booster"):
            self.assertTrue(ja(n), n)
        for n in ("Booster-prenumeration Pokémon Asien Stor", "Card Sleeves 65-pack box", "9-Pocket Pro Binder box", "Lapras Jumbo Card box", "Holly Box Gardevoir Light Up Figure", "Zacian V 138/202 Holo – 30th Celebration – Classic Collection", "Laliga mega tin", "Hot wheels booster", "PET-skydd för Booster Box, 10-pack",
                  "Delta Reign 24 Sleeved Booster Case", "Regionals League Cup box", "Crobat G – 30th Celebration: Classic Collection 47"):
            self.assertFalse(ja(n), n)
        self.assertEqual([vakt.typ(n) for n in ("30th Celebration Card Set", "MEGA Starter Set ex", "Chasing Glory Together Jumbo Booster Box", "Delta Reign Sleeved Booster Pack")], ["ovrigt", "ovrigt", "display", "booster"])

    def test_bara_oppnade_paket(self):
        for namn in ("One Piece Card Game: OP05 Booster Pack", "Yu-Gi-Oh! Dark World Structure Deck", "Lorcana Hyperia City Illumineer's Trove", "Disney Lorcana – Single-Player Starter Deck", "Magic Commander Deck", "Riftbound Proving Grounds"):
            self.assertTrue(spel.duger(namn), namn)
        for namn in ("Banpresto One Piece Nami figur box", "One Piece Official Sleeves (70 pack) box", "PSA 10 Luffy OP17 booster", "LEGO One Piece box", "Gatherers Tavern - Magic: DOMARU Box", "Ultra PRO Magic Deck Box", "One Piece booster box case (12)", "Pokémon booster box",
                     "The Acrylic Box - Case for One Piece Booster Box", "Zoro OP01-025 booster promo", "One Piece Playmat box"):
            self.assertFalse(spel.duger(namn), namn)

    def test_samma_lada(self):
        lika = ["One Piece Card Game: Romance Dawn [OP-01] Booster Box (Japansk version)", "One Piece Card Game: OP01 - Romance Dawn Booster Box (JPN)", "One Piece OP-01 – japansk box", "One Piece TCG: Romance Dawn Booster Display (24 packs) (OP-01) - Japansk"]
        self.assertEqual({spel.tolka("onepiece", n)[2] for n in lika}, {"OP-01 Romance Dawn|ja|box"})
        self.assertEqual(spel.tolka("onepiece", "One Piece OP01 Romance Dawn Booster Pack (ENG)")[2], "OP-01 Romance Dawn|en|pack")
        for n in ("One Piece Card Game: OP01 - Romance Dawn Booster Box", "One Piece OP01 Romance Dawn Booster Box Case (JP)", "One Piece OP15/EB04 Booster Box (JP)", "One Piece OPC01 Slim Booster Box (Kinesisk)", "One Piece OP01 Romance Dawn Double Pack box (JP)"):
            self.assertEqual(spel.tolka("onepiece", n)[2], "", n)  # utan språk, eller något annat än en vanlig låda

    def test_samma_i_alla_spel(self):
        """Samma vara skriven på olika sätt hamnar ihop, och det som skiljer sig åt i pris gör det inte."""
        lika = [("magic", "Star Trek Klingon Fury Commander Deck", ["Star Trek Commander Deck - Klingon Fury", "Commander Deck - Star Trek: Klingon Fury", "Star Trek - Klingon Fury Deck", "Star Trek Commander Decks: Klingon Fury (RWB)", "Star Trek - Klingon Fury Commander Deck (Max 1. per kund)"]),
                ("magic", "Star Trek Klingon Fury Collector's Edition Commander Deck", ["Star Trek Klingon Fury Collectors Editions Commander Deck", "Commander: Star Trek: \"Klingon Fury\" Commander Deck: Collector's Edition", "Star Trek Collector Commander Deck: Klingon Fury"]),
                ("magic", "Marvel's Spider-Man Play Booster Box", ["Marvel’s Spider-Man, Play Booster Display (30 Boosters)", "Spider-Man Play Booster Box", "Play Booster Display Box - Marvel's Spider-Man", "Marvels Spider Man Play Booster Display (30 stycken)"]),
                ("magic", "Foundations Play Booster", ["Foundations, 1 PLAY Booster", "Foundations Play Booster Pack (14 Kort)", "Play Booster Pack - Foundations"]),
                ("magic", "Reality Fracture Collector Booster Box", ["Reality Fracture Collector Booster Box (Max 2st/hushåll)", "Reality Fracture Collector Booster Display (12 Packs)"]),
                ("lorcana", "Azurite Sea Booster Box", ["Azurite Sea - Display (24 Boosters)", "Azurite Sea – Booster/Display Box", "Azurite Sea Booster Box (Engelsk) – Set 6"]),
                ("yugioh", "Battles of Legend: Glorious Gallery Booster Box", ["Battle of Legend: Glorious Gallery, Booster / Display", "Battles of Legend: Glorious Gallery Booster Box 1st Edition (Engelsk)"]),
                ("starwars", "Jump to Lightspeed Booster Box", ["Set 4: Jump to Lightspeed - Booster Box", "Jump to Lightspeed (24 boosters)", "FFG - Star Wars: Unlimited - Jump to Lightspeed Booster Display (24 Booster)"]),
                ("riftbound", "Radiance Booster Box", ["Radiance Booster Display (24 packs) (Max 1 per kund)", "LoL TCG Radiance Booster Display (24 Boosters)"]),
                ("digimon", "Ignition of X Booster", ["Ignition of X BT-27 Booster", "Booster Pack - Ignition of X BT27"]),
                ("gundam", "Heavy Dominion Starter Deck", ["ST14 - Heavy Dominion Starter Deck", "Starter Deck Heavy Dominion [ST-14]"]),
                ("naruto", "Shinobi Shiren 1st Edition Booster", ["Mythos TCG - Set 02 - Shinobi Shiren - Booster Pack (1st Edition)", "Mythos: Shinobi Shiren 1st Edition Booster Pack (10 Kort) (1st Wave)"])]
        for g, visas, namn in lika:
            for n in namn:
                self.assertEqual(spel.tolka(g, n)[2].split("|")[:2], [visas, "en"], n)
        inget = [("magic", "Star Trek Commander Deck"), ("magic", "Star Trek Scene Box"), ("magic", "Foundations, 3 PLAY Booster"), ("magic", "Aetherdrift Play Booster Box OBS halv display"), ("magic", "Core Set 2019, 1 Booster - RYSKA"), ("magic", "Starter Deck - Ice Age (FR)"),
                 ("magic", "Edge of Eternities, Commander Deck x 2 (Counter Intelligence + World Shaper)"), ("lorcana", "Into the Inklands - Booster x 3"), ("fab", "Armory Deck Zyggy – FR"), ("yugioh", "Structure Deck: Seto Kaiba Display (8)"),
                 ("starwars", "A Lawless Time Spotlight Deck"), ("weiss", "Persona: 30th Anniversary Booster Box"), ("palworld", "Legends Awaken Booster Box"), ("ovriga", "Kayou My Little Pony Discord Booster Box (20 paket)")]
        for g, n in inget:
            self.assertEqual(spel.tolka(g, n)[2], "", n)
        olika = [("magic", "Foundations Play Booster", "Foundations Jumpstart Booster"), ("magic", "Star Trek Bundle", "Star Trek Beam Me Up Bundle"), ("lorcana", "Hyperia City Booster", "Hyperia City Sleeved Booster"), ("lorcana", "Hyperia City Booster (Japansk)", "Hyperia City Booster"),
                 ("naruto", "Mythos Konoha Shido 1st Edition Booster Pack", "Mythos Konoha Shido 2nd Edition Booster Pack"), ("starwars", "Homeworlds Booster Box", "Homeworlds Carbonite Booster Box"), ("yugioh", "Light of Destruction Booster Box", "Light of Destruction Booster Box (Unlimited)")]
        for g, a, b in olika:
            self.assertNotEqual(spel.tolka(g, a)[2], spel.tolka(g, b)[2], a)
        self.assertEqual(spel.tolka("magic", "Foundations Play Booster"), ("Foundations", "", "Foundations Play Booster|en|s-playpack"))  # språket visas bara när butiken skrivit det

    def test_sort_och_namn(self):
        for n, t in (("One Piece OP16 Booster Box", "display"), ("Magic Star Trek Play Booster Display", "display"), ("One Piece OP16 Booster Pack", "booster"), ("Lorcana Starter Deck", "ovrigt"), ("Magic Foundations Bundle", "ovrigt"), ("Star Wars: Unlimited – Twilight (24 boosters)", "display")):
            self.assertEqual(spel.typ(n), t, n)
        self.assertEqual(spel.kortnamn("onepiece", "One Piece Card Game: OP16 - The Time of Battle Booster Box"), "OP16 - The Time of Battle Booster Box")
        self.assertEqual(spel.kortnamn("magic", "MAGIC: THE GATHERING - REALITY FRACTURE PLAY BOOSTER"), "Reality Fracture Play Booster")

    def test_egna_filer(self):
        import contextlib, io, tempfile
        p = lambda t, a, ven: {"title": t, "handle": t.lower().replace(" ", "-"), "vendor": ven, "variants": [{"available": a, "price": "89.00"}]}
        text = json.dumps({"products": [p("Lost Thunder Booster Pack", True, "Pokémon"), p("One Piece OP16 Booster Pack (JP)", True, "Bandai"), p("One Piece Zoro figur box", True, "Bandai")]})
        v = vakt.andra_shopify(text, B["tcgstore"])
        self.assertEqual([(x["namn"], x["spel"]) for x in v.values()], [("One Piece OP16 Booster Pack (JP)", "onepiece")])
        self.assertEqual([x["namn"] for x in vakt.varor_shopify(text, B["tcgstore"]).values()], ["Lost Thunder Booster Pack"])
        slut = {k: {**x, "lager": False} for k, x in v.items()}
        with tempfile.TemporaryDirectory() as m, contextlib.redirect_stdout(io.StringIO()):
            m, bu, fore = Path(m), {"tcgstore": B["tcgstore"]}, vakt.bekrafta
            las = lambda f, tomt: json.loads((m / f).read_text("utf-8")) if (m / f).exists() else tomt
            vakt.bekrafta = lambda b, l, h: l
            try:
                lager = vakt.andra_spel(m, las, {"tcgstore@x": 1}, bu, [(bu["tcgstore"], slut), (B["coolcard"], OSError("nere"))])
                self.assertEqual((las("spellarm.json", 0)["larm"], las("spelvaror.json", 0)), ([], []))
                lager = vakt.andra_spel(m, las, lager, bu, [(bu["tcgstore"], v)])
            finally:
                vakt.bekrafta = fore
            self.assertIn("tcgstore@x", lager)  # Pokémonläget rörs inte
            l, = las("spellarm.json", 0)["larm"]
            self.assertEqual((l["rubrik"], l["spel"], l["varor"][0]["namn"], l["varor"][0]["spel"]), ("Tcgstore har fyllt på One Piece", "onepiece", "OP16 Booster Pack (JP)", "onepiece"))
            self.assertEqual(las("spelvaror.json", 0)[0]["kr"], 89)


class Lasa(unittest.TestCase):
    def test_coolcard(self):
        html = cool(("a", "Pokemon Mega Zygarde ex Premium Collection", "749 kr / st", "I lager", "Köp"),
                    ("b", "Pokemon SV8.5 - Prismatic Evolutions Surprise Box", "1 899 kr / st", "Slutsåld", "Info"),
                    ("c", "Pokemon, Pikachu Plush Gosedjur 30cm", "349 kr", "10 st i lager", "Köp"))
        v = vakt.skanna(B["coolcard"], lambda u: html, 0)
        self.assertEqual({k: (x["namn"], x["pris"], x["lager"]) for k, x in v.items()}, {
            "/product/a": ("Mega Zygarde ex Premium Collection", "749 kr", True),
            "/product/b": ("SV8.5 - Prismatic Evolutions Surprise Box", "1 899 kr", False)})
        self.assertEqual(v["/product/a"]["url"], "https://www.coolcard.se/product/a")

    def test_varuhus_och_tider(self):
        rad = lambda u, hus, l, fa=False: {"url": u, "namn": "Booster", "pris": "89 kr", "lager": l, "fa": fa, "hus": hus, "stad": hus.split()[0]}
        h, = vakt.i_lager(B["ahlens"], {1: rad("a", "Göteborg City", True, True), 2: rad("a", "Göteborg Kungsgatan", True), 3: rad("a", "Mora", False)})
        self.assertEqual((h["hus"], h["stader"]), ({"Göteborg City": 1, "Göteborg Kungsgatan": 2}, ["Göteborg"]))
        sida = ("<h3>Åhléns Mora</h3><h3>Åhléns Mora</h3><p>Öppet idag: 10:00 - 16:00</p><b>Adress och kontaktuppgifter</b><p>Kyrkogatan 19</p>"
                "<h3>Åhléns Göteborg City</h3><h3>Åhléns Göteborg City</h3><p>Stängt idag</p><b>Adress och kontaktuppgifter</b>")
        self.assertEqual(vakt.oppettider(lambda u: sida), {"Mora": "10:00-16:00", "Göteborg City": "stängt"})

    def test_lekia(self):
        # Köpknappen syns även när webben är slut eller varan bara kan förbokas. Bara "Online N st" räknas.
        kort = lambda s, n, l: (f"<div><a href='/leksaker/samlarkort/{s}'><img src='/b.jpg'></a><a href='/leksaker/samlarkort/{s}'><p>{n}</p></a>"
                                f"<p>499 kr</p><button>Lägg i varukorgen</button><button>Boka och hämta</button><div>{l}</div></div>")
        html = kort("a", "Pokémon, A Booster Bundle", "Online 3 st</div><div>Finns i 0 butiker") + kort("b", "Pokémon, B Booster Bundle", "Online +10 st") + \
            kort("c", "Pokémon, C Booster Bundle", "Finns ej i lager online</div><div>Finns i 6 butiker") + kort("d", "Pokémon, D Booster Bundle", "Finns i 6 butiker") + \
            kort("e", "FIFA 365 Gift Box", "Online 3 st")
        v = vakt.skanna(B["lekia"], lambda u: html, 0)
        self.assertEqual({k[-1]: (x["pris"], x["lager"]) for k, x in v.items()},
                         {"a": ("499 kr", True), "b": ("499 kr", True), "c": ("499 kr", False), "d": ("499 kr", None)})

    def test_quickbutik(self):
        kort = lambda s, n, l: f"<div><a href='/pokemon/{s}'></a><h2><a href='/pokemon/{s}'>{n}</a></h2><p>795 kr</p><p>{l}</p></div>"
        html = "<ul><li><a href='/pokemon'>Pokemon</a></li></ul>" + kort("x", "Pitch Black Elite Trainer Box", "I lager.") + \
            kort("y", "Silver Tempest Elite Trainer Box", "Produkten är tyvärr slut i lager. :(") + kort("z", "League Challenge tisdag 29 december", "I lager.")
        v = vakt.skanna(B["mtgbutiken"], lambda u: html, 0)
        self.assertEqual({k: x["lager"] for k, x in v.items()}, {"/pokemon/x": True, "/pokemon/y": False})

    def test_shopify(self):
        p = lambda t, a, ven="Pokémon": {"title": t, "handle": t.lower().replace(" ", "-"), "vendor": ven, "variants": [{"available": a, "price": "89.00"}]}
        ld = '<script type="application/ld+json">{"@type":"Offer","price":"89.00","priceCurrency":"SEK"}</script>'
        sidor = {1: [p("Lost Thunder Booster Pack", True), p("Seto Kaiba Structure Deck", True, "Yu-Gi-Oh!"), *(p(f"Gengar {n}", True) for n in range(200))], 2: [p("Pitch Black Booster Bundle", False)]}
        butik = lambda u: json.dumps({"products": sidor.get(int(u.split("page=")[1]), [])}) if "page=" in u else ld
        v = vakt.skanna(B["tcgstore"], butik, 0)
        with self.assertRaisesRegex(vakt.Fel, "kronor"):
            vakt.skanna(B["tcgstore"], lambda u: butik(u).replace("SEK", "USD"), 0)
        with self.assertRaisesRegex(vakt.Fel, "kronor"):
            vakt.skanna(B["tcgstore"], lambda u: butik(u).replace('"price":"89.00","priceC', '"price":"8.90","priceC'), 0)
        self.assertEqual([(x["namn"], x["pris"], x["lager"]) for x in v.values()],
                         [("Lost Thunder Booster Pack", "89 kr", True), ("Pitch Black Booster Bundle", "89 kr", False)])

    def test_sf(self):
        """Listan har antalet på nätet ("1") och i var och en av de fyra butikerna. S010 är Stockholm, S020 Malmö, S030 Göteborg och S040 Linköping."""
        vara = lambda nr, namn, pris, lager, kommande=False: ({"displayName": namn, "slug": "x", "skuCode": nr, "price": {"currency": "SEK", "bestPriceInclVat": pris}, "isUpcoming": kommande,
                                                               "warehouseInventories": [{"warehouseCode": k, "quantity": n} for k, n in lager.items()]})
        varor = [vara("746890", "Pokemon TCG: Ninja Spinner M4 Booster - Japansk", 95, {"S010": 15, "S030": 2}), vara("746891", "Pokemon TCG: Munikis Zero M3 Booster", 75, {"1": 14}), vara("1", "Pokemon TCG: Flowing Fists Booster", 95, {"1": 5}, True),
                 vara("742365", "MTG: The Last Airbender - Play Booster", 99, {"1": 13, "S020": 26}), vara("9", "Pokemon plansch", 99, {"1": 3})]
        bas = "/sv/spel/samlarkortspel-tcg-ccg/"
        html = "".join(f'<a href="{bas}hylla/{v["skuCode"]}/x">x</a>' for v in varor[:4]) + "<script>self.__next_f.push([1," + json.dumps("5:" + json.dumps({"variants": varor}, separators=(",", ":"))) + "])</script>"
        def h(u):
            if "page=1" not in u: raise vakt.urllib.error.HTTPError(u, 404, "", {}, None)
            return html
        self.assertEqual({v["namn"]: (v["pris"], v["lager"]) for v in vakt.skanna(B["sfbok"], h, 0).values()},
                         {"Ninja Spinner M4 Booster - Japansk": ("95 kr", False), "Munikis Zero M3 Booster": ("75 kr", True), "Flowing Fists Booster": ("95 kr", False)})
        v = vakt.skanna(B["sfbokbutik"], h, 0)
        self.assertEqual([(x["hus"], x["stad"], x["fa"]) for x in v.values() if x["lager"]], [("Stockholm Gamla stan (SF)", "Stockholm", False), ("Göteborg Kungsgatan (SF)", "Göteborg", True)])
        x, = vakt.i_lager(B["sfbokbutik"], v)
        self.assertEqual((x["hus"], sorted(x["stader"]), x["url"]), ({"Stockholm Gamla stan (SF)": 2, "Göteborg Kungsgatan (SF)": 1}, ["Göteborg", "Stockholm"], "https://www.sfbok.se" + bas + "hylla/746890/x"))
        b = {**B["sfbokbutik"], "spel": True, "kollektioner": {"": ""}}
        self.assertEqual([(x["spel"], x["hus"]) for x in vakt.skanna(b, h, 0).values() if x["lager"]], [("magic", "Malmö Södra Förstadsgatan (SF)")])

    def test_butikens_egen_lagermarkning(self):
        """Bangerpack visar köpknappen på allt men skriver lagret i varans ruta."""
        ruta = lambda n, l: f"<div data-lager='{l}'><a href='/pokemon/x/{n}'><h3>{n}</h3></a><p>149 kr</p><p>Köp</p><p>Bevaka</p></div>"
        v = vakt.skanna(B["bangerpack"], lambda u: ruta("Lost Origin Booster", "slut") + ruta("Delta Reign Booster", "i-lager"), 0)
        self.assertEqual([x["lager"] for x in v.values()], [False, True])
        sankt = "<div><a href='/pokemon-tcg-x' title='Pokémon TCG: Pitch Black - Elite Trainer Box'>bild</a><h4>Sänkt pris</h4><p>799 kr</p><p>Köp</p></div>"
        self.assertEqual([x["namn"] for x in vakt.varor_html(sankt, B["wobg"]).values()], ["Pokémon TCG: Pitch Black - Elite Trainer Box"])

    def test_ahlens(self):
        p = "/produkter/barn/pokemon-me05-booster-97bd"
        lista = f"<a href='{p}'><h3>Pokémon ME05 booster</h3><p>89 kr</p></a><a href='/produkter/barn/parm-1'><h3>Pärm till Pokékort</h3><p>99 kr</p></a>"
        hus = lambda n, l: f"<li><h3>Åhléns {n}</h3><span>{l}</span><p>Öppet idag 10:00 - 14:00</p><p>Kungsgatan 35, 411 15</p></li>"
        def h(kung, partille):
            sida = "<h1>Pokémon ME05 booster</h1><p>Online: Slut i lager</p>" + hus("Göteborg City", "Slut i lager") + hus("Göteborg Kungsgatan", kung) + hus("Göteborg Partille", partille) + hus("Malmö City", "I lager")
            return lambda u: lista if u.endswith("/pokemon") else sida
        forst = vakt.skanna(B["ahlens"], h("Slut i lager", "Slut i lager"), 0)
        self.assertEqual([(v["hus"], v["lager"]) for v in forst.values()], [("Göteborg City", False), ("Göteborg Kungsgatan", False), ("Göteborg Partille", False), ("Malmö City", True)])
        lage, _ = vakt.jamfor(None, forst, 1e6)
        _, larm = vakt.jamfor(lage, vakt.skanna(B["ahlens"], h("Få i lager", "I lager"), 0), 2e6)
        l, = vakt.gor_larm(B["ahlens"], larm, 2e6)
        self.assertEqual((l["stader"], l["nat"], l["plats"], [v["namn"] for v in l["varor"]]), (["Göteborg"], False, "I varuhuset: Göteborg Kungsgatan, Göteborg Partille", ["ME05 booster"]))

    def test_webhallens_hyllor(self):
        """En rad per vara och butik. En ensam låda som kommit tillbaka visas men larmar inte, och nätlagret räknas inte som hylla."""
        def h(nord, frol, web=0, dag=1):
            p = lambda nr, namn, st, trad="Leksaker/Samlarkortspel (TCG)/Pokémon", **k: {"id": nr, "name": namn, "categoryTree": trad, "stock": {"web": web, "displayCap": 50, "isTrue": True, **st}, "price": {"price": "699.00", "currency": "SEK"}, "release": {"timestamp": dag}, **k}
            sida = json.dumps({"products": [p(1, "Pokemon ME3: Perfect Order Elite Trainer Box", {"27": nord, "34": frol}), p(2, "Pokemon Chaos Rising Booster Bundle", {"15": 9}), p(3, "Magic: Booster", {"27": 9}, "Leksaker/Samlarkortspel (TCG)/Magic")]})
            return lambda u: sida if "page=1&" in u else '{"products":[]}'
        b = B["webhallenbutik"]
        v = vakt.skanna(b, h(1, 0, web=5), 0)
        self.assertEqual(len(v), 2 * len(b["hus"]))
        r, = [x for x in vakt.i_lager(b, v) if "ME3" in x["namn"]]
        self.assertEqual((r["butik"], r["nat"], r["stader"], r["hus"], r["kr"]), ("Webhallen butik", False, ["Göteborg"], {"Göteborg Nordstan": 1}, 699))
        self.assertFalse(vakt.i_lager(b, vakt.skanna(b, h(9, 9, dag=4e9), 0)))  # inte släppt än
        web = vakt.skanna(B["webhallen"], h(9, 9, web=0), 0)
        self.assertEqual({x["lager"] for x in web.values()}, {False})
        lage, _ = vakt.jamfor(None, vakt.skanna(b, h(0, 0), 0), 1e6)
        lage, larm = vakt.jamfor(lage, vakt.skanna(b, h(1, 0), 0), 2e6)
        self.assertEqual(vakt.gor_larm(b, larm, 2e6), [])
        _, larm = vakt.jamfor(lage, vakt.skanna(b, h(1, 12), 0), 2.1e6)
        l, = vakt.gor_larm(b, larm, 2.1e6)
        self.assertEqual((l["stader"], l["nat"], l["plats"], len(l["varor"])), (["Göteborg"], False, "I butiken: Göteborg Frölunda Torg", 1))
        andra = {p[1] for p in json.loads(vakt.re.search(r"const PLATSER=(\[.*?\]);\n", (Path(vakt.__file__).parents[1] / "app/src/main/assets/index.html").read_text("utf-8"))[1]) if p[0] == "Åhléns"}
        self.assertFalse(andra & ({*b["hus"].values()} | {h[0] for h in B["lekiabutik"]["hus"].values()}), "samma namn som ett Åhléns, då visar äldre appar fel hylla")

    def test_lekias_hyllor(self):
        """Antalet butiker står på kortsidan. Vilka det är frågar vi bara om när någon har varan."""
        def h(finns, svar):
            p = lambda nr, namn, n: '{"id":"x","articleNumber":"%s","name":"%s","stockStatus":{"inStockQuantity":0},"mediumImages":[{"url":"/storage/a.jpeg?x=1\\u0026y=2"}],"price":{"unitPriceIncludingVat":949,"discountPriceIncludingVat":null},"storeStockStatus":{"availableInStoresCount":%d},"url":"/leksaker/samlarkort/%s","__typename":"LekiaProductProduct"}' % (nr, namn, n, nr)
            sida = "self.__next_f.push([1,\"" + ("[" + ",".join([p("e1", "Pokémon, Mega 02 Elite Trainer Box", finns), p("p1", "Pokémon SV11 9-Pocket Portfolio", 3), p("b1", "Brainrot booster", 9)]) + "]").replace('"', '\\"') + "\"])"
            fragor = []
            def f(u, data=None, huvud=None):
                if not u.endswith("graphql"): return sida
                fragor.append(json.loads(data)["variables"]["articleNumber"])
                return json.dumps({"data": {"storesWithQuantity": [{"storeName": n, "inStockQuantity": svar.get(n, 0)} for n in b["hus"]]}})
            return f, fragor
        b = B["lekiabutik"]
        f, fragor = h(0, {})
        tom = vakt.skanna(b, f, 0)
        self.assertEqual((len(tom), fragor, {x["lager"] for x in tom.values()}), (len(b["hus"]), [], {False}))
        f, fragor = h(2, {"Allum Lekia": 7, "Visby Lekia": 1})
        v = vakt.skanna(b, f, 0)
        r, = vakt.i_lager(b, v)
        self.assertEqual((fragor, r["namn"], r["kr"], r["bild"], r["stader"], r["hus"]), (["e1"], "Mega 02 Elite Trainer Box", 949, "https://www.lekia.se/storage/a.jpeg?x=1&y=2", ["Partille", "Göteborg", "Visby"], {"Partille Allum (Lekia)": 2, "Visby (Lekia)": 1}))
        lage, _ = vakt.jamfor(None, tom, 1e6)
        l, = vakt.gor_larm(b, vakt.jamfor(lage, v, 2e6)[1], 2e6)
        self.assertEqual((l["stader"], l["plats"], l["rubrik"]), (["Partille", "Göteborg"], "I butiken: Partille Allum", "Lekia butik har fyllt på"))

    def test_gekas_nyheter(self):
        """Gekås visar inte lagret. Färska inlägg om kort larmar, gympapåsar och gamla inlägg gör det inte."""
        from email.utils import formatdate
        i = lambda t, d, txt, n: f"<item><title>{t}</title><link>https://www.gekas.se/{n}</link><pubDate>{formatdate(vakt.time.time() - d * 86400)}</pubDate><description><![CDATA[<p>{txt}</p>]]></description></item>"
        flode = lambda *r: '<?xml version="1.0"?><rss version="2.0"><channel><title>Du sökte efter pokemon</title>' + "".join(r) + "</channel></rss>"
        gammal, pase = i("Nya Pokémonkort", 40, "x", 1), i("Barnens gympapåsar", 1, "Med Pokémon och Bamse", 2)
        lage, larm = vakt.jamfor(None, vakt.skanna(B["gekas"], lambda u: flode(gammal, pase), 0), 1e6)
        self.assertEqual((larm, lage), ([], {}))
        _, larm = vakt.jamfor(lage, vakt.skanna(B["gekas"], lambda u: flode(gammal, pase, i("Nyheter på leksaksavdelningen", 0, "Nu har vi fått in pokémonkort &amp; boxar", 3)), 0), 2e6, True)
        l, = vakt.gor_larm(B["gekas"], larm, 2e6)
        self.assertEqual((l["rubrik"], l["nat"], [v["namn"] for v in l["varor"]], "Göteborg" in l["stader"]), ("Gekås skriver om samlarkort", False, ["Nyheter på leksaksavdelningen"], True))
        with self.assertRaises(vakt.Fel): vakt.skanna(B["gekas"], lambda u: "<html>Underhåll</html>", 0)

    def test_webhallens_tider(self):
        from datetime import date
        s = json.dumps({"stores": [{"id": 27, "abnormalOpenHours": [{"date": "2027-01-01", "opening": None, "closing": None}, {"date": "2026-12-31", "opening": "10:00", "closing": "16:00"}],
            "regularOpenHours": [{"fromWeekday": 1, "toWeekday": 5, "opening": "10:00", "closing": "20:00"}, {"fromWeekday": 6, "toWeekday": None, "opening": "10:00", "closing": "18:00"}, {"fromWeekday": 7, "toWeekday": 7, "opening": "11:00", "closing": "17:00"}]}, {"id": 99, "regularOpenHours": []}]})
        t = lambda *d: vakt.oppettider_webhallen(B["webhallenbutik"], lambda u: s, date(*d))
        self.assertEqual([t(2026, 12, 27), t(2026, 12, 28), t(2027, 1, 2), t(2026, 12, 31), t(2027, 1, 1)], [{"Göteborg Nordstan": x} for x in ("11:00-17:00", "10:00-20:00", "10:00-18:00", "10:00-16:00", "stängt")])

    def test_tysta_butiker(self):
        k = lambda s, n, pr, l="": f"<div><a href='{s}'><h3>{n}</h3></a><p>{pr}</p><p>{l}</p></div>"
        html = "<nav><a href='/products/pokemon'>Pokemon</a><a href='/products/booster-boxar'>Booster Boxar</a></nav>" + k("/products/a", "Aura Seeker Booster box", "895 kr") + k("/products/b", "30th Booster Box Japanese", "", "Slutsåld")
        v = vakt.skanna(B["mysteryshack"], lambda u: html, 0)
        self.assertEqual({n: x["lager"] for n, x in v.items()}, {"/products/a": True, "/products/b": False})

    def test_alphaspel(self):
        """Bara postordern räknas. Det som står i deras butik i Stockholm går inte att beställa."""
        ruta = lambda n, namn, lage, extra="": f'<div class="product"><a href="/1762-pokemon-tcg/{n}-x"><div><img src="/media/{n}.jpg" alt="{namn}"></div><div class="product-name">{namn}<small>{extra}</small></div></a><div class="price"><div class="price">79 kr</div></div><div class="stock">{lage}</div><div>Butiken</div><div>Postorder</div><a class="add-to-cart" href="/checkout/add/{n}">Köp</a></div>'
        html = ruta(1, "Pokemon TCG: Delta Reign Booster Pack", "Fler än 20 i butiken<br>Fler än 20 på postorder") + ruta(2, "Pokemon TCG: Pitch Black Booster Pack", "Första leveransen fullbokad") + ruta(3, "Pokemon TCG: Chaos Rising Booster Pack", "4 i butiken") + ruta(4, "Pokemon TCG: Fusion Strike Booster Pack", "2 på postorder", "(Begagnad)")
        v = vakt.skanna(B["alphaspel"], lambda u: html, 0)
        self.assertEqual([(x["pris"], x["lager"]) for x in v.values()], [("79 kr", True), ("79 kr", False), ("79 kr", False)])
        self.assertTrue(all(n in x["namn"] for n, x in zip(("Delta Reign", "Pitch Black", "Chaos Rising"), v.values())))

    def test_butik_som_lases_mer_sallan(self):
        with self.assertRaises(vakt.Vilar):
            vakt.vilar({"minuter": 25}, time.time() - 600)
        vakt.vilar({"minuter": 25}, time.time() - 1800)
        vakt.vilar({}, time.time())
        self.assertEqual((vakt.gammalt({}), vakt.gammalt({"minuter": 55})), (3600, 5700))
        b = {"id": "x", "typ": "html", "namn": "X", "url": "https://x.se/", "sidor": 1, "minuter": 55}
        (_, svar), *_ = [r for r in vakt.las_spelhyllor({"alphaspel": {**b, "id": "alphaspel"}}, {}, {}, hamta=lambda u: self.fail("butiken ska vara i fred"), sist={"alphaspel": time.time() - 60})]
        self.assertIsInstance(svar, vakt.Vilar)

    def test_shinycards_och_swepoke(self):
        html = "<a href='/pokemon/booster-pack'>Booster Pack</a><div><a href='/pokemon/booster-pack/dr'>Delta Reign Booster Pack</a> 79 kr I lager.</div><div><a href='/pokemon/booster-box/sc'>Stellar Crown Booster Box</a> Ej i lager</div>"
        self.assertEqual([x["lager"] for x in vakt.skanna(B["shinycards"], lambda u: html, 0).values()], [True, False])
        html = "<a href='/pokemon/singles/x'>Gengar</a> <div><a href='/alla-produkter/bb'>30th Booster Bundle</a> 879 kr</div>"
        self.assertEqual([x["lager"] for x in vakt.skanna({**B["swepoke"], "typ": "lista"}, lambda u: html, 0).values()], [True])

    def test_verkliga_fel(self):
        html = "<div style='background-image:url(/b.jpg)'><a href='/pokemon/tins/m'>Mega Ex Tin Summer 2026</a> 399 kr</div>"
        x, = vakt.skanna(B["swepoke"], lambda u: html, 0).values()
        self.assertEqual((x["pris"], x["bild"]), ("399 kr", "https://www.swepoke.se/b.jpg"))
        def h(u):
            if u.endswith("page=2"): raise vakt.urllib.error.HTTPError(u, 404, "", {}, None)
            return cool(("a", "Pokemon Center Booster Box, från POKEMON.", "10 500 kr", "I lager", "Köp"))
        x, = vakt.skanna(B["coolcard"], h, 0).values()
        self.assertEqual((x["namn"], x["pris"]), ("Pokemon Center Booster Box", "10 500 kr"))
        besokt = []
        d = lambda u: besokt.append(u) or json.dumps({"products": [] if "page=2" in u else [{"title": "Booster " + u.split("/")[4], "handle": u.split("/")[4], "variants": []}]})
        hyllor = len(B["dragonslair"]["kollektioner"])
        self.assertEqual(len(vakt.skanna({**B["dragonslair"], "vila": 0}, d, 0)), hyllor)
        self.assertEqual(len(besokt), hyllor)  # en sida som inte är full är den sista, då räcker ett besök per hylla

    def test_tom_sida_ar_fel(self):
        with self.assertRaises(vakt.Fel):
            vakt.skanna(B["coolcard"], lambda u: "<p>Vi bygger om</p>", 0)

def v(**k): return {n: {"namn": n, "pris": "", "url": "u", "lager": l} for n, l in k.items()}

class Jamfora(unittest.TestCase):
    def test_flode(self):
        namn = lambda l: [x["namn"] for x in l]
        lage, l = vakt.jamfor(None, v(a=True, b=False), 1e6); self.assertEqual(l, [])            # första gången
        lage, l = vakt.jamfor(lage, v(a=True, b=True), 1e6 + 600); self.assertEqual(namn(l), ["b"])  # påfylld
        lage, l = vakt.jamfor(lage, v(a=True, b=True), 1e6 + 1200); self.assertEqual(l, [])        # inte igen
        lage, l = vakt.jamfor(lage, v(a=True, b=False), 1e6 + 1800)
        lage, l = vakt.jamfor(lage, v(a=True, b=True), 1e6 + 2400); self.assertEqual(l, [])        # för tätt inpå
        lage, l = vakt.jamfor(lage, v(a=True, b=True, c=True), 1e6 + 3000); self.assertEqual(namn(l), ["c"])  # ny vara

    def test_missad_en_gang_ger_inget_larm(self):
        lage, _ = vakt.jamfor(None, v(a=True, b=True), 1e6)
        lage, _ = vakt.jamfor(lage, v(a=True), 2e6)
        lage, l = vakt.jamfor(lage, v(a=True, b=True), 3e6); self.assertEqual(l, [])
        for t in (4e6, 5e6, 6e6): lage, _ = vakt.jamfor(lage, v(a=True), t)
        lage, l = vakt.jamfor(lage, v(a=True, b=True), 7e6); self.assertEqual(len(l), 1)

    def test_okand_som_visar_sig_finnas_larmar_inte(self):
        """Hos butiker som inte skriver lagret i listan är varan okänd tills dess egen sida är läst. Då har den inte fyllts på."""
        lage, _ = vakt.jamfor(None, v(a=True, b=None), 1e6)
        lage, l = vakt.jamfor(lage, v(a=True, b=True), 2e6); self.assertEqual(l, [])
        lage, _ = vakt.jamfor(lage, v(a=True, b=False), 3e6)
        lage, l = vakt.jamfor(lage, v(a=True, b=True), 4e6); self.assertEqual(len(l), 1)

    def test_robotkontroll_ger_vila(self):
        self.assertTrue(vakt.ROBOTKOLL.search("<html><head><title>Ett ögonblick bara…</title>"))
        self.assertFalse(vakt.ROBOTKOLL.search("<html><head><title>Pokémonkort | HappyCandy</title>"))

    def test_halv_sida_stoppas(self):
        lage, _ = vakt.jamfor(None, v(**{f"p{i}": True for i in range(10)}), 1e6)
        with self.assertRaises(vakt.Fel): vakt.jamfor(lage, v(p1=True), 2e6)

    def test_dubbelkoll_fore_larm(self):
        ld = lambda p, l: '<script type="application/ld+json">{"@type":"Product","offers":{"@type":"Offer","price":"%s","availability":"https://schema.org/%s"}}</script>' % (p, l)
        sidor = {"a": ld("49.00", "InStock"), "b": ld("99", "OutOfStock"), "c": "ingen info", "d": "ingen info"}
        v = [{"namn": n, "pris": "59 kr", "url": n, "flera": n == "d"} for n in "abcde"]
        self.assertEqual([(x["namn"], x["pris"]) for x in vakt.bekrafta(B["shinycards"], v, sidor.__getitem__, 0)], [("a", "49 kr"), ("c", "59 kr"), ("d", "")])  # e gick inte att kolla, då väntar larmet
        self.assertEqual([x["namn"] for x in vakt.bekrafta({**B["sfbok"], "typ": "lista"}, v[:2], sidor.__getitem__, 0)], ["a", "b"])

    def test_hela_korningen(self):
        """Obekräftat larmar inte utan prövas igen, ändrade inställningar larmar inte alls, och felaktiga gamla larm rensas."""
        import tempfile, io, contextlib
        sida, nere = {"a": True, "b": False}, set()
        ld = lambda u: '<script type="application/ld+json">{"@type":"Offer","price":59,"availability":"%s"}</script>' % ("InStock" if sida[u] else "OutOfStock")
        def hamta(u):
            if u in nere: raise OSError
            return ld(u)
        butik = {"id": "x", "namn": "X", "typ": "html", "plats": "", "stader": [], "nat": True, "hem": "h", "url": "u", "lank": "l", "sidor": 1}
        with tempfile.TemporaryDirectory() as m:
            m = Path(m); (m / "butiker.json").write_text(json.dumps([butik]))
            gammalt = [{"id": "packsonpacks-1798153742", "varor": [{"namn": "Booster"}]}, {"id": "y-1", "varor": [{"namn": "Foil Armor Humidity Pack"}]}, {"id": "z-1", "varor": [{"namn": "151 Booster"}]}]
            (m / "larm.json").write_text(json.dumps({"larm": gammalt}))
            spara = vakt.skanna, vakt.hamta, vakt.__file__, vakt.time.sleep
            def kor(**l):
                vakt.skanna = lambda b, *_, **__: {k: {**x, "url": k} for k, x in v(**l).items()}
                with contextlib.redirect_stdout(io.StringIO()): vakt.main(m)
                return [[x["namn"] for x in y["varor"]] for y in json.loads((m / "larm.json").read_text())["larm"]]
            try:
                vakt.hamta, vakt.__file__, vakt.time.sleep = hamta, str(m / "vakt.py"), lambda s: None
                self.assertEqual(kor(a=False, b=False, c=False), [["151 Booster"]])
                nere.add("a")
                self.assertEqual(kor(a=True, b=True), [["151 Booster"]])         # a svarar inte, b är slut på sin egen sida
                nere.clear()
                self.assertEqual(kor(a=True, b=True), [["a"], ["151 Booster"]])  # nu gick a att bekräfta
                self.assertEqual(kor(a=True, b=True), [["a"], ["151 Booster"]])
                sida["b"] = True
                (m / "butiker.json").write_text(json.dumps([{**butik, "tyst": True}]))
                self.assertEqual(kor(a=True, b=True), [["a"], ["151 Booster"]])  # läses på nytt sätt, börjar om tyst
            finally:
                vakt.skanna, vakt.hamta, vakt.__file__, vakt.time.sleep = spara

    def test_flera_priser(self):
        ld = '<script type="application/ld+json">{"@type":"Offer","price":49}</script>'
        rea = lambda: {1: {"namn": "x", "pris": "59 kr", "url": "a", "flera": True, "lager": True}, 2: {"namn": "y", "pris": "9 kr", "url": "b", "lager": True}}
        v = rea(); minne = vakt.redda_priser(v, {}, lambda u: ld, 1e6, 0)
        self.assertEqual((v[1]["pris"], v[2]["pris"]), ("49 kr", "9 kr"))
        def trasig(u): raise OSError
        v = rea(); vakt.redda_priser(v, minne, trasig, 1e6 + 600, 0); self.assertEqual(v[1]["pris"], "49 kr")
        v = rea(); vakt.redda_priser(v, minne, trasig, 1e6 + 9e4, 0); self.assertEqual(v[1]["pris"], "")
        self.assertEqual((vakt.kronor(1899), vakt.kronor(35.6), vakt.PRIS.search("01 129 kr").group()), ("1 899 kr", "35,60 kr", "129 kr"))
        en = {1: {"namn": "x", "pris": "59 kr", "url": "a", "flera": False, "lager": True}}
        vakt.redda_priser(en, {}, lambda u: "inga uppgifter", 1e6, 0); self.assertEqual(en[1]["pris"], "59 kr")
        vakt.redda_priser(en, {}, trasig, 1e6, 0); self.assertEqual(en[1]["pris"], "")

    def test_varianter_och_tusenpunkt(self):
        o = lambda p, l: {"@type": "Offer", "price": p, "availability": "https://schema.org/" + l}
        ld = lambda *x: '<script type="application/ld+json">' + json.dumps({"@type": "Product", "offers": list(x)}) + "</script>"
        self.assertEqual(vakt.fakta(ld(o(299, "OutOfStock"), o(349, "InStock"), o(399, "InStock"))), (349, True))
        self.assertEqual(vakt.fakta(ld(o(299, "OutOfStock"), o(349, "OutOfStock"))), (299, False))
        grupp = {"@type": "ProductGroup", "hasVariant": [{"@type": "Product", "offers": o(2699, "OutOfStock")}, {"@type": "Product", "offers": o(2999, "InStock")}]}
        self.assertEqual(vakt.fakta('<script type="application/ld+json">' + json.dumps(grupp) + "</script>"), (2999, True))
        self.assertEqual([vakt.tal(x) for x in ("3.295", "3.295,50", "3295.00", "1 899 kr", "79,20 kr", "79.2")], [3295, 3295.5, 3295, 1899, 79.2, 79.2])

    def test_egenheter_i_nya_butiker(self):
        kort = '<div><a href="https://www.x.se/product-page/a">Surging Sparks Booster Box Pris 3 899,00 kr</a><p>3 899,00 kr</p></div>'
        v = vakt.varor_html(kort, {"typ": "html", "url": "https://x.se/", "lank": "^/product-page/", "tyst": True})["/product-page/a"]
        self.assertEqual((v["namn"], v["pris"], v["lager"]), ("Surging Sparks Booster Box", "3 899 kr", True))
        kort = '<div><a href="/pokemon-tcg-delta-reign-etb-pok10446-101">x</a> <p>93 kr</p> <b>Köp</b></div>'
        v = vakt.varor_html(kort, {"typ": "html", "url": "https://x.se/", "lank": "^/pokemon-", "slugnamn": True})
        self.assertEqual([x["namn"] for x in v.values()], ["Pokemon Tcg Delta Reign Etb"])
        self.assertEqual(vakt.varor_html(kort, {"typ": "html", "url": "https://x.se/", "lank": "^/pokemon-", "bara": "lorcana"}), {})
        sida = "<h1>Bundle</h1><p>879,00 kr</p><p>I lager</p>"
        self.assertEqual(vakt.varans_sida({"url": "https://x.se/a", "pris": "879 kr"}, lambda u: sida), (879, True))
        self.assertEqual(vakt.varans_sida({"url": "https://x.se/a", "pris": "899 kr"}, lambda u: sida), (None, None))

    def test_utan_moms(self):
        v = {i: {"lager": True, "pris": "79,20 kr", "url": "u"} for i in range(6)}
        with self.assertRaisesRegex(vakt.Fel, "moms"):
            vakt.krav_kronor(B["goblinen"], v, lambda u: "")

    def test_varans_sida_sager_slut(self):
        ld = '<script type="application/ld+json">{"@type":"Offer","price":79,"priceCurrency":"SEK","availability":"OutOfStock"}</script>'
        for lita in (True, False):
            v = {1: {"namn": "x", "pris": "79 kr", "url": "a", "flera": False, "lager": True}}
            vakt.redda_priser(v, {}, lambda u: ld, 1e6, 0, lita=lita); self.assertEqual(v[1]["lager"], not lita)

    def test_antal_bredvid_pris(self):
        html = "<div><a href='/product/n'>Nihil Zero (M3) Booster display (30 Paket)</a><span>30</span><b>999 kr</b> I lager</div><div><a href='/product/z'>Zygarde Collection</a><i>101</i> <b>1 749 kr</b> Köp</div>"
        self.assertEqual([x["pris"] for x in vakt.skanna(B["coolcard"], lambda u: html, 0).values()], ["999 kr", "1 749 kr"])

    def test_annonslank(self):
        b = {**B["coolcard"], "annons": "https://klick.example/?till={url}"}
        l, = vakt.gor_larm(b, [{"namn": "x", "pris": "", "url": "https://a.se/b?c"}], 1)
        self.assertTrue(l["annons"]); self.assertEqual(l["varor"][0]["url"], "https://klick.example/?till=https%3A%2F%2Fa.se%2Fb%3Fc")

class Bilder(unittest.TestCase):
    def test_bilder(self):
        k = lambda i, img: f"<div><a href='/product/{i}'>{img}</a><h3><a href='/product/{i}'>Booster {i}</a></h3>9 kr I lager</div>"
        html = k("a", "<img src='/b/a.jpg'>") + k("b", "<img src='data:image/gif;base64,R0' data-src='//cdn.se/b.jpg'>") + k("c", "<img srcset='https://x.se/c.jpg 200w, https://x.se/c2.jpg 400w'>") + k("d", "")
        v = vakt.skanna(B["coolcard"], lambda u: html, 0)
        self.assertEqual([x["bild"] for x in v.values()], ["https://www.coolcard.se/b/a.jpg", "https://cdn.se/b.jpg", "https://x.se/c2.jpg", ""])
        s = json.dumps({"products": [{"title": "Booster", "handle": "x", "variants": [{"available": True, "price": "9"}], "images": [{"src": "https://cdn.shopify.com/x.jpg"}]}]})
        x, = vakt.varor_shopify(s, B["dragonslair"]).values()
        self.assertEqual(vakt.gor_larm(B["dragonslair"], [x], 1)[0]["varor"][0]["bild"], "https://cdn.shopify.com/x.jpg")
        self.assertEqual(vakt.gor_larm({**B["dragonslair"], "bilder": False}, [x], 1)[0]["varor"][0]["bild"], "")

class Hylla(unittest.TestCase):
    def test_i_lager(self):
        rad = lambda u, l, p="89 kr", **k: {"namn": "ME05 booster", "pris": p, "url": u, "lager": l, **k}
        h = vakt.i_lager(B["ahlens"], {1: rad("a", True, stad="Göteborg"), 2: rad("a", True, stad="Göteborg"), 3: rad("a", True, stad="Lund"), 4: rad("a", False, stad="Mora")})
        self.assertEqual([(v["stader"], v["kr"], v["nat"]) for v in h], [(["Göteborg", "Lund"], 89, False)])
        h = vakt.i_lager(B["coolcard"], {1: rad("a", True, "1 899 kr"), 2: rad("b", True, "44,50 kr"), 3: rad("c", True, ""), 4: rad("d", None)})
        self.assertEqual([v["kr"] for v in h], [1899, 44.5, 0])
        self.assertEqual(B["coolcard"]["stader"], h[0]["stader"])

class Typ(unittest.TestCase):
    def test_typ(self):
        for n, t in {"Delta Reign Elite Trainer Box": "etb", "Phantasmal Flames Booster Box": "display", "Journey Together Booster Display Box": "display",
                     "Delta Reign Booster Bundle": "booster", "Delta Reign 3-Pack Blister": "booster", "Mini Tin Box": "ovrigt", "Lumiose City Mini Tin Display": "ovrigt", "Card Display Set Gift Box Eevee": "ovrigt", "Nihil Zero (M3) Booster display (30 Paket)": "display",
                     "Prismatic Evolutions Surprise Box": "ovrigt", "30th Celebration Battle Deck": "ovrigt"}.items():
            self.assertEqual(vakt.typ(n), t, n)

    def test_tillbehor_sorteras_bort(self):
        for n in ("Evoretro Premium Acrylic Display Case for Pokemon Booster Box", "Phoenix Shield: Pokemon Elite Trainer Crystal Box", "Förvaringslåda (Boosters m.m. ingår ej)",
                  "Foil Armor - 8 gram Humidity Control Pack Display (72 Packs)", "Booster Box Case", "Claydol 15 - Celebrations: Classic Collection - Classic Collection", "Mumin Booster Pack", "Magikarp 4/12 - McDonald's Collection 2016", "Misty's Starmie - #121 - Hanada City Gym Deck",
                  "Re-Ment Pokemon Terrarium Collection Vol. 12", "Akrylhållare till Paldean Fates Premium Collection", "Boltund V Box Promo", "PET Protectors for Booster Display Boxes"):
            self.assertTrue(vakt.UTAN.search(n), n)
        for n in ("Destined Rivals Elite Trainer Box Med Akryl", "Mega Zygarde ex Premium Collection", "151 Booster Bundle", "30th Celebration Classic Collection Booster Pack", "2-Pack Blister 151"):
            self.assertFalse(vakt.UTAN.search(n), n)

class Upc(unittest.TestCase):
    def test_samma_lada_far_samma_nyckel(self):
        k = lambda n: sortera.tolka(n)[2]
        dag = {k(n) for n in ("30th Celebration: Espeon Ultra-Premium Collection - Pokemon", "30th Celebration Ultra-Premium Collection – Day (Engelsk)", "30th Celebration UPC Day")}
        natt = {k(n) for n in ("30th Celebration: Umbreon Ultra-Premium Collection - Pokemon", "Mega: 30th Celebration Night Ultra Premium Collection Box (30 Pack) (ENG)")}
        self.assertEqual((dag, natt), ({"30th Celebration|en|upc|day"}, {"30th Celebration|en|upc|night"}))
        self.assertNotIn(k("30th Celebration Ultra-Premium Collection - Day & Night"), dag | natt)
        for n in ("30th ETB", "30th Anniversary Celebration Elite Trainer Box", "Mega: 30th Celebration Elite Trainer Box (ETB) (9 Pack) (ENG)", "30th Celebration ETB"):
            self.assertEqual(k(n), "30th Celebration|en|etb", n)
        self.assertNotEqual(k("30th Celebration ETB Sealed Case"), "30th Celebration|en|etb")
        for n in ("Mega Evolution - Delta Reign - Booster Box (36)", "Delta Reign Booster Box Display (36-Booster Packs)", "Mega Evolution ME06: Delta Reign, Display / Booster Box *Max 1 per hushåll*", "ME06 Delta Reign Booster Box Display (36 pack)", "Mega Evolution ME06: Delta Reign Booster Box (POK10446-101)", "Delta Reign Booster Box - Pokemon"):
            self.assertEqual(k(n), "Delta Reign|en|box", n)
        for n in ("Mega Evolution - Delta Reign - Sleeved Booster Display (24)", "Mega Evolution: Delta Reign Half Booster Box", "Delta Reign Booster Box (18 Boosters)", "Delta Reign Booster Box Case (6x36)"):
            self.assertNotEqual(k(n), "Delta Reign|en|box", n)
        self.assertEqual(k("Prismatic Evolution ETB"), "Prismatic Evolutions|en|etb")
        self.assertEqual(k("30th Celebration Booster Pack (Förenklad kinesiska)"), "30th Celebration|zh|pack")
        self.assertEqual(k("Team Rocket's Moltres ex Ultra-Premium Collection"), "")


class Historik(unittest.TestCase):
    def test_bara_andringar_sparas(self):
        v = lambda kr, b="A": {"url": "u" + b, "namn": "n", "butik": b, "kr": kr, "nyckel": "k"}
        m = historik.lagg_priser({}, [v(100), v(50, "B")], "d1", {"A", "B"})
        historik.lagg_priser(m, [v(100), v(50, "B")], "d2", {"A", "B"})
        historik.lagg_priser(m, [v(90)], "d3", {"A"})            # B svarade inte, alltså vet vi inget om B
        self.assertEqual((m["uA"][4], m["uB"][4]), ([["d1", 100], ["d3", 90]], [["d1", 50]]))
        historik.lagg_priser(m, [v(100), v(1, "C")], "d3", {"A", "B", "C"})  # tillbaka samma dag, B har sålt slut
        self.assertEqual((m["uA"][4], m["uB"][4]), ([["d1", 100]], [["d1", 50], ["d3", 0]]))

    def test_pafyllningar_en_gang(self):
        l = {"id": "a-1", "tid": 5, "butik": "A", "varor": [{"url": "u", "spel": "magic"}]}
        m = historik.lagg_pafyllt(historik.lagg_pafyllt({}, [l]), [l, {"id": "besked", "tid": 1, "butik": "Packtown", "varor": []}])
        self.assertEqual(m, {"a-1": [5, "A", "magic", "", ["u"]]})


class Sortera(unittest.TestCase):
    def test_samma_vara_far_samma_nyckel(self):
        import sortera
        for nyckel, namn in {
            "Destined Rivals|en|pack": ["Destined Rivals Booster Pack", "Scarlet & Violet 10: Destined Rivals Booster Pack", "Scarlet & Violet: Destined Rivals Booster Pack (SV10)", "Destined Rivals – Booster Pack (ENG)", "Destined Rivals Booster - Pokemon"],
            "Pitch Black|en|pack": ["ME05 booster", "ME05: Pitch Black, 1 Booster", "Mega Evolution 5: Pitch Black Booster Pack"],
            "Storm Emeralda|ja|box": ["M6: Storm Emeralda Booster Box (JP)", "MEGA Storm Emeralda Booster Box (M6) - Japansk", "Storm Emeralda – Booster Box (JP)"],
            "Delta Reign|en|etb": ["Delta Reign – Elite Trainer Box ETB (ENG)", "MEGA EVOLUTION - DELTA REIGN ELITE TRAINER BOX", "Mega Evolution 6: Delta Reign, Elite Trainer Box"]}.items():
            for n in namn:
                self.assertEqual(sortera.tolka(n)[2], nyckel, n)

    def test_olika_saker_blandas_inte(self):
        import sortera
        n = lambda s: sortera.tolka(s)[2]
        olika = ["Black Bolt Booster Box (Japansk)", "Black Bolt Booster Box (KOR)", "Black Bolt Deluxe Booster Box (JPN)", "Black Bolt Booster Pack (Japansk)", "Mega Evolution Elite Trainer Box – Mega Gardevoir", "Mega Evolution Elite Trainer Box – Mega Lucario",
                 "Delta Reign Booster Bundle", "Delta Reign Booster Pack", "Delta Reign Booster Box", "Delta Reign Booster Box Case", "Delta Reign Checklane Spritzee", "Pitch Black Checklane Luxray", "30th Celebration Elite Trainer Box", "30th Celebration – Pokémon Center Elite Trainer Box"]
        self.assertEqual(len({n(x) for x in olika}), len(olika), [n(x) for x in olika])
        # Säljs på flera språk och språket står inte ut: hellre ingen jämförelse.
        self.assertEqual([n(x) for x in ("Storm Emeralda Booster Pack", "Black Bolt Booster Box", "White Flare and Black Bolt Booster Box (JP)", "World Championship Deck")], [""] * 4)

    def test_bara_rimliga_priser_jamfors(self):
        import sortera
        v = lambda butik, kr: {"namn": "Delta Reign Booster Pack", "butik": butik, "kr": kr}
        self.assertEqual([x.get("jfr") for x in sortera.marke([v("A", 79), v("B", 89), v("C", 999)])], [1, 1, None])
        self.assertEqual([x.get("jfr") for x in sortera.marke([v("A", 79), v("A", 89)])], [None, None])


class Prislarm(unittest.TestCase):
    def v(self, kr, url="a", butik="A", nyckel="X|en|etb", jfr=1, nat=True):
        return {"url": url, "butik": butik, "namn": "X ETB", "kr": kr, "nyckel": nyckel, "nat": nat, "stader": [], **({"jfr": 1} if jfr else {})}

    def kor(self, *rundor, svarade=("A", "B", "C")):
        m = {}
        for i, (a, b) in enumerate(zip(rundor, rundor[1:])):
            m = sankt.ny_lista(a, b, m, set(svarade), 1e9 + i * 600)
        return m

    def test_tva_kollar_i_rad(self):
        self.assertEqual(self.kor([self.v(1000)], [self.v(800)])["sankt"], [])
        m = self.kor([self.v(1000)], [self.v(800)], [self.v(800)])
        self.assertEqual([(s["kr"], s["innan"]) for s in m["sankt"]], [(800, 1000)])
        self.assertEqual(self.kor([self.v(1000)], [self.v(800)], [self.v(1000)], [self.v(1000)])["sankt"], [])  # bara en tillfällig miss
        self.assertEqual(self.kor([self.v(1000)], [self.v(800)], [self.v(800)], svarade=())["sankt"], [])  # butiken svarade inte, då är inget bekräftat

    def test_fel_i_butiken(self):
        self.assertEqual(self.kor([self.v(1000)], [self.v(100)], [self.v(100)])["sankt"], [])
        andra = [self.v(1000, "b", "B"), self.v(1000, "c", "C")]
        self.assertEqual(self.kor([self.v(1000), *andra], [self.v(400, jfr=0), *andra], [self.v(400, jfr=0), *andra])["sankt"], [])

    def test_slutar_galla(self):
        r = [self.v(1000)], [self.v(800)], [self.v(800)]
        self.assertEqual(self.kor(*r, [])["sankt"], [])
        self.assertEqual(self.kor(*r, [self.v(900)])["sankt"], [])
        self.assertEqual(len(self.kor(*r, [self.v(800)], [self.v(800)])["sankt"]), 1)
        self.assertEqual(self.kor(*r, [self.v(1000)], [self.v(800)], [self.v(800)])["sankt"], [])  # samma pris fram och tillbaka larmar en gång

    def test_billigast_annars(self):
        b = self.v(700, "b", "B")
        self.assertEqual(self.kor([self.v(1000), b], [self.v(800), b], [self.v(800), b])["sankt"][0]["lagst"], 700)
        bada = [self.v(800), self.v(800, "b", "B")]  # båda sänker samtidigt, då är ingen av dem gammal
        self.assertNotIn("lagst", self.kor([self.v(1000), self.v(1000, "b", "B")], bada, bada)["sankt"][0])


class Server(unittest.TestCase):
    def test_vilka_som_vacks(self):
        import server
        self.assertEqual([server.amne(s) for s in ("Göteborg", "Ängelholm", "Växjö", "Annan stad")], ["stad-goteborg", "stad-angelholm", "stad-vaxjo", "stad-annan-stad"])
        self.assertEqual(server.villkor([{"nat": True, "stader": ["Göteborg"]}, {"nat": False, "stader": ["Lund"]}]), ["'nat' in topics || 'stad-goteborg' in topics || 'stad-lund' in topics"])
        self.assertEqual([v.count("topics") for v in server.villkor([{"nat": False, "stader": list("abcdefg")}])], [5, 2])

    def test_github_vacker_bara_for_nya_larm(self):
        import notis, tempfile, io, contextlib
        skickat, spara = [], (notis.nyckel, notis.server.vack)
        try:
            notis.nyckel, notis.server.vack = lambda: "k", lambda p, l, k, mer: skickat.append(([x["id"] for x in l], mer))
            with tempfile.TemporaryDirectory() as m, contextlib.redirect_stdout(io.StringIO()):
                a, b = Path(m) / "a", Path(m) / "b"
                a.write_text('{"larm":[{"id":"x-1"}]}'); b.write_text('{"larm":[{"id":"y-2"},{"id":"x-1"}]}')
                notis.main(a, b, "f" * 40); notis.main(b, b, "f" * 40)
        finally:
            notis.nyckel, notis.server.vack = spara
        self.assertEqual(skickat, [(["y-2"], {"sha": "f" * 40})])

    def test_misslyckad_vackning_provas_igen(self):
        import server, tempfile, contextlib, io
        with tempfile.TemporaryDirectory() as m:
            m = Path(m); fil = m / "larm.json"; vackta, utlagt, nere = [], [], [True]
            spara = {n: getattr(server, n) for n in ("nyckel", "lagg_ut", "vack")}; kor = server.subprocess.run
            innehall = [[]]
            def vakten(*a, **k):
                fil.write_text(json.dumps({"larm": innehall[0]})); (m / "varor.json").write_text("[]")
                return type("R", (), {"returncode": 0})
            def vack(p, l, k):
                if nere[0]: raise OSError
                vackta.append([x["id"] for x in l])
            try:
                server.nyckel, server.lagg_ut, server.vack, server.subprocess.run = lambda: "k", lambda h, n, d, k: utlagt.append(n), vack, vakten
                minne = {}
                with contextlib.redirect_stdout(io.StringIO()):
                    server.runda(m, "p", "h", minne); self.assertEqual((vackta, utlagt), ([], ["larm.json", "varor.json"]))
                    innehall[0] = [{"id": "a-1", "nat": True, "stader": []}]
                    with self.assertRaises(OSError): server.runda(m, "p", "h", minne)
                    nere[0] = False
                    server.runda(m, "p", "h", minne); server.runda(m, "p", "h", minne)
                self.assertEqual((vackta, utlagt), ([["a-1"]], ["larm.json", "varor.json", "larm.json"]))
            finally:
                server.subprocess.run = kor
                for n, f in spara.items(): setattr(server, n, f)

class Utsalt(unittest.TestCase):
    def test_utsalt_i_listan_ar_slut(self):
        b = {"typ": "html", "url": "https://a.se/", "lank": "^/product/", "tyst": True}
        ut = vakt.varor_html('<ul><li>Utsålt <a href="/product/1">151 Booster Bundle</a> 2 149,00 kr Meddela mig när det är klart</li><li><a href="/product/2">Pitch Black Booster</a> 79,00 kr Lägg till i varukorg</li></ul>', b)
        self.assertEqual([v["lager"] for v in ut.values()], [False, True])


class Frakt(unittest.TestCase):
    B = {"A": {"steg": [[0, 59], [999, 0]], "kalla": "https://a.se/", "prov": ["Frakten kostar 59 kr"]}}

    def test_priset_forsvinner_nar_orden_ar_borta(self):
        import datetime
        import frakt
        d, bra, annan = datetime.date(2026, 12, 27), "<p>Frakten kostar&nbsp;59&nbsp;kr.</p>", "<p>Frakten kostar 79 kr</p>"
        ut, logg = frakt.kolla(self.B, {}, lambda u: bra, d, 0)
        self.assertEqual(ut["A"]["steg"], [[0, 59], [999, 0]])
        self.assertEqual(logg, [])
        ut, logg = frakt.kolla(self.B, ut, lambda u: annan, d, 0)
        self.assertEqual(ut["A"]["steg"][0], [0, 59])
        self.assertEqual(len(logg), 1)
        ut, _ = frakt.kolla(self.B, ut, lambda u: annan, d, 0)
        self.assertEqual(ut["A"]["steg"], [[0, None]])

    def test_ny_butik_som_aldrig_stammt_visar_inget_pris(self):
        import datetime
        import frakt
        ut, _ = frakt.kolla(self.B, {}, lambda u: "<p>Välkommen</p>", datetime.date(2026, 12, 27), 0)
        self.assertEqual(ut["A"]["steg"], [[0, None]])

    def test_kampanj_tar_slut(self):
        import datetime
        import frakt
        b = {"A": {**self.B["A"], "tom": "2027-01-01", "sedan": [[0, 59]]}}
        svar = lambda u: "Frakten kostar 59 kr"
        self.assertEqual(frakt.kolla(b, {}, svar, datetime.date(2027, 1, 1), 0)[0]["A"]["steg"], [[0, 59], [999, 0]])
        self.assertEqual(frakt.kolla(b, {}, svar, datetime.date(2027, 1, 2), 0)[0]["A"]["steg"], [[0, 59]])

    def test_filen_ar_hel(self):
        import json
        from pathlib import Path
        f = json.loads((Path(__file__).parent.parent / "vakt/frakt.json").read_text("utf-8"))
        for namn, b in f.items():
            self.assertTrue(b["kalla"].startswith("https://") and b["prov"], namn)
            self.assertEqual(b["steg"][0][0], 0, namn)
            self.assertEqual([s[0] for s in b["steg"]], sorted(s[0] for s in b["steg"]), namn)


class SkoterSigSjalv(unittest.TestCase):
    """Det som ska fungera även när ingen rör projektet."""
    def test_nya_set(self):
        import lar_set
        import sortera
        kanda = sortera.ENG + sortera.FLER + sortera.SERIER
        s = lambda namn, dag="2027/05/21", serie="Mega Evolution": {"name": namn, "releaseDate": dag, "series": serie}
        self.assertEqual(lar_set.nya([s("Crimson Harbor"), s("Delta Reign"), s("Mega Evolution Promos"), s("Mega Evolution"), s("Pitfall"), s("Old Timers", "2019/01/01"), s("Crimson Harbor")], kanda), ["Crimson Harbor"])
        self.assertEqual(lar_set.nya([s(f"Silver Meadow {a}") for a in "ABCDEFGHIJ"], []), [])  # källan har gjort om sig

    def test_nytt_set_jamfors_bara_med_sprak(self):
        import subprocess
        import sys
        from pathlib import Path
        kod = ("import sys;sys.path.insert(0,'vakt');import pathlib,json;P=pathlib.Path;las=P.read_text;finns=P.exists\n"
               "P.exists=lambda s:True if s.name=='nya_set.json' else finns(s)\nP.read_text=lambda s,*a,**k:json.dumps(['Crimson Harbor']) if s.name=='nya_set.json' else las(s,*a,**k)\n"
               "import sortera;print(sortera.tolka('Crimson Harbor Booster Box')[2]=='',sortera.tolka('Crimson Harbor Booster Box (Engelsk)'))")
        r = subprocess.run([sys.executable, "-c", kod], capture_output=True, text=True, cwd=Path(__file__).parent.parent)
        self.assertIn("True ('Crimson Harbor', 'en', 'Crimson Harbor|en|box')", r.stdout, r.stderr)

    def test_domanen(self):
        import datetime
        import skotsel
        nu = datetime.datetime(2027, 1, 1, tzinfo=datetime.timezone.utc)
        self.assertEqual(skotsel.dagar("state: active\nexpires:          2027-02-01\n", nu), 31)
        self.assertIsNone(skotsel.dagar("domain not found", nu))

    def test_historiken_gallras(self):
        import historik
        nu = 1830000000  # december 2027
        priser = {"slut": ["a", "b", "pokemon", "", [["2026-01-01", 100], ["2026-06-01", 0]]], "gammal": ["a", "b", "pokemon", "", [["2024-01-01", 1], ["2025-01-01", 2], ["2027-01-01", 3]]], "ny": ["a", "b", "pokemon", "", [["2027-12-01", 0]]]}
        fyllt = {"1": [(nu - 500 * 86400) * 1000], "2": [(nu - 5 * 86400) * 1000]}
        historik.gallra(priser, fyllt, "2027-12-28", nu)
        self.assertEqual(sorted(priser), ["gammal", "ny"])
        self.assertEqual(priser["gammal"][4], [["2025-01-01", 2], ["2027-01-01", 3]])
        self.assertEqual(list(fyllt), ["2"])


if __name__ == "__main__": unittest.main()
