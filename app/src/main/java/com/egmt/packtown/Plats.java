package com.egmt.packtown;

import android.Manifest;
import android.annotation.SuppressLint;
import android.content.Context;
import android.content.pm.PackageManager;
import android.location.Location;
import android.location.LocationListener;
import android.location.LocationManager;
import android.os.Build;
import android.os.Bundle;
import android.os.Handler;
import android.os.Looper;

import java.util.function.Consumer;

/** Tar reda på var telefonen är när man ber om det, en gång i taget. Används bara i fliken Nära. */
final class Plats {
    private static final long FARSK = 5 * 60_000L, VANTA = 12_000L;

    private Plats() { }

    static boolean far(Context c) {
        return c.checkSelfPermission(Manifest.permission.ACCESS_COARSE_LOCATION) == PackageManager.PERMISSION_GRANTED;
    }

    /** Ger platsen, eller null om den inte går att få fram. */
    @SuppressLint("MissingPermission")
    @SuppressWarnings("deprecation")
    static void hamta(Context c, Consumer<Location> svar) {
        LocationManager lm = c.getSystemService(LocationManager.class);
        Location sist = null;
        for (String p : lm.getAllProviders()) {
            try {
                Location l = lm.getLastKnownLocation(p);
                if (l != null && (sist == null || l.getTime() > sist.getTime())) sist = l;
            } catch (SecurityException ignored) { }  // GPS kräver exakt plats på äldre Android
        }
        if (sist != null && System.currentTimeMillis() - sist.getTime() < FARSK) {
            svar.accept(sist);
            return;
        }
        boolean exakt = c.checkSelfPermission(Manifest.permission.ACCESS_FINE_LOCATION) == PackageManager.PERMISSION_GRANTED;
        String[] val = {Build.VERSION.SDK_INT >= 31 ? LocationManager.FUSED_PROVIDER : LocationManager.NETWORK_PROVIDER, LocationManager.NETWORK_PROVIDER, exakt ? LocationManager.GPS_PROVIDER : LocationManager.NETWORK_PROVIDER};
        String kalla = null;
        for (String p : val) if (kalla == null && lm.getAllProviders().contains(p) && lm.isProviderEnabled(p)) kalla = p;
        // En gammal plats duger om ingen ny går att få, men inte från i går.
        Location reserv = sist != null && System.currentTimeMillis() - sist.getTime() < 12 * 3600_000L ? sist : null;
        if (kalla == null) {
            svar.accept(reserv);
            return;
        }
        boolean[] klar = {false};
        LocationListener ly = new LocationListener() {
            @Override
            public void onLocationChanged(Location l) {
                if (klar[0]) return;
                klar[0] = true;
                svar.accept(l);
            }

            // Måste finnas på Android 8 till 10.
            @Override
            public void onStatusChanged(String p, int s, Bundle b) { }

            @Override
            public void onProviderEnabled(String p) { }

            @Override
            public void onProviderDisabled(String p) { }
        };
        try {
            lm.requestSingleUpdate(kalla, ly, Looper.getMainLooper());
        } catch (SecurityException e) {
            klar[0] = true;
            svar.accept(reserv);
            return;
        }
        new Handler(Looper.getMainLooper()).postDelayed(() -> {
            if (klar[0]) return;
            klar[0] = true;
            lm.removeUpdates(ly);
            svar.accept(reserv);
        }, VANTA);
    }
}
