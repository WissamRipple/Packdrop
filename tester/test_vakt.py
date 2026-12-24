import json, sys, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parents[1] / "vakt"))
import vakt

B = {b["id"]: b for b in json.loads((Path(vakt.__file__).with_name("butiker.json")).read_text("utf-8"))}

def cool(*rader):
    return "<nav><a href='/category/pokmon'>Pokémon</a></nav><div class='grid'>" + "".join(
        f"<div class='p'><a href='/product/{s}'><img src='x.jpg'></a><div><a href='https://www.coolcard.se/product/{s}?ref=1'>{n}</a>"
        f"<span>{pr}</span><em>{l}</em><button>{k}</button></div></div>" for s, n, pr, l, k in rader) + "</div>"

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

    def test_quickbutik(self):
        kort = lambda s, n, l: f"<div><a href='/pokemon/{s}'></a><h2><a href='/pokemon/{s}'>{n}</a></h2><p>795 kr</p><p>{l}</p></div>"
        html = "<ul><li><a href='/pokemon'>Pokemon</a></li></ul>" + kort("x", "Pitch Black Elite Trainer Box", "I lager.") + \
            kort("y", "Silver Tempest Elite Trainer Box", "Produkten är tyvärr slut i lager. :(") + kort("z", "League Challenge tisdag 29 december", "I lager.")
        v = vakt.skanna(B["mtgbutiken"], lambda u: html, 0)
        self.assertEqual({k: x["lager"] for k, x in v.items()}, {"/pokemon/x": True, "/pokemon/y": False})

    def test_shopify(self):
        p = lambda t, a, ven="Pokémon": {"title": t, "handle": t.lower().replace(" ", "-"), "vendor": ven, "variants": [{"available": a, "price": "89.00"}]}
        sidor = {1: [p("Lost Thunder Booster Pack", True), p("Seto Kaiba Structure Deck", True, "Yu-Gi-Oh!")], 2: [p("Pitch Black Booster Bundle", False)]}
        v = vakt.skanna(B["tcgstore"], lambda u: json.dumps({"products": sidor.get(int(u.split("page=")[1]), [])}), 0)
        self.assertEqual([(x["namn"], x["pris"], x["lager"]) for x in v.values()],
                         [("Lost Thunder Booster Pack", "89 kr", True), ("Pitch Black Booster Bundle", "89 kr", False)])

    def test_sf(self):
        rot = "/sv/spel/samlarkortspel-tcg-ccg/pokemon-trading-card-game/"
        html = f"<div><a href='{rot}750948/pokemon-tcg-delta-reign-elite-trainer-box'><h3>Pokemon TCG: Delta Reign Elite Trainer Box</h3><p>999 kr</p><p>Säljs endast i butik</p></a></div>" \
               f"<div><a href='{rot}752153/pokemon-tcg-mini-tin-box'><h3>Mini Tin Box</h3><p>239 kr</p><p>Kommande</p></a></div>"
        v = vakt.skanna(B["sfbok"], lambda u: html, 0)
        self.assertEqual([(x["namn"], x["lager"]) for x in v.values()], [("Delta Reign Elite Trainer Box", True), ("Mini Tin Box", False)])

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

    def test_halv_sida_stoppas(self):
        lage, _ = vakt.jamfor(None, v(**{f"p{i}": True for i in range(10)}), 1e6)
        with self.assertRaises(vakt.Fel): vakt.jamfor(lage, v(p1=True), 2e6)

    def test_annonslank(self):
        b = {**B["coolcard"], "annons": "https://klick.example/?till={url}"}
        l = vakt.gor_larm(b, [{"namn": "x", "pris": "", "url": "https://a.se/b?c"}], 1)
        self.assertTrue(l["annons"]); self.assertEqual(l["varor"][0]["url"], "https://klick.example/?till=https%3A%2F%2Fa.se%2Fb%3Fc")

class Typ(unittest.TestCase):
    def test_typ(self):
        for n, t in {"Delta Reign Elite Trainer Box": "etb", "Phantasmal Flames Booster Box": "display", "Journey Together Booster Display Box": "display",
                     "Delta Reign Booster Bundle": "booster", "Delta Reign 3-Pack Blister": "booster", "Mini Tin Box": "ovrigt",
                     "Prismatic Evolutions Surprise Box": "ovrigt", "30th Celebration Battle Deck": "ovrigt"}.items():
            self.assertEqual(vakt.typ(n), t, n)

if __name__ == "__main__": unittest.main()
