# Så kör du Packtown vidare

Allt som behövs för hemsidan, appen och vakten finns i det här projektet. Vem som helst som kan lite HTML, JavaScript och Python kan ta över, och det kan en annan AI också. Ge dem länken hit.

## Det här sköter sig självt

Vakten läser butikerna, tillbehören, förbokningarna och frakten med GitHub Actions. Hemsidan ligger på GitHub Pages. Ingen dator behöver vara på, och ingen behöver logga in.

| Vad | Hur ofta | Om det går fel |
|---|---|---|
| Lager och priser | var tionde minut | En butik som slutar svara försvinner ur listan efter en timme. Svarar ingen på två dygn visas inget lager alls, hellre än gamla priser |
| Förbokningar, automater, tillbehör | en eller två gånger i timmen | Startas om av sig självt |
| Skötseln, `vakt/skotsel.py` | varje natt | Startar om det som stannat och kollar att hemsidan svarar och att domänen är betald |
| Nya Pokémonset och en nybyggd hemsida | varje måndag | Blir något fel ligger den gamla kvar |
| Temadagarna, `webb/dagar.js` | rätt dag varje år | |

Behövs en människa skapar skötseln ett ärende som heter **Packtown behöver hjälp** under fliken **Issues**. GitHub mejlar då ägaren. Ärendet stängs av sig självt när allt fungerar igen.

- Har schemana ändå stannat: gå till fliken **Actions**, välj **Sköt om Packtown** och tryck **Enable workflow** och **Run workflow**. Den slår på resten.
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

packtown.se är köpt hos Hostup och pekar på GitHub Pages. Den måste förnyas, annars slutar adressen att fungera. Skötseln säger till 45 dagar innan. Går den ändå ut fungerar allt annat, även appen: ta bort `docs/CNAME`, så ligger hemsidan på wissamripple.github.io/Packdrop.

## Om ägaren inte kan sköta det

Det här går inte att göra av sig självt. Någon ägaren litar på behöver komma åt:

1. **GitHub.** Ägaren väljer en efterträdare under Settings, Account, Successor settings. Den personen kan då ta över projektet.
2. **Hostup**, för att betala domänen.
3. **Google-kontot** med Play Console och AdMob. Appen fungerar vidare hos alla som har den, men Google kräver en ny version ungefär en gång om året för att nya telefoner ska kunna hämta den.
4. **Signeringsnyckeln** till appen. Utan den går det inte att ge ut en ny version. Den får aldrig läggas här.
5. **Addrevenue**, där ersättningen från butikerna betalas ut.

Skriv aldrig lösenord eller nycklar i projektet, för alla kan läsa det.
