package com.egmt.packtown;

import android.app.Activity;
import android.widget.LinearLayout;

/** Används när appen byggs utan annonser. Då finns ingen annonskod alls i den. */
final class Annons {
    Annons(Activity a, LinearLayout under, Runnable andrad) { }
    void starta() { }
    void vila() { }
    void stang() { }
    boolean harVal() { return false; }
    void visaVal() { }
}
