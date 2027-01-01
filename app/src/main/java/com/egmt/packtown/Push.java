package com.egmt.packtown;

import android.content.Context;
import android.util.Log;

import com.google.firebase.messaging.FirebaseMessaging;
import com.google.firebase.messaging.FirebaseMessagingService;
import com.google.firebase.messaging.RemoteMessage;

import java.util.HashSet;
import java.util.Set;

/** Direktnotiser. Servern väcker telefonen, sedan hämtar appen larmen själv och väljer dem som gäller. */
public class Push extends FirebaseMessagingService {
    @Override
    public void onMessageReceived(RemoteMessage m) {
        Log.i("Packtown", "Väckt av servern");
        try {
            // GitHub mellanlagrar i fem minuter. Med läsningens eget id i adressen kommer det nya direkt.
            String sha = m.getData().get("sha");
            boolean finns = sha != null && sha.matches("[0-9a-f]{40}") && BuildConfig.DATA_URL.endsWith("/data/");
            if (m.getData().containsKey("tips")) Spana.notiser(getApplicationContext(), finns ? BuildConfig.TIPS_URL.replaceFirst("tips/$", sha + "/") : BuildConfig.TIPS_URL);
            else {
                String kalla = finns ? BuildConfig.DATA_URL.replaceFirst("data/$", sha + "/") : BuildConfig.DATA_URL;
                if (m.getData().containsKey("pris")) Prislarm.synka(getApplicationContext(), kalla);
                else Larm.synka(getApplicationContext(), true, kalla);
            }
        } catch (Exception e) {
            Log.w("Packtown", "Kunde inte hämta larm, kollen var femtonde minut tar det", e);
        }
    }

    /** Samma namn som amne() i vakt/server.py. */
    static String amne(String stad) { return "stad-" + Jakt.enkel(stad).replaceAll("[^a-z0-9]+", "-"); }

    /** Ställer in vilka larm som ska väcka telefonen: vald stad, nätbutiker om man vill ha dem, de andra kortspelen man valt och tips nära orten. */
    static synchronized void stallIn(Context c) {
        if (!BuildConfig.PUSH || Larm.stad(c).isEmpty()) return;
        Set<String> vill = new HashSet<>();
        if (Larm.harSpel(c, "")) {
            for (String ort : Larm.orter(c)) vill.add(amne(ort));
            if (Larm.nat(c)) vill.add("nat");
        }
        for (String s : Larm.spel(c).split(",")) if (!s.equals("pokemon")) vill.add("spel-" + s);
        if (Spana.pa(c)) vill.add(amne(Larm.stad(c)).replaceFirst("^stad-", "tips-"));
        if (Prislarm.pa(c)) vill.add("pris");
        for (String a : vill) if (!har(c).contains(a)) FirebaseMessaging.getInstance().subscribeToTopic(a).addOnSuccessListener(v -> minns(c, a, true)).addOnFailureListener(e -> Log.w("Packtown", "Direktnotiser kunde inte slås på", e));
        for (String a : har(c)) if (!vill.contains(a)) FirebaseMessaging.getInstance().unsubscribeFromTopic(a).addOnSuccessListener(v -> minns(c, a, false));
    }

    private static Set<String> har(Context c) { return new HashSet<>(Larm.minne(c).getStringSet("amnen", new HashSet<>())); }

    /** Sparas först när Google svarat, annars prövas det igen nästa gång appen öppnas. */
    private static synchronized void minns(Context c, String amne, boolean pa) {
        Set<String> s = har(c);
        if (pa) s.add(amne); else s.remove(amne);
        Log.i("Packtown", "Direktnotiser för " + s);
        Larm.minne(c).edit().putStringSet("amnen", s).apply();
    }
}
