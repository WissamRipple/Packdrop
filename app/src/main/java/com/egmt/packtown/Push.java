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
            Larm.synka(getApplicationContext(), true);
        } catch (Exception e) {
            Log.w("Packtown", "Kunde inte hämta larm, kollen var femtonde minut tar det", e);
        }
    }

    /** Samma namn som amne() i vakt/server.py. */
    static String amne(String stad) { return "stad-" + Larm.enkel(stad).replaceAll("[^a-z0-9]+", "-"); }

    /** Ställer in vilka larm som ska väcka telefonen: vald stad, och nätbutiker om man vill ha dem. */
    static synchronized void stallIn(Context c) {
        if (!BuildConfig.PUSH || Larm.stad(c).isEmpty()) return;
        Set<String> vill = new HashSet<>();
        vill.add(amne(Larm.stad(c)));
        if (Larm.nat(c)) vill.add("nat");
        for (String a : vill) if (!har(c).contains(a)) FirebaseMessaging.getInstance().subscribeToTopic(a).addOnSuccessListener(v -> minns(c, a, true));
        for (String a : har(c)) if (!vill.contains(a)) FirebaseMessaging.getInstance().unsubscribeFromTopic(a).addOnSuccessListener(v -> minns(c, a, false));
    }

    private static Set<String> har(Context c) { return new HashSet<>(Larm.minne(c).getStringSet("amnen", new HashSet<>())); }

    /** Sparas först när Google svarat, annars prövas det igen nästa gång appen öppnas. */
    private static synchronized void minns(Context c, String amne, boolean pa) {
        Set<String> s = har(c);
        if (pa) s.add(amne); else s.remove(amne);
        Larm.minne(c).edit().putStringSet("amnen", s).apply();
    }
}
