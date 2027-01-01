package com.egmt.packtown;

import android.content.ContentProvider;
import android.content.ContentValues;
import android.content.Context;
import android.database.Cursor;
import android.net.Uri;
import android.os.ParcelFileDescriptor;

import java.io.File;
import java.io.FileNotFoundException;

/** En enda plats för kameran att lägga bilden i centreringsmätaren. Den ligger i appens egen mapp och skrivs över varje gång. */
public class Bild extends ContentProvider {
    static Uri plats(Context c) { return Uri.parse("content://" + c.getPackageName() + ".bild/kort.jpg"); }

    private static File fil(Context c) { return new File(c.getCacheDir(), "kort.jpg"); }

    /** Tar bort förra bilden. */
    static void rensa(Context c) { fil(c).delete(); }

    static boolean finns(Context c) { return fil(c).length() > 0; }

    @Override public boolean onCreate() { return true; }

    @Override
    public ParcelFileDescriptor openFile(Uri u, String lage) throws FileNotFoundException {
        if (!"/kort.jpg".equals(u.getPath())) throw new FileNotFoundException();
        return ParcelFileDescriptor.open(fil(getContext()), ParcelFileDescriptor.parseMode(lage));
    }

    @Override public String getType(Uri u) { return "image/jpeg"; }
    @Override public Cursor query(Uri u, String[] p, String s, String[] a, String o) { return null; }
    @Override public Uri insert(Uri u, ContentValues v) { return null; }
    @Override public int update(Uri u, ContentValues v, String s, String[] a) { return 0; }
    @Override public int delete(Uri u, String s, String[] a) { return 0; }
}
