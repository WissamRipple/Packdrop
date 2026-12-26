package com.egmt.packtown;

import android.app.Notification;
import android.app.NotificationManager;
import android.app.PendingIntent;
import android.content.Context;
import android.content.Intent;
import android.content.SharedPreferences;
import android.util.Log;

import org.json.JSONArray;
import org.json.JSONException;
import org.json.JSONObject;

import java.io.ByteArrayOutputStream;
import java.io.File;
import java.io.IOException;
import java.io.InputStream;
import java.net.HttpURLConnection;
import java.net.URL;
import java.net.URLEncoder;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.security.MessageDigest;
import java.time.Instant;
import java.util.HashMap;
import java.util.Map;

/**
 * Tips mellan jägare om kort i hyllan. Ett tips är butik, kortspel, läge och varutyper, inget annat.
 * Platsen används bara i telefonen för att se att man står i butiken, den skickas aldrig.
 * Reglerna för vad databasen tar emot finns i spana/firestore.rules.
 */
final class Spana {
    private static final String ROT = "projects/" + BuildConfig.PROJEKT + "/databases/(default)/documents";
    private static final String FS = "https://firestore.googleapis.com/v1/" + ROT;
    private static final long LEVER = 6 * 3600_000L, DYGN = 24 * 3600_000L;
    /** Äldre tips än så ger ingen notis, då är hyllan troligen tom. */
    private static final long FARSKT = 90 * 60_000L;
    private static final String TIPSKANAL = "tips";

    private static String intyg = "";
    private static long intygTill;

    private Spana() { }

    /** Svaret från Google när något inte gick. */
    static final class Fel extends IOException {
        final int kod;

        Fel(int kod, String text) {
            super(text);
            this.kod = kod;
        }
    }

    static boolean finns() { return !BuildConfig.PROJEKT.isEmpty(); }

    /** Vill man ha notiser om andras tips? */
    static boolean pa(Context c) { return finns() && Larm.minne(c).getBoolean("tips", true); }

    private static File fil(Context c) { return new File(c.getFilesDir(), "tips.json"); }

    static String senast(Context c) {
        try {
            return new String(Files.readAllBytes(fil(c).toPath()), StandardCharsets.UTF_8);
        } catch (IOException e) {
            return "{\"kollat\":0,\"tips\":[]}";
        }
    }

    /** Den gemensamma listan, plus det som kommit in sedan den skrevs. Så kostar det nästan inget att läsa ofta. */
    static synchronized void hamta(Context c) throws IOException, JSONException {
        if (!finns()) return;
        long nu = System.currentTimeMillis();
        JSONObject bas = bas(BuildConfig.TIPS_URL);
        Map<String, JSONObject> alla = new HashMap<>();
        JSONArray t = bas.optJSONArray("tips");
        for (int i = 0; t != null && i < t.length(); i++) alla.put(namn(t.getJSONObject(i)), t.getJSONObject(i));
        long fran = Math.max(bas.optLong("kollat") - 120_000, nu - LEVER);
        JSONObject fraga = new JSONObject().put("structuredQuery", new JSONObject()
                .put("from", new JSONArray().put(new JSONObject().put("collectionId", "tips")))
                .put("where", new JSONObject().put("fieldFilter", new JSONObject().put("field", falt("tid")).put("op", "GREATER_THAN").put("value", new JSONObject().put("timestampValue", Instant.ofEpochMilli(fran).toString()))))
                .put("orderBy", new JSONArray().put(new JSONObject().put("field", falt("tid")).put("direction", "DESCENDING"))).put("limit", 100));
        try {
            JSONArray nya = new JSONArray(anrop("POST", FS + ":runQuery?key=" + BuildConfig.NYCKEL, fraga.toString(), null, null));
            for (int i = 0; i < nya.length(); i++) {
                JSONObject d = nya.getJSONObject(i).optJSONObject("document");
                if (d != null) {
                    JSONObject r = rad(d);
                    alla.put(namn(r), r);
                }
            }
        } catch (Fel e) {
            Log.w("Packtown", "Bara den gemensamma listan den här gången", e);
        }
        String jag = Larm.minne(c).getString("uid", "");
        JSONObject borta = new JSONObject(Larm.minne(c).getString("borttagna", "{}"));
        JSONArray ut = new JSONArray();
        for (Map.Entry<String, JSONObject> e : alla.entrySet()) {
            JSONObject r = e.getValue();
            if (borta.optLong(e.getKey()) >= r.getLong("t")) continue;
            ut.put(jag.isEmpty() || !r.getString("h").equals(marke(jag, r.getString("b"))) ? r : r.put("m", 1));
        }
        Files.write(fil(c).toPath(), new JSONObject().put("kollat", nu).put("tips", ut).toString().getBytes(StandardCharsets.UTF_8));
    }

    private static JSONObject bas(String adress) throws IOException, JSONException {
        try {
            return new JSONObject(anrop("GET", adress + "tips.json", null, null, null));
        } catch (Fel e) {
            if (e.kod == 404) return new JSONObject();
            throw e;
        }
    }

    private static JSONObject falt(String namn) throws JSONException { return new JSONObject().put("fieldPath", namn); }

    private static String namn(JSONObject r) { return r.optString("b") + "_" + r.optString("s") + "_" + r.optString("h"); }

    /** Samma korta form som i tips.json, se rad() i vakt/tips.py. */
    private static JSONObject rad(JSONObject d) throws JSONException {
        JSONObject f = d.getJSONObject("fields");
        JSONArray v = f.getJSONObject("varor").getJSONObject("arrayValue").optJSONArray("values"), varor = new JSONArray();
        for (int i = 0; v != null && i < v.length(); i++) varor.put(v.getJSONObject(i).getString("stringValue"));
        String namn = d.getString("name");
        return new JSONObject().put("b", text(f, "butik")).put("s", text(f, "spel")).put("l", text(f, "lage")).put("v", varor)
                .put("t", tid(f, "tid")).put("h", namn.substring(namn.lastIndexOf('_') + 1));
    }

    private static String text(JSONObject f, String n) throws JSONException { return f.getJSONObject(n).getString("stringValue"); }

    private static long tid(JSONObject f, String n) throws JSONException { return Instant.parse(f.getJSONObject(n).getString("timestampValue")).toEpochMilli(); }

    /** Jägarens märke i en viss butik. Olika i varje butik, så ingen kan följa någon mellan butikerna. */
    private static String marke(String uid, String butik) {
        try {
            StringBuilder s = new StringBuilder();
            for (byte b : MessageDigest.getInstance("SHA-256").digest((uid + butik).getBytes(StandardCharsets.UTF_8))) s.append(String.format("%02x", b));
            return s.substring(0, 20);
        } catch (java.security.NoSuchAlgorithmException e) {
            throw new IllegalStateException(e);
        }
    }

    /** Skickar ett tips. Ger tom text när det gick, annars vad som ska stå på skärmen. */
    static synchronized String tipsa(Context c, String butik, String spel, String lage, JSONArray varor) {
        try {
            String t = token(c), uid = Larm.minne(c).getString("uid", "");
            long[] klocka = new long[1];
            long start = 0, antal = 1;
            try {
                JSONObject f = new JSONObject(anrop("GET", FS + "/jagare/" + uid, null, t, klocka)).getJSONObject("fields");
                if (klocka[0] - tid(f, "tid") < 11_000) return "Vänta några sekunder och prova igen.";
                if (klocka[0] - tid(f, "start") < DYGN) {
                    start = tid(f, "start");
                    antal = f.getJSONObject("antal").getLong("integerValue") + 1;
                    if (antal > 40) return "Du har tipsat 40 gånger det senaste dygnet. Tack! Prova igen i morgon.";
                }
                // Starttiden måste skickas tillbaka exakt som den kom.
                if (start > 0) return skicka(c, t, uid, butik, spel, lage, varor, f.getJSONObject("start").getString("timestampValue"), antal);
            } catch (Fel e) {
                if (e.kod != 404) throw e;
            }
            return skicka(c, t, uid, butik, spel, lage, varor, null, 1);
        } catch (Exception e) {
            Log.w("Packtown", "Tipset gick inte iväg", e);
            return e instanceof Fel && ((Fel) e).kod == 403 ? "Tipset togs inte emot. Uppdatera appen och prova igen." : "Tipset gick inte iväg. Kolla att du har internet och prova igen.";
        }
    }

    private static String skicka(Context c, String t, String uid, String butik, String spel, String lage, JSONArray varor, String start, long antal) throws IOException, JSONException {
        JSONArray v = new JSONArray();
        for (int i = 0; i < varor.length(); i++) v.put(new JSONObject().put("stringValue", varor.getString(i)));
        String id = butik + "_" + spel + "_" + marke(uid, butik);
        JSONObject nu = new JSONObject().put("fieldPath", "tid").put("setToServerValue", "REQUEST_TIME");
        JSONObject tips = new JSONObject()
                .put("update", new JSONObject().put("name", ROT + "/tips/" + id).put("fields", new JSONObject().put("butik", s(butik)).put("spel", s(spel)).put("lage", s(lage))
                        .put("varor", new JSONObject().put("arrayValue", new JSONObject().put("values", v)))))
                .put("updateTransforms", new JSONArray().put(nu));
        JSONObject falt = new JSONObject().put("butik", s(butik)).put("antal", new JSONObject().put("integerValue", String.valueOf(antal)));
        JSONArray satts = new JSONArray().put(nu);
        if (start != null) falt.put("start", new JSONObject().put("timestampValue", start));
        else satts.put(new JSONObject().put("fieldPath", "start").put("setToServerValue", "REQUEST_TIME"));
        JSONObject rad = new JSONObject().put("update", new JSONObject().put("name", ROT + "/jagare/" + uid).put("fields", falt)).put("updateTransforms", satts);
        anrop("POST", FS + ":commit", new JSONObject().put("writes", new JSONArray().put(tips).put(rad)).toString(), t, null);
        JSONObject borta = new JSONObject(Larm.minne(c).getString("borttagna", "{}"));
        borta.remove(id);
        Larm.minne(c).edit().putString("borttagna", borta.toString()).apply();
        return "";
    }

    private static JSONObject s(String v) throws JSONException { return new JSONObject().put("stringValue", v); }

    /** Tar bort ens eget tips. */
    static synchronized String angra(Context c, String butik, String spel) {
        try {
            String t = token(c), id = butik + "_" + spel + "_" + marke(Larm.minne(c).getString("uid", ""), butik);
            anrop("DELETE", FS + "/tips/" + id, null, t, null);
            JSONObject borta = new JSONObject(Larm.minne(c).getString("borttagna", "{}"));
            Larm.minne(c).edit().putString("borttagna", borta.put(id, System.currentTimeMillis()).toString()).apply();
            return "";
        } catch (Exception e) {
            Log.w("Packtown", "Kunde inte ta bort tipset", e);
            return "Det gick inte att ta bort tipset. Prova igen om en stund.";
        }
    }

    /** Ett slumpat id utan namn, mejl eller konto. Det skapas första gången man tipsar. */
    private static String token(Context c) throws IOException, JSONException {
        long nu = System.currentTimeMillis();
        if (nu < intygTill && !intyg.isEmpty()) return intyg;
        SharedPreferences m = Larm.minne(c);
        String fornya = m.getString("fornya", "");
        if (!fornya.isEmpty()) {
            try {
                JSONObject r = new JSONObject(anrop("POST", "https://securetoken.googleapis.com/v1/token?key=" + BuildConfig.NYCKEL, "grant_type=refresh_token&refresh_token=" + URLEncoder.encode(fornya, "UTF-8"), null, null));
                m.edit().putString("fornya", r.getString("refresh_token")).apply();
                intygTill = nu + (r.getLong("expires_in") - 120) * 1000;
                return intyg = r.getString("id_token");
            } catch (Fel e) {
                if (e.kod != 400 && e.kod != 403) throw e;  // id:t är borttaget, de lever i 30 dagar. Då skapas ett nytt.
            }
        }
        JSONObject r = new JSONObject(anrop("POST", "https://identitytoolkit.googleapis.com/v1/accounts:signUp?key=" + BuildConfig.NYCKEL, "{\"returnSecureToken\":true}", null, null));
        m.edit().putString("uid", r.getString("localId")).putString("fornya", r.getString("refreshToken")).apply();
        intygTill = nu + (r.getLong("expiresIn") - 120) * 1000;
        return intyg = r.getString("idToken");
    }

    /** Notis för kort som setts nära orten man valt, inom 25 km. En gång per butik och kortspel. */
    static synchronized void notiser(Context c, String adress) throws IOException, JSONException {
        if (!pa(c) || Larm.stad(c).isEmpty()) return;
        SharedPreferences m = Larm.minne(c);
        long nu = System.currentTimeMillis(), fran = m.getLong("tipsFran", 0);
        if (fran == 0) {
            m.edit().putLong("tipsFran", nu).apply();
            return;
        }
        JSONObject bas = bas(adress), hus = bas.optJSONObject("hus"), sedda = new JSONObject(m.getString("tipsSedda", "{}"));
        JSONArray t = bas.optJSONArray("tips");
        Map<String, JSONObject> sista = new HashMap<>();
        Map<String, Integer> antal = new HashMap<>();
        for (int i = 0; t != null && i < t.length(); i++) {
            JSONObject r = t.getJSONObject(i);
            String k = r.getString("b") + "_" + r.getString("s");
            if (!sista.containsKey(k) || r.getLong("t") > sista.get(k).getLong("t")) sista.put(k, r);
            if (!r.getString("l").equals("slut")) antal.merge(k, 1, Integer::sum);
        }
        for (Map.Entry<String, JSONObject> e : sista.entrySet()) {
            JSONObject r = e.getValue(), h = hus == null ? null : hus.optJSONObject(r.getString("b"));
            long tid = r.getLong("t");
            if (h == null || r.getString("l").equals("slut") || tid < fran || nu - tid > FARSKT || nu - sedda.optLong(e.getKey()) < LEVER || !Larm.harSpel(c, r.getString("s"))) continue;
            boolean nara = false;
            JSONArray o = h.optJSONArray("o");
            for (int i = 0; o != null && i < o.length(); i++) nara |= o.getString(i).equals(Larm.stad(c));
            if (!nara || r.getString("h").equals(marke(m.getString("uid", ""), r.getString("b")))) continue;
            sedda.put(e.getKey(), nu);
            visa(c, e.getKey(), h.getString("n"), r.getString("s"), Math.max(1, Math.round((nu - tid) / 60_000f)), antal.getOrDefault(e.getKey(), 1));
        }
        for (String k : keys(sedda)) if (nu - sedda.optLong(k) > DYGN) sedda.remove(k);
        m.edit().putString("tipsSedda", sedda.toString()).apply();
    }

    private static String[] keys(JSONObject o) {
        java.util.List<String> l = new java.util.ArrayList<>();
        o.keys().forEachRemaining(l::add);
        return l.toArray(new String[0]);
    }

    static void visa(Context c, String nyckel, String butik, String spel, int min, int antal) {
        Larm.kanal(c);
        Intent oppna = new Intent(c, MainActivity.class).putExtra("flik", "spana").addFlags(Intent.FLAG_ACTIVITY_NEW_TASK);
        int id = ("tips" + nyckel).hashCode();
        Notification n = new Notification.Builder(c, Larm.tystNu(c) ? Larm.TYST : TIPSKANAL)
                .setSmallIcon(R.drawable.ic_notis).setColor(c.getColor(R.color.rod)).setAutoCancel(true)
                .setContentTitle(Larm.spelnamn(spel) + " i hyllan: " + butik)
                .setContentText((antal == 1 ? "En jägare" : antal + " jägare") + " såg det för " + min + " min sedan.")
                .setContentIntent(PendingIntent.getActivity(c, id, oppna, PendingIntent.FLAG_IMMUTABLE | PendingIntent.FLAG_UPDATE_CURRENT)).build();
        c.getSystemService(NotificationManager.class).notify(id, n);
    }

    static void kanal(NotificationManager m) {
        m.createNotificationChannel(new android.app.NotificationChannel(TIPSKANAL, "Tips från andra jägare", NotificationManager.IMPORTANCE_HIGH));
    }

    private static String anrop(String hur, String url, String kropp, String token, long[] klocka) throws IOException {
        HttpURLConnection k = (HttpURLConnection) new URL(url).openConnection();
        k.setRequestMethod(hur);
        k.setConnectTimeout(15_000);
        k.setReadTimeout(15_000);
        k.setUseCaches(false);
        if (token != null) k.setRequestProperty("Authorization", "Bearer " + token);
        try {
            if (kropp != null) {
                k.setDoOutput(true);
                k.setRequestProperty("Content-Type", kropp.startsWith("{") ? "application/json" : "application/x-www-form-urlencoded");
                k.getOutputStream().write(kropp.getBytes(StandardCharsets.UTF_8));
            }
            int kod = k.getResponseCode();
            if (klocka != null) klocka[0] = k.getHeaderFieldDate("Date", System.currentTimeMillis());
            try (InputStream in = kod < 400 ? k.getInputStream() : k.getErrorStream()) {
                ByteArrayOutputStream ut = new ByteArrayOutputStream();
                byte[] b = new byte[8192];
                for (int n; in != null && (n = in.read(b)) > 0 && ut.size() < 4_000_000; ) ut.write(b, 0, n);
                String svar = new String(ut.toByteArray(), StandardCharsets.UTF_8);
                if (kod >= 400) throw new Fel(kod, kod + " " + svar.substring(0, Math.min(200, svar.length())));
                return svar;
            }
        } finally {
            k.disconnect();
        }
    }
}
