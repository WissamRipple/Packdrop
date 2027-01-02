"""Förbokningarna: hellre utelämna en vara än visa fel."""
import json, sys, time, unittest
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "vakt"))
import forbok, vakt

NU = date(2026, 12, 27)
BUT = [{"id": i, "namn": i.title(), "stader": [], "nat": True} for i in ("aa", "bb", "cc", "dd")]


def rad(namn, pris="899 kr", **k):
    return {"namn": namn, "bild": "", "pris": pris, "url": "https://x.se/" + namn.replace(" ", "-"), "lager": True, **k}


class Datum(unittest.TestCase):
    def test_butikernas_satt(self):
        for text, vantat in ((" Releasedatum 6 februari 2027 Upptäck", ("2027-02-06", "")), ("Release Q1 2027. Exakt", ("2027-03-31", "kvartal 1 2027")), ("Release 19 feb. 2027.", ("2027-02-19", "")),
                             ("levereras på angivet releasedatum. Släpps Slutet av Januari", ("2027-01-31", "slutet av januari 2027")), ("Release 25 January 2027 Skickas 24 January 2027", ("2027-01-25", "")), ("Släpps 5/2", ("2027-02-05", "")),
                             ("beräknas finnas i lager 12–16 februari 2027. Släpps officiellt 6 februari 2027.", ("2027-02-06", "")), ("Release Date: August 14, 2026", ("2026-08-14", "")), ("Skickas snabbt", ("", ""))):
            self.assertEqual(forbok.datum_ur(text, NU), vantat, text)

    def test_osakert(self):
        """Utan årtal, eller om när paketen skickas, säger det inget när varan inte säkert är en förbokning."""
        for text in ("Release 18/5. Försenad från leverantören", "INGA BESTÄLLNINGAR SKICKAS FRÅN NU TILL 5:E JANUARI", "Leverans 28 december"):
            self.assertEqual(forbok.datum_ur(text, NU, sakert=False), ("", ""), text)

    def test_tecken(self):
        self.assertTrue(forbok.tecken("Flowing Fists Booster Box – Förhandsbokning")[0])
        self.assertTrue(forbok.tecken("Akatsuki Booster Box", "", "<p>*FÖRBOKNING* Release Q1 2027</p>")[0])
        self.assertTrue(forbok.tecken("30th Box", "", "Sealed box. This is a preorder item.")[0])
        self.assertFalse(forbok.tecken("Pitch Black Booster", "förhandsbokning")[0])  # en gammal etikett räcker inte
        self.assertIsNone(forbok.tecken("Glorious Victors", "", "Förköp din Glorious Victors Booster Box hos oss") and None)
        self.assertIsNone(forbok.tecken("Pitch Black Booster", "", "Ett set som släpps i juli 2025."))


class MonMon(unittest.TestCase):
    """Där skickar man en förfrågan. Rutan är byggd som i butikens andra hyllor."""
    RUTA = '<div class="grupp"><a href="/produkt/{0}"><img alt="{1}" src="/_next/image?url=https%3A%2F%2Fx.se%2Fa.png"/></a><div><a href="/produkt/{0}"><h3>{1}</h3></a><span>{2}</span><p>{3}</p></div></div>'
    B = next(b for b in json.loads((Path(forbok.HAR) / "butiker.json").read_text("utf-8")) if b["id"] == "monmon")

    def las(self, inne):
        return forbok.monmon(lambda u: f"<html><body><a href='/forbestall'>Förbeställ</a><main><h1>Förbeställning</h1><div>{inne}</div></main></body></html>", 0, self.B)

    def test_varor(self):
        r = self.las(self.RUTA.format("a", "Pokemon TCG Delta Reign Booster Box", "1 999 kr", "Släpps 5 mars 2027 Skicka förfrågan") + self.RUTA.format("b", "Pokemon TCG Delta Reign Elite Trainer Box", "699 kr", "Fullbokad"))
        self.assertEqual([(x["spel"], x["pris"], x["boka"], x["datum"]) for x in r], [("pokemon", "1 999 kr", True, "2027-03-05"), ("pokemon", "699 kr", False, "")])

    def test_tomt_ar_inget_fel_men_nytt_utseende_ar(self):
        self.assertEqual(self.las("<p>Inga förbeställningar just nu</p>"), [])
        with self.assertRaises(ValueError):
            self.las("<p>Något helt annat</p>")

    def test_forfragan_markeras(self):
        bok = forbok.Bok({"hyllor": {"monmon": {"tid": time.time(), "rader": [forbok._rad("pokemon", {"namn": "Delta Reign Booster Box", "pris": "1 999 kr", "url": "https://monmon.se/produkt/a"}, True, "2027-03-05")]}}}, NU)
        self.assertEqual([(x["butik"], x["fraga"]) for x in bok.klart([self.B], [])], [("MonMon", 1)])


class Alphaspel(unittest.TestCase):
    def test_en_hylla(self):
        r = lambda n, namn, lage, k, kl="": f'<div class="product"><a href="/947-kortspel/{n}-x"><img src="/media/{n}.jpg"><div class="product-name">{namn}<small></small></div></a><div class="price"><div class="price">1199 kr</div></div><div class="stock">{lage}</div><a class="add-to-cart {kl}">{k}</a></div>'
        sidor = []

        def hamta(u):
            sidor.append(u)
            return r(1, "Gundam Card Game: GD07 Booster Display (24)", "Kommande<br>Släpps 29/1", "Boka") + r(2, "Yu-Gi-Oh! TCG: Pride and Soul Booster Display (24)", "Fullbokad", "Köp", "disabled") + r(3, "theory11 Yellowstone Playing Cards", "Kommande", "Boka")
        x = forbok.alphaspel(hamta, 0)
        self.assertEqual(([(v["spel"], v["boka"], v["url"]) for v in x], len(sidor)), ([("gundam", True, "https://alphaspel.se/947-kortspel/1-x"), ("yugioh", False, "https://alphaspel.se/947-kortspel/2-x")], 1))

    def test_samma_vara_pa_ny_hylla_plingar_inte(self):
        r = lambda u: {"url": u, "boka": 1, "butik": "Alphaspel", "spel": "magic"}
        _, l = forbok.nya([r("https://alphaspel.se/1760-magic/5-x")], {}, 1e9)
        self.assertEqual(forbok.nya([r("https://alphaspel.se/947-kortspel/5-x")], l, 1e9 + 20000)[0], [])


class Dela(unittest.TestCase):
    def kor(self, varor, minne=None, ilager=()):
        bok = forbok.Bok(minne, NU)
        for b, v in varor:
            bok.dela(b, v)
        return bok, bok.klart(BUT, list(ilager))

    def test_oslappt_ar_inte_i_lager(self):
        """MTGbutiken skriver "I lager" på ett set som släpps i februari."""
        v = {"a": rad("Nauctis: The Sunken Realm Bundle", spel="magic"), "b": rad("Star Trek Bundle", spel="magic")}
        _, r = self.kor([(BUT[0], v)])
        self.assertEqual([(x["datum"], x["boka"]) for x in r], [("2027-02-05", 1)])
        self.assertEqual((v["a"]["lager"], v["b"]["lager"]), (False, True))

    def test_slutsald_forbokning_kommer_snart(self):
        _, r = self.kor([(BUT[0], {"a": {**rad("Flowing Fists Booster Pack"), "lager": False, "kop": False}, "b": {**rad("Delta Reign Booster Pack"), "lager": False, "kop": False}})])
        self.assertEqual([(x["namn"], x["boka"]) for x in r], [("Flowing Fists Booster Pack", 0)])

    def test_slappt_visas_inte(self):
        """Butiken har glömt att ta bort ordet. Datumet har varit, då hör varan hemma i lagret."""
        v = {"a": rad("Hobbit Booster Box", spel="magic", fb=[True, "Förhandsbokning. Release Date: August 14, 2026"])}
        _, r = self.kor([(BUT[0], v)])
        self.assertEqual((r, v["a"]["lager"]), ([], True))

    def test_utan_datum(self):
        """Utan dag visas den bara om butiken säger det rakt ut och ingen annan redan har varan."""
        v = lambda: {"a": rad("Hidden Sound Village Starter Deck", spel="naruto", fb=[True, "*FÖRBOKNING* Upptäck"])}
        self.assertEqual(len(self.kor([(BUT[0], v())])[1]), 1)
        self.assertEqual(self.kor([(BUT[0], v())], ilager=[{"butik": "Bb", "namn": "Naruto Hidden Sound Village Deck", "spel": "naruto"}])[1], [])
        bok, r = self.kor([(BUT[0], {"a": rad("Okänt Booster Pack", fb=[False, "etiketten preorder"])})])
        self.assertEqual((r, len(bok.kolla)), ([], 1))  # varans egen sida får avgöra

    def test_varans_sida(self):
        u = rad("Marik Structure Deck")["url"]
        for svar, i_lager, antal in (([0, 2, "2027-07-22", ""], False, 1), ([0, 1, "", ""], False, 0), ([0, 0, "", ""], True, 0)):
            v = {"a": rad("Marik Structure Deck", spel="yugioh", fb=[False, "preorder"])}
            _, r = self.kor([(BUT[0], v)], {"sidor": {u: svar}})
            self.assertEqual((v["a"]["lager"], len(r)), (i_lager, antal), svar)

    def test_tillverkarens_dag(self):
        """Butiken kan inte släppa setet före tillverkaren, men prerelease-paketen kommer på riktigt tidigare."""
        fb = [True, "Förhandsbokning. Släpps 5 februari 2027"]
        _, r = self.kor([(BUT[0], {"a": rad("Into the Inkdark Booster Box", spel="lorcana", fb=fb), "b": rad("Into the Inkdark Prerelease Pack", spel="lorcana", fb=fb)})])
        self.assertEqual({x["namn"]: x["datum"] for x in r}, {"Into the Inkdark Booster Box": "2027-02-12", "Into the Inkdark Prerelease Pack": "2027-02-05"})

    def test_butiken_vantar_senare(self):
        u = rad("Legacy of Skywalker Booster Box")["url"]
        k = lambda minne: [x["datum"] for x in self.kor([(BUT[0], {"a": rad("Legacy of Skywalker Booster Box", spel="starwars", fb=[False, "preorder"])})], minne)[1]]
        self.assertEqual((k({}), k({"sidor": {u: [0, 2, "2027-02-19", ""]}}), k({"sidor": {u: [0, 2, "2027-02-01", ""]}})), (["2027-02-12"], ["2027-02-19"], ["2027-02-12"]))

    def test_samma_set(self):
        """Två butiker är överens om dagen. Då gäller den även den tredje, om setet inte redan finns i lager."""
        fb = [True, "Förhandsbokning. Släpps 28 januari 2027"]
        v = lambda: [(BUT[0], {"a": rad("Immortal Phoenix Booster Box", spel="yugioh", fb=fb)}), (BUT[1], {"a": rad("Immortal Phoenix Booster Display (24)", spel="yugioh", fb=fb)}), (BUT[2], {"a": rad("Immortal Phoenix Booster Pack", spel="yugioh", fb=[True, "Förhandsbokning"])})]
        self.assertEqual({(x["datum"], x["set"]) for x in self.kor(v())[1]}, {("2027-01-28", "Immortal Phoenix")})
        ute = [{"butik": b, "namn": "Immortal Phoenix Tin", "spel": "yugioh"} for b in ("Ee", "Ff")]
        self.assertEqual({(x["datum"], x["set"]) for x in self.kor(v(), ilager=ute)[1]}, {("2027-01-28", "")})  # den utan dag är gammal, setet finns ju

    def test_hyllan(self):
        """Butikens egen hylla. En rad utan dag på en hylla som heter "Kommande" visas inte, och gamla läsningar glöms."""
        r = lambda namn, **k: {"namn": namn, "bild": "", "pris": "99 kr", "url": "https://h.se/" + namn, "spel": "gundam", "boka": True, "datum": "", "text": "", **k}
        h = {"tid": time.time(), "rader": [r("GD07 Booster", datum="2027-01-29"), r("GD05 Booster", svag=1)]}
        self.assertEqual([x["namn"] for x in self.kor([], {"hyllor": {"aa": h}})[1]], ["GD07 Booster"])
        self.assertEqual(self.kor([], {"hyllor": {"aa": {**h, "tid": time.time() - 5 * 3600}}})[1], [])

    def test_billigast(self):
        fb = lambda: [True, "Förhandsbokning"]
        _, r = self.kor([(BUT[0], {"a": rad("Flowing Fists Booster Box (36 Packs)", "2 999 kr", fb=fb())}), (BUT[1], {"a": {**rad("Flowing Fists Booster Box", "2 799 kr", fb=fb()), "url": "https://y.se/1"}})])
        self.assertEqual([(x["kr"], x.get("lagst")) for x in r], [(2799, 1), (2999, None)])


class Larm(unittest.TestCase):
    def test_nya(self):
        r = lambda u, boka=1, butik="Aa": {"url": u, "boka": boka, "butik": butik, "spel": "magic", "namn": u, "datum": "2027-02-05", "text": "", "typ": "display", "bild": "", "pris": "1 kr", "set": "", "sprak": ""}
        ny, l = forbok.nya([r("a"), r("b", 0)], {}, 1e9)
        self.assertEqual(ny, [])  # första gången plingar inget
        ny, l = forbok.nya([r("a"), r("b"), r("c"), r("d", butik="Ny butik")], l, 1e9 + 600)
        self.assertEqual([x["url"] for x in ny], ["b", "c"])  # öppnade, och helt ny. En ny butik plingar inte
        self.assertEqual(forbok.nya([r("a"), r("b"), r("c")], l, 1e9 + 1200)[0], [])
        # Alphaspel: 18 förbokningar kom från lagret och 47 till från hyllan en kvart senare. Det ska inte plinga.
        _, n = forbok.nya([r("a"), r("x", butik="Ny butik"), r("y", butik="Ny butik")], l, 1e9 + 1500)
        self.assertEqual(forbok.nya([r("z", butik="Ny butik")], n, 1e9 + 2400)[0], [])
        self.assertEqual([v["url"] for v in forbok.nya([r("z", butik="Ny butik")], n, 1e9 + 15000)[0]], ["z"])
        x = forbok.larm(ny, BUT, 1e9)
        self.assertEqual((len(x), x[0]["spel"], x[0]["rubrik"], x[0]["varor"][0]["namn"]), (1, "magic", "Förboka hos Aa", "b (släpps 5 februari)"))

    def test_kalendern(self):
        for x in json.loads((Path(forbok.__file__).with_name("slapp.json")).read_text("utf-8")):
            date.fromisoformat(x["datum"])
            self.assertIn(x["spel"], {"pokemon", *forbok.spel.NAMN})


class Sidor(unittest.TestCase):
    def test_las_sida(self):
        s = lambda t, knapp="Lägg i varukorgen": f'<body><nav>Förhandsboka</nav><main><form action="/cart/add"><button>{knapp}</button></form>{t}</main></body>'
        self.assertEqual(forbok.las_sida(s("Releasedatum: 22 juli 2027 Språk", "Förbeställning"), NU), [2, "2027-07-22", ""])
        self.assertEqual(forbok.las_sida(s("Releasedatum: 13 november 2026", "Förbeställning"), NU), [1, "", ""])  # släppt, men butiken väntar på den
        self.assertEqual(forbok.las_sida(s("35 i lager"), NU), [0, "", ""])
        self.assertEqual(forbok.las_sida(s("Välj betalningsalternativ innan du förhandsbokar."), NU), [1, "", ""])

    def test_html(self):
        b = {"typ": "html", "url": "https://x.se/", "lank": "^/p/", "namn": "X"}
        v = vakt.varor_html('<div><a href="/p/a">Nauctis Bundle</a> 639 kr <button>Köp</button></div><div><a href="/p/b">Flowing Fists</a> 99 kr Slutsåld</div><div data-lager="slut"><a href="/p/c">Legacy</a> 79 kr Bevaka Köp</div>', b)
        self.assertEqual([v["/p/" + k]["kop"] for k in "abc"], [True, False, False])


if __name__ == "__main__":
    unittest.main()
