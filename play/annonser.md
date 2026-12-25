# Så slås annonserna på

Koden är klar. Det enda som saknas är två id:n från AdMob. De är inte hemliga.

1. Skapa ett konto på admob.google.com och lägg till Packtown som Android-app.
2. Skapa en annonsenhet av typen **Banner**.
3. Skapa meddelandet för EU under **Sekretess och meddelanden**. Utan det visas inga annonser i Sverige.
4. Spara id:na i `app/annons.json`:

   ```json
   {"app": "ca-app-pub-0000000000000000~0000000000", "banner": "ca-app-pub-0000000000000000/0000000000"}
   ```

5. Bygg en ny version till Play och ändra svaren enligt `svar-i-play-console.md`.
6. Lägg upp `app-ads.txt` på webbplatsen som står på appens sida i Play. AdMob visar raden som ska stå där.
7. När appen är ute för alla: koppla den till Play i AdMob. Google granskar den innan annonserna visas fullt ut.

Klicka aldrig på egna annonser, då kan kontot stängas av. Prova med `./gradlew assembleDebug -Pannonsprov=ja`, som visar Googles provannonser.

Annonsen ligger längst ner, skild från flikarna och märkt Annons. Den visas bara när det finns en annons, och aldrig innan man svarat på samtyckesfrågan. Bara annonser som passar alla åldrar.

## Annonslänkar till butikerna

Butiker med affiliateprogram ger provision när någon köper. Gå med i till exempel Adtraction, ansök hos butiken och fyll i `annons` för den i `vakt/butiker.json`, med `{url}` där varans adress ska in. Appen märker länkarna "Annonslänk" själv. Ordningen i prisjämförelsen påverkas aldrig.
