package com.egmt.packtown;

import android.app.Activity;
import android.util.Log;
import android.view.Gravity;
import android.view.View;
import android.widget.LinearLayout;
import android.widget.TextView;

import com.google.android.gms.ads.AdListener;
import com.google.android.gms.ads.AdRequest;
import com.google.android.gms.ads.AdSize;
import com.google.android.gms.ads.AdView;
import com.google.android.gms.ads.LoadAdError;
import com.google.android.gms.ads.MobileAds;
import com.google.android.gms.ads.RequestConfiguration;
import com.google.android.ump.ConsentDebugSettings;
import com.google.android.ump.ConsentInformation;
import com.google.android.ump.ConsentRequestParameters;
import com.google.android.ump.UserMessagingPlatform;

/** En annons längst ner, från AdMob. Inget hämtas innan man svarat på samtyckesfrågan. Utan annons syns ingen tom ruta. */
final class Annons {
    private final Activity a;
    private final LinearLayout ruta;
    private final Runnable andrad;
    private final ConsentInformation samtycke;
    private boolean fragat, hamtar;
    private AdView vy;

    Annons(Activity a, LinearLayout under, Runnable andrad) {
        this.a = a;
        this.andrad = andrad;
        samtycke = UserMessagingPlatform.getConsentInformation(a);
        ruta = new LinearLayout(a);
        ruta.setOrientation(LinearLayout.VERTICAL);
        ruta.setGravity(Gravity.CENTER_HORIZONTAL);
        ruta.setVisibility(View.GONE);
        // Ordet Annons och luften runt det håller isär annonsen och flikarna, så att ingen trycker fel.
        TextView t = new TextView(a);
        t.setText("Annons");
        t.setTextSize(11);
        t.setTextColor(0xFF9A958A);
        int d = dp(8);
        t.setPadding(d, d, d, d);
        ruta.addView(t, new LinearLayout.LayoutParams(-2, -2));
        under.addView(ruta, new LinearLayout.LayoutParams(-1, -2));
    }

    private int dp(int n) { return Math.round(n * a.getResources().getDisplayMetrics().density); }

    /** Körs varje gång appen öppnas. Frågar om samtycke en gång per start, och bara om det behövs. */
    void starta() {
        if (vy != null) vy.resume();
        if (fragat) return;
        fragat = true;
        ConsentRequestParameters.Builder p = new ConsentRequestParameters.Builder();
        if (BuildConfig.ANNONSPROV) p.setConsentDebugSettings(new ConsentDebugSettings.Builder(a).setDebugGeography(ConsentDebugSettings.DebugGeography.DEBUG_GEOGRAPHY_EEA).build());
        samtycke.requestConsentInfoUpdate(a, p.build(),
                () -> UserMessagingPlatform.loadAndShowConsentFormIfRequired(a, fel -> {
                    if (fel != null) Log.w("Packtown", "Samtyckesfrågan: " + fel.getMessage());
                    andrad.run();
                    hamta();
                }),
                fel -> {
                    Log.w("Packtown", "Samtycket kunde inte kollas: " + fel.getMessage());
                    hamta();
                });
        hamta();
    }

    private void hamta() {
        if (hamtar || !samtycke.canRequestAds() || a.isDestroyed()) return;
        hamtar = true;
        // Bara annonser som passar alla åldrar.
        MobileAds.setRequestConfiguration(new RequestConfiguration.Builder().setMaxAdContentRating(RequestConfiguration.MAX_AD_CONTENT_RATING_G).build());
        new Thread(() -> {
            MobileAds.initialize(a.getApplicationContext(), s -> { });
            a.runOnUiThread(this::visa);
        }).start();
    }

    private void visa() {
        if (a.isDestroyed()) return;
        View rot = a.getWindow().getDecorView();
        float tathet = a.getResources().getDisplayMetrics().density;
        int bredd = Math.round((rot.getWidth() > 0 ? rot.getWidth() : a.getResources().getDisplayMetrics().widthPixels) / tathet);
        vy = new AdView(a);
        vy.setAdUnitId(BuildConfig.ANNONS);
        // På en utvikt telefon räcker en vanlig bredd, annars tar annonsen för mycket plats.
        vy.setAdSize(AdSize.getCurrentOrientationAnchoredAdaptiveBannerAdSize(a, Math.min(bredd, 480)));
        vy.setAdListener(new AdListener() {
            @Override
            public void onAdLoaded() {
                Log.i("Packtown", "Annonsen visas");
                ruta.setVisibility(View.VISIBLE);
            }

            @Override
            public void onAdFailedToLoad(LoadAdError fel) { Log.w("Packtown", "Ingen annons: " + fel.getMessage()); }
        });
        ruta.addView(vy, new LinearLayout.LayoutParams(-2, -2));
        vy.loadAd(new AdRequest.Builder().build());
    }

    void vila() { if (vy != null) vy.pause(); }

    void stang() { if (vy != null) vy.destroy(); }

    /** Finns det ett val att ändra? Då visar appen knappen Annonsval. */
    boolean harVal() { return samtycke.getPrivacyOptionsRequirementStatus() == ConsentInformation.PrivacyOptionsRequirementStatus.REQUIRED; }

    void visaVal() {
        UserMessagingPlatform.showPrivacyOptionsForm(a, fel -> { if (fel != null) Log.w("Packtown", "Annonsval: " + fel.getMessage()); });
    }
}
