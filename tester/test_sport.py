"""Sportkort: rätt sport, bara oöppnat, och jämförelser som stämmer."""
import sys, unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "vakt"))
import spel, sport


class Sport(unittest.TestCase):
    def test_ratt_sport(self):
        for namn, vantat in (("2025-26 Upper Deck MVP (Hobby)", "hockey"), ("SportZoo SHL 2026/27 Duel Starter Pack", "hockey"), ("Topps Merlin UCC 24/25 - Value Box", "fotboll"), ("2024-25 Topps Knockout UWCL Hockey Hobby Box", "fotboll"),
                             ("2026 Topps Chrome Football - Hobby Box", "sport"), ("Topps Composite Formula 1 2026 - Hobby Box", "sport"), ("Topps: 2026-2027 Arsenal Collector Tin (35 Cards)", "fotboll"), ("Topps Turbo Attax Formula 1 2026 Booster Box", "sport"),
                             ("Topps Bowman U21 Chrome - Hobby Box", "fotboll"), ("Panini FIFA 365 AdrenXL 2027 Mega Tin", "fotboll"), ("2025/26 Topps Chrome Football Value Box", "fotboll")):
            self.assertEqual((spel.vilket(namn), spel.duger(namn)), (vantat, True), namn)

    def test_det_har_ar_inte_sportkort(self):
        for namn in ("LEGO City F1 Driver with Mercedes-AMG Race Car 60530", "NHL 24 – Xbox Series X", "FIFA 21 – PS4", "Topps Marvel Studios Chrome 2026 - Value Box", "NFL POP! Vinylfigur Mascots: Steelers 9 cm", "Minix Football Camavinga REAL MADRID", "Fotboll Arsenal Fc", "Panini 1 Paket FIFA 365 Stickers (Klisterbilder)",
                     "Lionel Messi #36 Topps Stadium Club Chrome UEFA 2025-26", "Mohamed Salah - 8-Bit - Topps Flagship 25/26", "Upper Deck Fleer Transformers: the Movie (Hobby Box)", "Monopoly F1", "Conrad Harder - Base - Topps Inception UCC 24/25", "2026 Topps Chrome Football Hobby Box Break #12", "Panini One Piece Epic Journey Booster", "Papperstallrik Fotboll 23 cm 8-Pack", "Whiskyglas Manchester City 2-Pack", "Bordtennisbollar 6-Pack", "Servett Fotboll 16-Pack"):
            self.assertFalse(spel.vilket(namn) in sport.NAMN and spel.duger(namn), namn)

    def test_kortspelen_ligger_kvar(self):
        for namn, vantat in (("Yu-Gi-Oh! Hidden Arsenal 5: Steelswarm Invasion Booster Pack", "yugioh"), ("One Piece Two Legends Mini Booster Box (OPC-08) – Kinesisk", "onepiece"), ("Flesh and Blood Armory Deck - Olympia", "fab"), ("Weiss Schwarz Forbidden Door AEW x NJPW Booster Display (10)", "weiss")):
            self.assertEqual((spel.vilket(namn), spel.duger(namn)), (vantat, True), namn)

    def test_samma_box(self):
        k = lambda g, n: spel.tolka(g, n)[2]
        self.assertEqual(k("fotboll", "Topps: 2026-2027 Arsenal Collector Tin (35 Cards)"), k("fotboll", "2026/27 Topps Arsenal FC – Collector Tin (35 kort)"))
        self.assertEqual(k("sport", "2026 Topps Chrome Football - Hobby Box"), k("sport", "Topps: 2026 Chrome NFL Football Hobby Box (20 Pack)"))
        self.assertEqual(k("hockey", "2025-26 Upper Deck MVP (Hobby)"), k("hockey", "Hel Box 2025-26 Upper Deck MVP Hobby"))
        self.assertTrue(k("hockey", "2025-26 Upper Deck MVP (Hobby)"))

    def test_olika_far_aldrig_jamforas(self):
        k = lambda g, n: spel.tolka(g, n)[2]
        for g, a, b in (("hockey", "2025-26 Upper Deck MVP (Hobby)", "2024-25 Upper Deck MVP (Hobby)"), ("hockey", "2022-23 Upper Deck MVP (Hobby), 1 paket", "2022-23 Upper Deck MVP (Hobby)"), ("hockey", "2022-23 Upper Deck Series 1 (Hobby Box)", "2022-23 Upper Deck Series 2 (Hobby)"),
                        ("fotboll", "Topps: 2026-2027 Barcelona Team Set Box (5 Pack)", "Topps: 2026-2027 Barcelona Team Set Booster Pack (6 Kort)"), ("fotboll", "2026 Panini Prizm FIFA World Cup Hobby Blaster Box", "Panini: 2026 Prizm FIFA World Cup Soccer Blaster Box"), ("sport", "Topps Chrome Football 2026 Value Box", "Topps Chrome Football 2026 Mega Box")):
            self.assertNotEqual(k(g, a), k(g, b), (a, b))
        self.assertEqual(k("fotboll", "FIFA 365 Booster Pack"), "")  # utan år går det inte att veta


if __name__ == "__main__":
    unittest.main()
