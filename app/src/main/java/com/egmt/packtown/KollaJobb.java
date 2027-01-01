package com.egmt.packtown;

import android.app.job.JobParameters;
import android.app.job.JobService;
import android.util.Log;

/** Körs av Android ungefär var femtonde minut, även när appen är stängd. */
public class KollaJobb extends JobService {
    @Override
    public boolean onStartJob(JobParameters p) {
        new Thread(() -> {
            try {
                Larm.synka(getApplicationContext(), true);
            } catch (Exception e) {
                Log.w("Packtown", "Kunde inte hämta larm, försöker igen nästa gång", e);
            }
            try {
                Prislarm.synka(getApplicationContext(), BuildConfig.DATA_URL);
            } catch (Exception e) {
                Log.w("Packtown", "Kunde inte hämta priserna, försöker igen nästa gång", e);
            }
            try {
                Spana.notiser(getApplicationContext(), BuildConfig.TIPS_URL);
            } catch (Exception e) {
                Log.w("Packtown", "Kunde inte hämta tips, försöker igen nästa gång", e);
            }
            jobFinished(p, false);
        }).start();
        return true;
    }

    @Override
    public boolean onStopJob(JobParameters p) { return false; }
}
