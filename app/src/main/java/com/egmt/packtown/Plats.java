package com.egmt.packtown;

import android.Manifest;
import android.annotation.SuppressLint;
import android.content.Context;
import android.content.pm.PackageManager;
import android.location.Location;
import android.location.LocationListener;
import android.location.LocationManager;
import android.os.Bundle;
import android.os.Handler;
import android.os.Looper;

import java.util.function.Consumer;

/** Tar reda på var telefonen är när man ber om det, en gång i taget. Används bara i fliken Nära. */
final class Plats {
    private static final long FARSK = 5 * 60_000L, VANTA = 20_000L;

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
        // Alla källor som är på frågas samtidigt och den som svarar först gäller. Inomhus är det nätet, utomhus ofta GPS.
        java.util.List<String> kallor = new java.util.ArrayList<>();
        for (String p : new String[]{"fused", LocationManager.NETWORK_PROVIDER, exakt ? LocationManager.GPS_PROVIDER : LocationManager.NETWORK_PROVIDER})
            if (!kallor.contains(p) && lm.getAllProviders().contains(p) && lm.isProviderEnabled(p)) kallor.add(p);
        // En gammal plats duger om ingen ny går att få, men inte från i går.
        Location reserv = sist != null && System.currentTimeMillis() - sist.getTime() < 12 * 3600_000L ? sist : null;
        if (kallor.isEmpty()) {
            svar.accept(reserv);
            return;
        }
        boolean[] klar = {false};
        LocationListener ly = new LocationListener() {
            @Override
            public void onLocationChanged(Location l) {
                if (klar[0]) return;
                klar[0] = true;
                c.getSystemService(LocationManager.class).removeUpdates(this);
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
        for (String p : kallor) {
            try {
                lm.requestLocationUpdates(p, 0, 0, ly, Looper.getMainLooper());
            } catch (SecurityException | IllegalArgumentException ignored) { }  // då får någon av de andra svara
        }
        new Handler(Looper.getMainLooper()).postDelayed(() -> {
            if (klar[0]) return;
            klar[0] = true;
            lm.removeUpdates(ly);
            svar.accept(reserv);
        }, VANTA);
    }
}
