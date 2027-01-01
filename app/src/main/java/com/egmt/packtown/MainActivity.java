package com.egmt.packtown;

import android.Manifest;
import android.annotation.SuppressLint;
import android.app.Activity;
import android.content.ActivityNotFoundException;
import android.content.ClipData;
import android.content.Intent;
import android.content.pm.ApplicationInfo;
import android.content.pm.PackageManager;
import android.graphics.Insets;
import android.location.Location;
import android.net.Uri;
import android.os.Build;
import android.os.Bundle;
import android.provider.CalendarContract;
import android.provider.MediaStore;
import android.provider.Settings;
import android.util.Log;
import android.view.View;
import android.view.WindowInsets;
import android.webkit.JavascriptInterface;
import android.webkit.PermissionRequest;
import android.webkit.ValueCallback;
import android.webkit.WebChromeClient;
import android.webkit.WebResourceRequest;
import android.webkit.WebView;
import android.webkit.WebViewClient;
import android.window.OnBackInvokedDispatcher;
import android.widget.FrameLayout;
import android.widget.LinearLayout;

import org.json.JSONArray;
import org.json.JSONException;
import org.json.JSONObject;

public class MainActivity extends Activity {
    private static final int PLATS = 2, EXAKT = 3, VALJ = 4, KAMERA = 5, KAMERALOV = 6;
    private WebView web;
    private ValueCallback<Uri[]> bildsvar;
    private PermissionRequest kamerafraga;
    private Annons annons;

    @SuppressLint("SetJavaScriptEnabled")
    @SuppressWarnings("deprecation")
    @Override
    protected void onCreate(Bundle b) {
        super.onCreate(b);
        FrameLayout rot = new FrameLayout(this);
        rot.setBackgroundColor(getColor(R.color.bg));
        rot.setSystemUiVisibility(View.SYSTEM_UI_FLAG_LAYOUT_STABLE | View.SYSTEM_UI_FLAG_LAYOUT_HIDE_NAVIGATION | View.SYSTEM_UI_FLAG_LAYOUT_FULLSCREEN);
        rot.setOnApplyWindowInsetsListener((v, in) -> {
            if (Build.VERSION.SDK_INT >= 30) {
                Insets s = in.getInsets(WindowInsets.Type.systemBars() | WindowInsets.Type.displayCutout());
                v.setPadding(s.left, s.top, s.right, s.bottom);
            } else {
                v.setPadding(in.getSystemWindowInsetLeft(), in.getSystemWindowInsetTop(), in.getSystemWindowInsetRight(), in.getSystemWindowInsetBottom());
            }
            return in;
        });
        WebView.setWebContentsDebuggingEnabled((getApplicationInfo().flags & ApplicationInfo.FLAG_DEBUGGABLE) != 0);
        web = new WebView(this);
        web.setBackgroundColor(getColor(R.color.bg));
        web.getSettings().setJavaScriptEnabled(true);
        web.getSettings().setDomStorageEnabled(true);  // minns om man gömt maskoten
        web.setWebViewClient(new WebViewClient() {
            @Override
            public boolean shouldOverrideUrlLoading(WebView v, WebResourceRequest r) { return true; }
        });
        web.setWebChromeClient(new WebChromeClient() {
            @Override
            public boolean onShowFileChooser(WebView v, ValueCallback<Uri[]> svar, FileChooserParams p) { return valjBild(svar, p.isCaptureEnabled()); }

            @Override
            public void onPermissionRequest(PermissionRequest f) { slappInKameran(f); }

            @Override
            public void onPermissionRequestCanceled(PermissionRequest f) { if (f == kamerafraga) kamerafraga = null; }
        });
        web.addJavascriptInterface(new Brygga(), "Telefon");
        LinearLayout spalt = new LinearLayout(this);
        spalt.setOrientation(LinearLayout.VERTICAL);
        spalt.addView(web, new LinearLayout.LayoutParams(-1, 0, 1));
        annons = new Annons(this, spalt, this::rita);
        rot.addView(spalt, new FrameLayout.LayoutParams(-1, -1));
        setContentView(rot);
        // Från Android 16 anropas inte onBackPressed längre, där gäller det här i stället.
        if (Build.VERSION.SDK_INT >= 33) getOnBackInvokedDispatcher().registerOnBackInvokedCallback(OnBackInvokedDispatcher.PRIORITY_DEFAULT, this::bakat);
        Larm.kanal(this);
        web.loadUrl("file:///android_asset/index.html");
    }

    @Override
    protected void onResume() {
        super.onResume();
        if (!Larm.stad(this).isEmpty()) {
            Larm.planera(this);
            Push.stallIn(getApplicationContext());
            annons.starta();
        }
        synka();
    }

    @Override
    protected void onPause() {
        annons.vila();
        super.onPause();
    }

    @Override
    protected void onDestroy() {
        annons.stang();
        web.destroy();
        super.onDestroy();
    }

    @Override
    public void onRequestPermissionsResult(int req, String[] p, int[] r) {
        if (req == KAMERALOV) {
            if (kamerafraga != null) slappInKameran(kamerafraga);
        } else if (req == EXAKT) {
            if (Plats.exakt(this)) Plats.hamtaExakt(this, this::visaExakt);
            else sida("nyExakt", 0, 0, 0, Plats.far(this) ? "oexakt" : "nej");
        } else if (req != PLATS) rita();
        else if (Plats.far(this)) Plats.hamta(this, this::visaPlats);
        else visaPlats(null);
    }

    private boolean farKamera() { return checkSelfPermission(Manifest.permission.CAMERA) == PackageManager.PERMISSION_GRANTED; }

    /** Centreringsmätarens egen kamera. Den startar bara när man tryckt på Ta bild, och bilden stannar i telefonen. Aldrig mikrofonen. */
    private void slappInKameran(PermissionRequest f) {
        boolean baraBild = f.getResources().length == 1 && PermissionRequest.RESOURCE_VIDEO_CAPTURE.equals(f.getResources()[0]);
        if (baraBild && farKamera()) {
            kamerafraga = null;
            f.grant(new String[]{PermissionRequest.RESOURCE_VIDEO_CAPTURE});
        } else if (!baraBild || f == kamerafraga) {
            kamerafraga = null;
            f.deny();
        } else {
            kamerafraga = f;
            requestPermissions(new String[]{Manifest.permission.CAMERA}, KAMERALOV);
        }
    }

    /** Centreringsmätaren vill ha en bild ur telefonens bildväljare, eller från telefonens vanliga kamera. */
    @SuppressWarnings("deprecation")
    private boolean valjBild(ValueCallback<Uri[]> svar, boolean kamera) {
        if (bildsvar != null) bildsvar.onReceiveValue(null);
        bildsvar = svar;
        Intent i;
        if (kamera) {
            Bild.rensa(this);
            Uri u = Bild.plats(this);
            i = new Intent(MediaStore.ACTION_IMAGE_CAPTURE).putExtra(MediaStore.EXTRA_OUTPUT, u).addFlags(Intent.FLAG_GRANT_WRITE_URI_PERMISSION | Intent.FLAG_GRANT_READ_URI_PERMISSION);
            i.setClipData(ClipData.newRawUri("", u));
        } else i = new Intent(Intent.ACTION_GET_CONTENT).addCategory(Intent.CATEGORY_OPENABLE).setType("image/*");
        try {
            startActivityForResult(i, kamera ? KAMERA : VALJ);
        } catch (ActivityNotFoundException | SecurityException e) {
            Log.w("Packtown", "Ingen app kan ge en bild", e);
            bildsvar.onReceiveValue(null);
            bildsvar = null;
        }
        return true;
    }

    @Override
    protected void onActivityResult(int req, int res, Intent d) {
        super.onActivityResult(req, res, d);
        if (req != VALJ && req != KAMERA || bildsvar == null) return;
        Uri u = res != RESULT_OK ? null : req == KAMERA ? (Bild.finns(this) ? Bild.plats(this) : null) : d == null ? null : d.getData();
        bildsvar.onReceiveValue(u == null ? null : new Uri[]{u});
        bildsvar = null;
    }

    /** Platsen går bara till sidan i appen. Den sparas inte och skickas ingenstans. */
    private void visaPlats(Location l) {
        if (isDestroyed()) return;
        web.evaluateJavascript(l == null ? "window.nyPlats&&nyPlats(0,0," + !Plats.far(this) + ")"
                : "window.nyPlats&&nyPlats(" + l.getLatitude() + "," + l.getLongitude() + ",false," + Math.round(l.getAccuracy()) + ")", null);
    }

    /** Platsen när man tipsar. Den jämförs med butikerna i telefonen och skickas ingenstans. En låtsad plats godtas inte. */
    @SuppressWarnings("deprecation")
    private void visaExakt(Location l) {
        if (l == null) sida("nyExakt", 0, 0, 0, "miss");
        else if (l.isFromMockProvider()) sida("nyExakt", 0, 0, 0, "lats");
        else sida("nyExakt", l.getLatitude(), l.getLongitude(), Math.round(l.getAccuracy()), "");
    }

    /** Anropar en funktion på sidan med de här värdena. */
    private void sida(String funktion, Object... v) {
        StringBuilder s = new StringBuilder();
        for (Object o : v) s.append(s.length() == 0 ? "" : ",").append(o instanceof String ? JSONObject.quote((String) o) : o);
        runOnUiThread(() -> { if (!isDestroyed()) web.evaluateJavascript("window." + funktion + "&&" + funktion + "(" + s + ")", null); });
    }

    /** Man tryckte på en notis om ett tips. */
    @Override
    protected void onNewIntent(Intent i) {
        super.onNewIntent(i);
        setIntent(i);
        if (i.hasExtra("flik")) sida("oppnaFlik", i.getStringExtra("flik"));
    }

    @SuppressWarnings("deprecation")
    @Override
    public void onBackPressed() { bakat(); }

    /** Stänger det som är öppet eller går till första fliken. Är man redan där läggs appen undan. */
    private void bakat() {
        web.evaluateJavascript("!!(window.bakat&&bakat())", v -> { if (!"true".equals(v)) moveTaskToBack(true); });
    }

    private void synka() {
        new Thread(() -> {
            try {
                Larm.synka(getApplicationContext(), false);
            } catch (Exception e) {
                Log.w("Packtown", "Kunde inte hämta larm", e);
            }
            rita();
            synkaTips();
            try {
                Larm.synkaVaror(getApplicationContext());
                Larm.synkaVersion(getApplicationContext());
                runOnUiThread(() -> { if (!isDestroyed()) web.evaluateJavascript("window.nyaVaror&&nyaVaror()", null); });
            } catch (Exception e) {
                Log.w("Packtown", "Kunde inte hämta varorna", e);
            }
        }).start();
    }

    private void synkaTips() {
        try {
            Spana.hamta(getApplicationContext());
            sida("nyaTips");
        } catch (Exception e) {
            Log.w("Packtown", "Kunde inte hämta tipsen", e);
        }
    }

    private void rita() {
        runOnUiThread(() -> { if (!isDestroyed()) web.evaluateJavascript("window.rita&&rita()", null); });
    }

    /** Det sidan kan be telefonen om. Sidan är appens egen fil, inget annat laddas. */
    private final class Brygga {
        @JavascriptInterface
        public String lage() {
            try {
                return Larm.lage(MainActivity.this).put("annonsval", annons.harVal()).toString();
            } catch (JSONException e) {
                return "{\"stad\":\"\",\"larm\":[]}";
            }
        }

        @JavascriptInterface
        public void valj(String stad) { valjOrt(stad, stad); }

        @JavascriptInterface
        public void valjOrt(String stad, String orter) {
            Larm.valj(getApplicationContext(), stad, orter);
            if (!Larm.tillatet(MainActivity.this)) tillat();
            synka();
        }

        @JavascriptInterface
        public void valjTyper(String typer) {
            Larm.minne(MainActivity.this).edit().putString("typer", typer).apply();
            rita();
        }

        @JavascriptInterface
        public void valjSpel(String spel) {
            Larm.valjSpel(getApplicationContext(), spel);
            rita();
            synka();
        }

        @JavascriptInterface
        public void valjTips(boolean pa) {
            Larm.minne(MainActivity.this).edit().putBoolean("tips", pa).putLong("tipsFran", System.currentTimeMillis()).apply();
            Push.stallIn(getApplicationContext());
            rita();
        }

        /** Fliken som notisen man tryckte på hör till, en gång. */
        @JavascriptInterface
        public String startflik() {
            String f = getIntent().getStringExtra("flik");
            getIntent().removeExtra("flik");
            return f == null ? "" : f;
        }

        @JavascriptInterface
        public String tips() { return Spana.senast(MainActivity.this); }

        @JavascriptInterface
        public void hamtaTips() { new Thread(MainActivity.this::synkaTips).start(); }

        @JavascriptInterface
        public void tipsa(String butik, String spel, String lage, String varor) {
            new Thread(() -> {
                String svar;
                try {
                    svar = Spana.tipsa(getApplicationContext(), butik, spel, lage, new JSONArray(varor));
                } catch (JSONException e) {
                    svar = "Tipset gick inte iväg. Prova igen.";
                }
                if (svar.isEmpty()) synkaTips();
                sida("tipsSvar", svar);
            }).start();
        }

        @JavascriptInterface
        public void angraTips(String butik, String spel) {
            new Thread(() -> {
                String svar = Spana.angra(getApplicationContext(), butik, spel);
                if (svar.isEmpty()) synkaTips();
                sida("angratSvar", svar);
            }).start();
        }

        @JavascriptInterface
        public void platsExakt() {
            runOnUiThread(() -> {
                if (Plats.exakt(MainActivity.this)) Plats.hamtaExakt(MainActivity.this, MainActivity.this::visaExakt);
                else requestPermissions(new String[]{Manifest.permission.ACCESS_FINE_LOCATION, Manifest.permission.ACCESS_COARSE_LOCATION}, EXAKT);
            });
        }

        @JavascriptInterface
        public void appInstallning() {
            startActivity(new Intent(Settings.ACTION_APPLICATION_DETAILS_SETTINGS, Uri.fromParts("package", getPackageName(), null)));
        }

        @JavascriptInterface
        public boolean harPlats() { return Plats.far(MainActivity.this); }

        @JavascriptInterface
        public void plats() {
            runOnUiThread(() -> {
                if (Plats.far(MainActivity.this)) Plats.hamta(MainActivity.this, MainActivity.this::visaPlats);
                else requestPermissions(new String[]{Manifest.permission.ACCESS_FINE_LOCATION, Manifest.permission.ACCESS_COARSE_LOCATION}, PLATS);
            });
        }

        /** Har man sagt nej två gånger frågar Android inte mer. Då är det inställningarna som gäller. */
        @JavascriptInterface
        public void platsInstallning() {
            runOnUiThread(() -> {
                if (Plats.far(MainActivity.this) || shouldShowRequestPermissionRationale(Manifest.permission.ACCESS_COARSE_LOCATION)) plats();
                else startActivity(new Intent(Settings.ACTION_APPLICATION_DETAILS_SETTINGS, Uri.fromParts("package", getPackageName(), null)));
            });
        }

        @JavascriptInterface
        public void annonsval() { runOnUiThread(annons::visaVal); }

        @JavascriptInterface
        public String varor() { return Larm.varor(MainActivity.this); }

        /** Hämtar om allt när man trycker på uppdatera. */
        @JavascriptInterface
        public void uppdatera() { synka(); }

        @JavascriptInterface
        public void valjJakt(String json) {
            Prislarm.valj(getApplicationContext(), json);
            rita();
        }

        @JavascriptInterface
        public void valjJaktBara(boolean pa) {
            Larm.minne(MainActivity.this).edit().putBoolean("jaktBara", pa).apply();
            rita();
        }

        @JavascriptInterface
        public void valjTyst(boolean pa) {
            Larm.minne(MainActivity.this).edit().putBoolean("tyst", pa).apply();
            rita();
        }

        @JavascriptInterface
        public void dela(String text) {
            startActivity(Intent.createChooser(new Intent(Intent.ACTION_SEND).setType("text/plain").putExtra(Intent.EXTRA_TEXT, text), "Tipsa en vän"));
        }

        /** Från Förboka: kalendern öppnas med släppet ifyllt och man sparar själv, så appen behöver ingen behörighet. */
        @JavascriptInterface
        public void kalender(String titel, String text, double start, String reserv) {
            try {
                startActivity(new Intent(Intent.ACTION_INSERT, CalendarContract.Events.CONTENT_URI)
                        .putExtra(CalendarContract.EXTRA_EVENT_BEGIN_TIME, (long) start)
                        .putExtra(CalendarContract.EXTRA_EVENT_END_TIME, (long) start + 30 * 60 * 1000)
                        .putExtra(CalendarContract.Events.TITLE, titel)
                        .putExtra(CalendarContract.Events.DESCRIPTION, text)
                        .putExtra(CalendarContract.Events.AVAILABILITY, CalendarContract.Events.AVAILABILITY_FREE));
            } catch (ActivityNotFoundException e) {
                oppna(reserv);
            }
        }

        /** Från korgen: butiken och priserna står redan i mejlet, så att det går att kolla. */
        @JavascriptInterface
        public void felpris(String text) {
            try {
                startActivity(new Intent(Intent.ACTION_SENDTO, Uri.parse("mailto:egmtindustries@gmail.com?subject=" + Uri.encode("Fel pris i korgen") + "&body=" + Uri.encode(text))));
            } catch (ActivityNotFoundException ignored) { }
        }

        /** Från fliken Automater: frågorna står redan i mejlet, så att det går att lägga in automaten. */
        @JavascriptInterface
        public void tipsaAutomat() {
            try {
                startActivity(new Intent(Intent.ACTION_SENDTO, Uri.parse("mailto:egmtindustries@gmail.com?subject=" + Uri.encode("Tips om en kortautomat") + "&body=" + Uri.encode("Var står automaten? (butik, gata och ort)\n\n\nVad heter den eller vem äger den, om du vet?\n\n"))));
            } catch (ActivityNotFoundException ignored) { }
        }

        /** Öppnar ett mejl till oss. Version och telefon skrivs med synligt, så att den som skriver kan ta bort det. */
        @JavascriptInterface
        public void tyck() {
            String om = "Packtown " + BuildConfig.VERSION_NAME + ", Android " + Build.VERSION.RELEASE + ", " + Build.MANUFACTURER + " " + Build.MODEL;
            try {
                startActivity(new Intent(Intent.ACTION_SENDTO, Uri.parse("mailto:egmtindustries@gmail.com?subject=" + Uri.encode("Tyck till om Packtown") + "&body=" + Uri.encode("\n\n\n" + om))));
            } catch (ActivityNotFoundException e) {
                oppna("https://packtown.se/appen/#fragor");
            }
        }

        @JavascriptInterface
        public void valjNat(boolean nat) {
            Larm.minne(MainActivity.this).edit().putBoolean("nat", nat).apply();
            Push.stallIn(getApplicationContext());
            rita();
        }

        @JavascriptInterface
        public void tillat() {
            runOnUiThread(() -> {
                // Har man sagt nej två gånger frågar Android inte mer. Då är det inställningarna som gäller.
                boolean fragat = Larm.minne(MainActivity.this).getBoolean("fragat", false);
                if (Build.VERSION.SDK_INT >= 33 && (!fragat || shouldShowRequestPermissionRationale(Manifest.permission.POST_NOTIFICATIONS))) {
                    Larm.minne(MainActivity.this).edit().putBoolean("fragat", true).apply();
                    requestPermissions(new String[]{Manifest.permission.POST_NOTIFICATIONS}, 1);
                } else {
                    startActivity(new Intent(Settings.ACTION_APP_NOTIFICATION_SETTINGS).putExtra(Settings.EXTRA_APP_PACKAGE, getPackageName()));
                }
            });
        }

        @JavascriptInterface
        public void oppna(String url) {
            if (!url.startsWith("https://")) return;
            try {
                startActivity(new Intent(Intent.ACTION_VIEW, Uri.parse(url)));
            } catch (ActivityNotFoundException ignored) { }
        }

        @JavascriptInterface
        public void testa() {
            try {
                JSONObject vara = new JSONObject().put("namn", "Så här ser ett larm ut").put("pris", "").put("url", "https://www.google.com/search?q=samlarkort");
                Larm.visa(getApplicationContext(), new JSONObject().put("id", "test").put("test", true).put("rubrik", "Testlarm från Packtown").put("varor", new JSONArray().put(vara)));
            } catch (JSONException ignored) { }
        }
    }
}
