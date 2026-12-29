# Så kör du Packtown vidare

Allt som behövs för hemsidan, appen och vakten finns i det här projektet. Vem som helst som kan lite HTML, JavaScript och Python kan ta över, och det kan en annan AI också. Ge dem länken hit.

## Det här sköter sig självt

Vakten läser butikerna, tillbehören, förbokningarna och frakten med GitHub Actions. Hemsidan ligger på GitHub Pages. Ingen dator behöver vara på.

- Står allt still länge kan GitHub pausa schemana. Gå till fliken **Actions**, välj jobbet och tryck **Enable workflow**.
- Byt inte namn på projektet eller kontot, gör det inte privat och ta inte bort grenarna. Appen och hemsidan hämtar sina listor härifrån.

## Ändra hemsidan

| Vad | Fil |
|---|---|
| Startsidan, menyn och alla undersidor | `webb/sidor.py` |
| Sidan om appen | `webb/mall.html` |
| Hur listor, sökning och varans ruta fungerar | `webb/lager/lager.js` |
| Färger och utseende | `webb/lager/lager.css` |
| Korgen, Förboka, Automater, önskelistan, tillbehören | `webb/korg.js`, `webb/forboka.js`, `webb/automater.js`, `webb/lista.js`, `webb/tillbehor.js` |
| Sidan för testare | `webb/testa.html` |

1. Öppna filen här på GitHub, tryck på pennan, ändra och tryck **Commit changes**.
2. Gå till **Actions**, välj **Bygg hemsidan** och tryck **Run workflow**.
3. Vänta ett par minuter och ladda om packtown.se.

Ändra aldrig i `docs/` för hand. Den mappen skrivs över varje gång hemsidan byggs. På en egen dator gör `./hemsida.sh "vad du ändrat"` samma sak.

Blev något fel: öppna filen, tryck **History** och ta tillbaka den gamla versionen.

## Butiker, kortautomater och frakt

- `vakt/butiker.json` är listan över butiker. En ny Shopify-butik är tre rader.
- `vakt/automater.json` är kortautomaterna.
- `vakt/frakt.json` är frakten.
- `python3 tester/test_vakt.py` visar om något gått sönder.

## Appen

1. Skärmen ligger i `skarm/app.js` (det som händer) och `skarm/delar.py` (utseende och text). Kör `python3 skarm/bygg.py`, så hamnar den i `app/`. Resten av appen är Java i `app/src/main/java/`. Samma skärm visas i mobilens webbläsare på packtown.se. Det som skiljer webbläsaren från appen ligger i `webb/telefon.js`, så kör också `./hemsida.sh` när du ändrat skärmen.
2. När ändringen är skickad hit bygger GitHub appen och provar den på en telefon. Resultatet hamnar i grenen `bygge`, filen till Google Play heter `play/Packtown-osignerad.aab`.
3. Signera filen med nyckeln till Packtown. Den ligger inte här, utan hos den som äger appen:
   `jarsigner -keystore packtown-nyckel.jks -sigalg SHA256withRSA -digestalg SHA-256 Packtown.aab packtown`
4. Ladda upp den i Play Console, under Testning eller Produktion.

## Domänen

packtown.se är köpt hos Hostup och pekar på GitHub Pages. Den måste förnyas varje år, annars slutar adressen att fungera.
