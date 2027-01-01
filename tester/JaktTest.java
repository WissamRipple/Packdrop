package com.egmt.packtown;

/** Kör: javac -d ut app/src/main/java/com/egmt/packtown/Jakt.java tester/JaktTest.java && java -cp ut com.egmt.packtown.JaktTest */
public class JaktTest {
    static int fel;

    static void ska(boolean vantat, String jakt, String namn, String set, String nyckel, String pris) {
        if (Jakt.traffar(jakt, namn, set, nyckel, pris) != vantat) { fel++; System.out.println("FEL: " + jakt + " mot " + namn + " " + pris); }
    }

    public static void main(String[] a) {
        String n = "Scarlet & Violet 8.5: Prismatic Evolutions Elite Trainer Box", s = "Prismatic Evolutions", k = "Prismatic Evolutions|en|etb";
        ska(true, "prismatic", n, s, k, "1 999 kr");
        ska(true, "elite PRISMATIC", n, s, k, "1 999 kr");
        ska(false, "prismatic bundle", n, s, k, "1 999 kr");
        ska(true, "prismatic <2000", n, s, k, "1 999 kr");
        ska(false, "prismatic <1500", n, s, k, "1\u00a0999 kr");
        ska(true, "prismatic <1500", n, s, k, "");
        ska(true, "@Prismatic Evolutions", n, s, k, "1 999 kr");
        ska(true, "@Pitch Black", "ME05 booster", "Pitch Black", "Pitch Black|en|pack", "89 kr");
        ska(true, "@Pitch Black", "Pitch Black Blister", "", "", "89 kr");
        ska(false, "@Pitch Black", n, s, k, "89 kr");
        ska(true, "=" + k, n, s, k, "1 999 kr");
        ska(true, "=" + k + " <2000", n, s, k, "1 999 kr");
        ska(false, "=" + k, "Prismatic Evolutions Booster Bundle", s, "Prismatic Evolutions|en|bundle", "1 199 kr");
        ska(true, "pokemon", "Pokémon 151", "151", "", "");
        ska(false, " <100", n, s, k, "50 kr");
        ska(true, "prismatic <1500", n, s, k, "1 468,99 kr");
        ska(false, "prismatic <1468", n, s, k, "1 469 kr");
        ska(true, "prismatic <600", n, s, k, "558,9 kr");
        ska(true, "30th upc", "30th Celebration: Espeon Ultra-Premium Collection - Pokemon", "", "", "999 kr");
        ska(true, "30th upc day", "30th Celebration: Espeon Ultra-Premium Collection - Pokemon", "", "", "999 kr");
        ska(false, "30th upc night", "30th Celebration: Espeon Ultra-Premium Collection - Pokemon", "", "", "999 kr");
        ska(true, "30th anniversary upc umbreon", "30th Celebration Ultra-Premium Collection – Night", "", "", "999 kr");
        ska(true, "30 år upc", "Mega: 30th Celebration Night Ultra Premium Collection Box (30 Pack) (ENG)", "", "", "999 kr");
        ska(true, "ultra premium charizard", "Charizard UPC (Ultra-Premium Collection) - Sword & Shield", "", "", "999 kr");
        ska(true, "prismatic etb", "Scarlet & Violet 8.5: Prismatic Evolutions Elite Trainer Box", "", "", "999 kr");
        ska(true, "champions path", "Champion's Path Elite Trainer Box", "", "", "999 kr");
        ska(true, "champion's path", "Champion’s Path Booster Pack", "", "", "219 kr");
        ska(true, "elite trainer box pitch", "Pitch Black ETB", "", "", "999 kr");
        ska(false, "30th upc", "30th Celebration - Ditto Premium Collection", "", "", "999 kr");
        ska(false, "30th upc", "Team Rocket’s Moltres ex. Ultra-Premium Collection", "", "", "999 kr");
        ska(false, "30th etb", "30th Celebration Booster Bundle", "", "", "999 kr");
        ska(true, "30th celebration <4000", "30th Celebration Booster Bundle", "", "", "999 kr");
        System.out.println(fel == 0 ? "OK" : fel + " fel");
        System.exit(fel == 0 ? 0 : 1);
    }
}
