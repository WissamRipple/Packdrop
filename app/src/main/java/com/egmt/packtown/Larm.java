package com.egmt.packtown;

import android.app.Notification;
import android.app.NotificationChannel;
import android.app.NotificationManager;
import android.app.PendingIntent;
import android.app.job.JobInfo;
import android.app.job.JobScheduler;
import android.content.ComponentName;
import android.content.Context;
import android.content.Intent;
import android.content.SharedPreferences;
import android.graphics.Bitmap;
import android.graphics.BitmapFactory;
import android.net.Uri;

import org.json.JSONArray;
import org.json.JSONException;
import org.json.JSONObject;

import java.io.ByteArrayOutputStream;
import java.io.File;
import java.io.IOException;
import java.io.InputStream;
import java.net.HttpURLConnection;
import java.net.URL;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.time.LocalTime;

/** Hämtar larmen, väljer dem som gäller vald stad och visar notiser. */
final class Larm {
    static final String KANAL = "larm", TYST = "larm_tyst";
    private static final int JOBB = 1;
    /** Äldre larm än så visas i listan men ger ingen notis, varorna är nog slut. */
    private static final long FARSKT = 6 * 3600_000L;

    private Larm() { }

    static SharedPreferences minne(Context c) { return c.getSharedPreferences("packtown", Context.MODE_PRIVATE); }

    static String stad(Context c) { return minne(c).getString("stad", ""); }

    /** Den valda orten och städerna intill, med | emellan. */
    static java.util.List<String> orter(Context c) { return java.util.Arrays.asList(minne(c).getString("orter", stad(c)).split("\\|")); }

    static void valj(Context c, String stad, String orter) {
        // Bara det som händer från och med nu ska ge notiser.
        minne(c).edit().putString("stad", stad).putString("orter", orter).putLong("sist", System.currentTimeMillis()).apply();
        planera(c);
        Push.stallIn(c);
    }

    static void planera(Context c) {
        JobScheduler js = c.getSystemService(JobScheduler.class);
        if (js.getPendingJob(JOBB) != null) return;
        // 15 minuter är det tätaste Android tillåter i bakgrunden.
        js.schedule(new JobInfo.Builder(JOBB, new ComponentName(c, KollaJobb.class))
                .setPeriodic(15 * 60_000L).setRequiredNetworkType(JobInfo.NETWORK_TYPE_ANY).setPersisted(true).build());
    }

    /** Hämtar nya larm. Med notis = false räknas de som sedda, för då står de redan på skärmen. */
    static void synka(Context c, boolean notis) throws IOException, JSONException { synka(c, notis, BuildConfig.DATA_URL); }

    static synchronized void synka(Context c, boolean notis, String kalla) throws IOException, JSONException {
        if (stad(c).isEmpty()) return;
        JSONObject svar = new JSONObject(hamta(kalla + "larm.json"));
        JSONArray alla = svar.getJSONArray("larm");
        long nu = System.currentTimeMillis(), sist = minne(c).getLong("sist", nu), nytt = sist;
        for (int i = 0; i < alla.length(); i++) {
            JSONObject l = alla.getJSONObject(i);
            long tid = l.getLong("tid");
            if (tid <= sist || !moget(tid, nu)) continue;
            nytt = Math.max(nytt, tid);
            if (!notis || nu - tid >= FARSKT || !galler(l, orter(c), nat(c))) continue;
            JSONObject mitt = bara(c, l);
            if (mitt != null) visa(c, mitt);
        }
        minne(c).edit().putString("cache", svar.toString()).putLong("sist", nytt).apply();
    }

    /** Numret på senaste släppta bygget, så att appen kan säga till tills den finns på Google Play. */
    static void synkaVersion(Context c) throws IOException {
        if (BuildConfig.PLAY) return;
        String s = hamta(BuildConfig.BYGGE_URL + "status.txt");
        java.util.regex.Matcher m = java.util.regex.Pattern.compile("slapp=success nummer=(\\d+)").matcher(s);
        if (m.find()) minne(c).edit().putInt("version", Integer.parseInt(m.group(1))).apply();
    }

    private static boolean moget(long tid, long nu) { return tid <= nu - BuildConfig.GRATIS_VANTAN_MIN * 60_000L; }

    /** Vill man ha larm från nätbutiker också? De skickar till hela landet. */
    static boolean nat(Context c) { return minne(c).getBoolean("nat", true); }

    static boolean galler(JSONObject l, java.util.List<String> orter, boolean nat) {
        if (nat && l.optBoolean("nat")) return true;
        JSONArray s = l.optJSONArray("stader");
        for (int i = 0; s != null && i < s.length(); i++) if (orter.contains(s.optString(i))) return true;
        return false;
    }

    /** Valda varutyper med komma emellan. Tomt betyder allt. */
    static String typer(Context c) { return minne(c).getString("typer", ""); }

    /** Det man jagar, som en lista med sökord. */
    static JSONArray jakt(Context c) {
        try {
            return new JSONArray(minne(c).getString("jakt", "[]"));
        } catch (JSONException e) {
            return new JSONArray();
        }
    }

    private static boolean jagas(JSONObject v, JSONArray jakt) {
        for (int i = 0; i < jakt.length(); i++)
            if (Jakt.traffar(jakt.optString(i), v.optString("namn"), v.optString("set"), v.optString("nyckel"), v.optString("pris"))) return true;
        return false;
    }

    /** Samma larm med bara det man vill ha, jakterna först. Null om inget blir kvar. */
    static JSONObject bara(Context c, JSONObject l) throws JSONException {
        String typer = typer(c);
        JSONArray alla = l.getJSONArray("varor"), jakt = jakt(c), kvar = new JSONArray();
        boolean baraJakt = minne(c).getBoolean("jaktBara", false) && jakt.length() > 0, traff = false;
        for (int i = 0; i < alla.length(); i++)
            if (jagas(alla.getJSONObject(i), jakt)) {
                kvar.put(alla.getJSONObject(i));
                traff = true;
            }
        for (int i = 0; i < alla.length() && !baraJakt; i++) {
            JSONObject v = alla.getJSONObject(i);
            if (!jagas(v, jakt) && (typer.isEmpty() || ("," + typer + ",").contains("," + v.optString("typ") + ","))) kvar.put(v);
        }
        if (kvar.length() == 0) return null;
        JSONObject ut = new JSONObject(l.toString()).put("varor", kvar);
        return traff ? ut.put("rubrik", "Du jagar den här: " + l.getString("rubrik")) : ut;
    }

    private static File hylla(Context c) { return new File(c.getFilesDir(), "varor.json"); }

    /** Allt som går att köpa just nu. Hämtas bara när appen är öppen. */
    static void synkaVaror(Context c) throws IOException { Files.write(hylla(c).toPath(), las(BuildConfig.DATA_URL + "varor.json")); }

    static String varor(Context c) {
        try {
            return new String(Files.readAllBytes(hylla(c).toPath()), StandardCharsets.UTF_8);
        } catch (IOException e) {
            return "[]";
        }
    }

    /** Mellan 22 och 7 kommer notiserna utan ljud, om man valt det. */
    private static boolean tystNu(Context c) {
        int h = LocalTime.now().getHour();
        return minne(c).getBoolean("tyst", true) && (h >= 22 || h < 7);
    }

    /** Det skärmen visar: vald stad och de senaste larmen där. */
    static JSONObject lage(Context c) throws JSONException {
        java.util.List<String> orter = orter(c);
        JSONObject cache = new JSONObject(minne(c).getString("cache", "{}"));
        JSONArray alla = cache.optJSONArray("larm"), ut = new JSONArray();
        long nu = System.currentTimeMillis();
        for (int i = 0; alla != null && i < alla.length() && ut.length() < 20; i++) {
            JSONObject l = alla.getJSONObject(i);
            if (galler(l, orter, nat(c)) && moget(l.getLong("tid"), nu)) ut.put(l);
        }
        JSONArray butiker = cache.optJSONArray("butiker"), mina = new JSONArray();
        for (int i = 0; butiker != null && i < butiker.length(); i++)
            if (galler(butiker.getJSONObject(i), orter, nat(c))) mina.put(butiker.getJSONObject(i));
        // Varuhusens öppettider gäller hela landet, för fliken Nära.
        JSONObject oppet = null;
        for (int i = 0; butiker != null && i < butiker.length() && oppet == null; i++) oppet = butiker.getJSONObject(i).optJSONObject("oppet");
        return new JSONObject().put("oppet", oppet).put("stad", stad(c)).put("orter", new JSONArray(orter)).put("typer", typer(c)).put("nat", nat(c))
                .put("nyVersion", !BuildConfig.PLAY && minne(c).getInt("version", 0) > BuildConfig.VERSION_CODE).put("jakt", jakt(c)).put("jaktBara", minne(c).getBoolean("jaktBara", false)).put("tyst", minne(c).getBoolean("tyst", true)).put("butiker", mina).put("notiser", tillatet(c)).put("kollat", cache.optLong("kollat")).put("larm", ut);
    }

    static boolean tillatet(Context c) { return c.getSystemService(NotificationManager.class).areNotificationsEnabled(); }

    static void kanal(Context c) {
        NotificationManager m = c.getSystemService(NotificationManager.class);
        m.createNotificationChannel(new NotificationChannel(KANAL, "Larm från butikerna", NotificationManager.IMPORTANCE_HIGH));
        m.createNotificationChannel(new NotificationChannel(TYST, "Larm på natten, utan ljud", NotificationManager.IMPORTANCE_LOW));
    }

    static void visa(Context c, JSONObject l) throws JSONException {
        kanal(c);
        JSONArray varor = l.getJSONArray("varor");
        StringBuilder allt = new StringBuilder();
        for (int i = 0; i < varor.length(); i++) allt.append(i > 0 ? "\n" : "").append(rad(varor.getJSONObject(i)));
        String kort = rad(varor.getJSONObject(0)) + (varor.length() > 1 ? " och " + (varor.length() - 1) + " till" : "");
        int id = l.getString("id").hashCode();
        Intent oppna = varor.length() == 1
                ? new Intent(Intent.ACTION_VIEW, Uri.parse(varor.getJSONObject(0).getString("url")))
                : new Intent(c, MainActivity.class);
        oppna.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK);
        Notification.Builder n = new Notification.Builder(c, tystNu(c) && !l.optBoolean("test") ? TYST : KANAL)
                .setSmallIcon(R.drawable.ic_notis).setColor(c.getColor(R.color.rod))
                .setContentTitle(l.getString("rubrik")).setContentText(kort)
                .setStyle(new Notification.BigTextStyle().bigText(allt))
                .setAutoCancel(true)
                .setContentIntent(PendingIntent.getActivity(c, id, oppna, PendingIntent.FLAG_IMMUTABLE | PendingIntent.FLAG_UPDATE_CURRENT));
        if (l.optBoolean("annons")) n.setSubText("Annonslänk");
        Bitmap bild = bild(varor.getJSONObject(0).optString("bild"));
        if (bild != null) n.setLargeIcon(bild);
        c.getSystemService(NotificationManager.class).notify(id, n.build());
    }

    private static String rad(JSONObject v) {
        String pris = v.optString("pris");
        return v.optString("namn") + (pris.isEmpty() ? "" : ", " + pris);
    }

    /** Butikens produktbild till notisen, nedskalad. Går den inte att hämta kommer notisen ändå. */
    private static Bitmap bild(String url) {
        if (!url.startsWith("https://")) return null;
        try {
            byte[] b = las(url);
            BitmapFactory.Options o = new BitmapFactory.Options();
            o.inJustDecodeBounds = true;
            BitmapFactory.decodeByteArray(b, 0, b.length, o);
            o.inSampleSize = Math.max(1, Math.max(o.outWidth, o.outHeight) / 400);
            o.inJustDecodeBounds = false;
            return BitmapFactory.decodeByteArray(b, 0, b.length, o);
        } catch (IOException e) {
            return null;
        }
    }

    private static String hamta(String url) throws IOException { return new String(las(url), StandardCharsets.UTF_8); }

    private static byte[] las(String url) throws IOException {
        HttpURLConnection k = (HttpURLConnection) new URL(url).openConnection();
        k.setConnectTimeout(15_000);
        k.setReadTimeout(15_000);
        k.setUseCaches(false);
        try (InputStream in = k.getInputStream()) {
            ByteArrayOutputStream ut = new ByteArrayOutputStream();
            byte[] b = new byte[8192];
            for (int n; (n = in.read(b)) > 0; ) {
                ut.write(b, 0, n);
                if (ut.size() > 8_000_000) throw new IOException("för stor fil");
            }
            return ut.toByteArray();
        } finally {
            k.disconnect();
        }
    }
}
