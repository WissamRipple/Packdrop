package com.egmt.packtown;

import android.content.Context;

import org.json.JSONArray;
import org.json.JSONException;
import org.json.JSONObject;

import java.io.IOException;
import java.util.HashSet;
import java.util.Set;

/**
 * Säger till när något man jagar blir så billigt som man valt. Listan med prissänkningar är densamma för alla, och telefonen
 * jämför själv. Vilken vara och vilket pris man väntar på skickas aldrig någonstans.
 */
final class Prislarm {
    private static final long FARSKT = 24 * 3600_000L;

    private Prislarm() { }

    static boolean pa(Context c) { return tak(Larm.jakt(c)); }

    private static boolean tak(JSONArray jakt) {
        for (int i = 0; i < jakt.length(); i++) if (Jakt.harTak(jakt.optString(i))) return true;
        return false;
    }

    /** Sparar jakterna. Det som sänktes innan det första prislarmet fanns har man redan sett i appen. */
    static void valj(Context c, String json) {
        boolean forut = pa(c);
        Larm.minne(c).edit().putString("jakt", json).apply();
        if (!forut && pa(c)) Larm.minne(c).edit().putLong("prisSist", System.currentTimeMillis()).apply();
        if (forut != pa(c)) Push.stallIn(c);
    }

    static synchronized void synka(Context c, String kalla) throws IOException, JSONException {
        if (Larm.stad(c).isEmpty() || !pa(c)) return;
        long nu = System.currentTimeMillis(), sist = Larm.minne(c).getLong("prisSist", nu);
        JSONArray alla = new JSONObject(Larm.hamta(kalla + "sankt.json")).getJSONArray("sankt");
        JSONArray nya = nya(alla, Larm.jakt(c), sist, nu, Larm.spel(c), Larm.orter(c), Larm.nat(c));
        for (int i = 0; i < alla.length(); i++) sist = Math.max(sist, alla.getJSONObject(i).getLong("tid"));
        Larm.minne(c).edit().putLong("prisSist", sist).apply();
        for (int i = 0; i < nya.length(); i++) Larm.visa(c, notis(nya.getJSONObject(i)));
    }

    /** Sänkningarna som någon av jakterna väntar på, högst en per vara. */
    static JSONArray nya(JSONArray alla, JSONArray jakt, long sist, long nu, String spel, java.util.List<String> orter, boolean nat) throws JSONException {
        JSONArray ut = new JSONArray();
        Set<String> sagda = new HashSet<>();
        for (int i = 0; i < alla.length(); i++) {
            JSONObject v = alla.getJSONObject(i);
            long tid = v.getLong("tid");
            if (tid <= sist || nu - tid >= FARSKT || !("," + spel + ",").contains("," + v.optString("spel", "pokemon") + ",") || !Larm.galler(v, orter, nat)) continue;
            // Finns den redan lika billigt hos någon annan är det ingen nyhet.
            if (nat && v.has("lagst") && v.getDouble("lagst") <= v.getDouble("kr")) continue;
            for (int j = 0; j < jakt.length(); j++) {
                String s = jakt.optString(j);
                if (!Jakt.harTak(s) || !Jakt.traffar(s, v.optString("namn"), v.optString("set"), v.optString("nyckel"), kronor(v.getDouble("kr")))) continue;
                if (sagda.add(v.optString("nyckel", v.getString("url")))) ut.put(v);
                break;
            }
        }
        return ut;
    }

    private static JSONObject notis(JSONObject v) throws JSONException {
        JSONObject vara = new JSONObject().put("namn", v.optString("namn") + " hos " + v.optString("butik").replaceFirst(" butik$", "")).put("pris", "förut " + kronor(v.getDouble("innan"))).put("url", v.getString("url")).put("bild", v.optString("bild"));
        return new JSONObject().put("id", "pris-" + v.getString("url")).put("rubrik", "Prislarm: nu " + kronor(v.getDouble("kr"))).put("annons", v.optBoolean("annons")).put("varor", new JSONArray().put(vara));
    }

    /** Uppåt till hela kronor, så att larmet aldrig lovar ett lägre pris än butikens. */
    static String kronor(double kr) { return String.format(java.util.Locale.ROOT, "%,d kr", (long) Math.ceil(kr)).replace(',', '\u00a0'); }
}
