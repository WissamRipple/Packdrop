package com.egmt.packtown;

import java.text.Normalizer;
import java.util.Locale;
import java.util.regex.Matcher;
import java.util.regex.Pattern;

/**
 * Avgör om en vara är något man jagar. Samma regler som jagarV i index.html.
 * En jakt är ord ("prismatic etb"), ett set ("@Delta Reign") eller en exakt vara ("=Delta Reign|en|etb"),
 * med eller utan högsta pris sist: "prismatic etb <1500".
 */
final class Jakt {
    private static final Pattern TAK = Pattern.compile("^(.*?)\\s*<\\s*(\\d{1,9})$");

    private Jakt() { }

    static boolean traffar(String jakt, String namn, String set, String nyckel, String pris) {
        Matcher m = TAK.matcher(jakt);
        String vad = jakt;
        if (m.matches()) {
            vad = m.group(1);
            String kr = pris.replaceAll("\\D", "");
            // Utan känt pris larmar vi hellre en gång för mycket.
            if (!kr.isEmpty() && kr.length() < 10 && Long.parseLong(kr) > Long.parseLong(m.group(2))) return false;
        }
        if (vad.startsWith("=")) return nyckel.equals(vad.substring(1));
        if (vad.startsWith("@")) return set.equals(vad.substring(1)) || ord(namn, vad.substring(1));
        return ord(namn, vad);
    }

    /** Alla ord ska finnas i namnet, i vilken ordning som helst. */
    private static boolean ord(String namn, String vad) {
        String n = enkel(namn), v = enkel(vad).trim();
        if (v.isEmpty()) return false;
        for (String o : v.split("\\s+")) if (!n.contains(o)) return false;
        return true;
    }

    static String enkel(String s) {
        return Normalizer.normalize(s, Normalizer.Form.NFD).replaceAll("\\p{M}", "").toLowerCase(Locale.ROOT);
    }
}
