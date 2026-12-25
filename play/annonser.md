# Så slås annonserna på

Vänta till efter det slutna testet, så att ingen testare råkar klicka på annonserna. Id:na är inte hemliga.

Gjort den 25 december 2026: AdMob-kontot, appen Packtown, bannern och samtyckesfrågan för EU (svenska och engelska, med knappen "Samtycker inte").

Kvar:

1. Fyll i betalningsuppgifterna i AdMob. Det gör kontots ägare själv.
2. Spara id:na i `app/annons.json`:

   ```json
   {"app": "ca-app-pub-7407421370805662~5523210714", "banner": "ca-app-pub-7407421370805662/2423917422"}
   ```

3. Bygg en ny version till Play och ändra svaren enligt `svar-i-play-console.md`.
4. Lägg upp `app-ads.txt` på webbplatsen som står på appens sida i Play. AdMob visar raden som ska stå där.
5. När appen är ute för alla: koppla den till Play i AdMob. Google granskar den innan annonserna visas fullt ut.

Klicka aldrig på egna annonser, då kan kontot stängas av. Prova med `./gradlew assembleDebug -Pannonsprov=ja`, som visar Googles provannonser.

Annonsen ligger längst ner, skild från flikarna och märkt Annons. Den visas bara när det finns en annons, och aldrig innan man svarat på samtyckesfrågan. Bara annonser som passar alla åldrar.

## Annonslänkar till butikerna

Butiker med affiliateprogram ger provision när någon köper. Gå med i till exempel Adtraction, ansök hos butiken och fyll i `annons` för den i `vakt/butiker.json`, med `{url}` där varans adress ska in. Appen märker länkarna "Annonslänk" själv. Ordningen i prisjämförelsen påverkas aldrig.
