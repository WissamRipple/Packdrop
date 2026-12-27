import json, sys, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent / "vakt"))
import automater as A

D = json.loads((A.HAR / "automater.json").read_text("utf-8"))
HIKU = {"machines": [{"key": "b", "name": "Borås - GoBanana", "status": "active", "street": "Källbäcksrydsgatan 2,", "zip": "507 42", "city": "Borås", "lat": 57.724659, "lon": 12.990784, "slug": "boras-gobanana", "online": True,
        "hours": "måndag\t10–20 tisdag\t10–20 onsdag\t10–20 torsdag\t10–20 fredag\t10–22 lördag\t10–22 söndag\t12–20",
        "packs": [{"name": "Pitch Black", "price": 89, "inStock": True, "img": "https://x.se/a.png"}, {"name": "Slut", "price": 89, "inStock": False, "img": ""}, {"name": "Utan pris", "price": None, "inStock": True, "img": ""}]}]}
STCG = ('machines:$R[14]=[$R[15]={id:"brommaplan",externalId:"5",name:"ICA Supermarket Brommaplan",city:"Bromma",address:"Tunnlandet 1–3, 168 36 Bromma",hours:"Vardagar 07:00–22:00 · Lördag–Söndag 08:00–22:00",prelaunch:!1,placement:"Vid kassa 4, intill godiset",lat:59.3389,lng:17.9386,online:!0,onlineStatus:1}]'
        '<div class="inventory-row "><img data-pack="1" src="https://y.se/1" alt="a"/><h3>Pokémon Pitch Black</h3><span class="pill ok">I lager</span><strong>109 kr</strong></div>'
        '<div class="inventory-row "><img data-pack="2" src="https://y.se/2" alt="b"/><h3>Pokémon Slut</h3><span class="pill">Slut</span><strong>69 kr</strong></div>')


class Platserna(unittest.TestCase):
    def test_alla_uppgifter_finns(self):
        for p in D["platser"]:
            with self.subTest(p["id"]):
                self.assertTrue(p["namn"] and p["adress"] and p["ort"] and p["lan"] and p["agare"])
                self.assertRegex(p["adress"], r"\d")
                self.assertRegex(p["lank"], r"^https://")
                self.assertTrue(A.i_sverige(p["la"], p["lo"]))
                if "snart" not in p:
                    self.assertRegex(p["postnr"], r"^\d{3} \d\d$")

    def test_ingen_plats_star_tva_ganger(self):
        n = [A.nyckel(p["adress"], p["ort"]) for p in D["platser"]]
        self.assertEqual(len(n), len(set(n)))

    def test_lagena_ligger_i_ratt_lan(self):
        # Grov ruta runt varje län: en omkastad koordinat eller fel ort syns direkt.
        R = {"Stockholm": (58.7, 60.3, 17.2, 19.6), "Västra Götaland": (57.1, 59.3, 10.9, 14.7), "Skåne": (55.3, 56.6, 12.4, 14.6), "Jönköping": (56.9, 58.2, 13.0, 15.7), "Södermanland": (58.6, 59.6, 15.6, 17.7),
             "Västmanland": (59.1, 60.2, 15.4, 17.1), "Örebro": (58.6, 60.1, 14.2, 15.8), "Halland": (56.3, 57.6, 11.8, 13.7), "Kronoberg": (56.3, 57.3, 13.2, 15.9), "Blekinge": (56.0, 56.6, 14.4, 16.1), "Värmland": (58.8, 61.1, 11.7, 14.5), "Dalarna": (59.8, 62.3, 12.1, 16.8)}
        for p in D["platser"]:
            a, b, c, d = R[p["lan"]]
            with self.subTest(p["id"]):
                self.assertTrue(a < p["la"] < b and c < p["lo"] < d)


class Innehallet(unittest.TestCase):
    def test_hiku_bara_det_som_finns_och_har_pris(self):
        m = A.hiku(json.dumps(HIKU))[0]
        self.assertEqual(m["varor"], [{"namn": "Pitch Black", "kr": 89, "bild": "https://x.se/a.png"}])
        self.assertEqual(m["tider"], "Mån–tors 10–20, fre–lör 10–22, sön 12–20")

    def test_svenska_tcg(self):
        m = A.stcg(STCG)[0]
        self.assertEqual(m["varor"], [{"namn": "Pokémon Pitch Black", "kr": 109, "bild": "https://y.se/1"}])
        self.assertEqual((m["adress"], m["postnr"], m["tider"]), ("Tunnlandet 1–3", "168 36", "Vardagar 7–22, lördag–söndag 8–22"))

    def test_hamnar_pa_ratt_plats(self):
        ut = A.ihop(D["platser"], {"HIKU": A.hiku(json.dumps(HIKU)), "Svenska TCG": A.stcg(STCG)}, 1000, [])
        self.assertEqual(len(ut), len(D["platser"]))
        self.assertEqual([p["id"] for p in ut if p.get("varor")], ["brommaplan", "go-banana-boras"])

    def test_ny_automat_kommer_med(self):
        h = json.loads(json.dumps(HIKU)); h["machines"][0].update(street="Storgatan 1", city="Kalmar", lat=56.66, lon=16.36)
        ut = A.ihop(D["platser"], {"HIKU": A.hiku(json.dumps(h))}, 1000, [])
        self.assertEqual((len(ut), ut[-1]["ort"]), (len(D["platser"]) + 1, "Kalmar"))

    def test_gammalt_innehall_forsvinner(self):
        forra = A.ihop(D["platser"], {"HIKU": A.hiku(json.dumps(HIKU))}, 1000, [])
        kvar = lambda nu: [p["id"] for p in A.ihop(D["platser"], {"HIKU": None}, nu, forra) if p.get("varor")]
        self.assertEqual(kvar(1000 + 3600), ["go-banana-boras"])
        self.assertEqual(kvar(1000 + 4 * 3600), [])

    def test_utlandet_och_avstangda_hoppas_over(self):
        for andra in ({"status": "draft"}, {"lat": 55.73, "lon": 9.12}, {"lat": None}):
            h = json.loads(json.dumps(HIKU)); h["machines"][0].update(andra)
            self.assertEqual(A.hiku(json.dumps(h)), [])


if __name__ == "__main__":
    unittest.main()
