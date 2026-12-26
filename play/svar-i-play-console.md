# Svar till formulären i Play Console

Gäller appen som den är byggd nu. Rutan "med annonser" gäller först när `app/annons.json` finns.

| Formulär | Svar |
| --- | --- |
| Integritetspolicy | https://github.com/WissamRipple/Packdrop/blob/main/play/integritetspolicy.md |
| Åtkomst till appen | Allt går att använda utan inloggning |
| Annonser | Nej. **Med annonser: Ja** |
| Målgrupp | 18 år och äldre |
| Kan locka barn | Nej, appen är för vuxna samlare. Texten och bilderna visar inga figurer |
| Nyhetsapp, hälsoapp, finansiella tjänster, myndighetsapp | Nej |
| Annons-id | Nej. **Med annonser: Ja, för annonsering, statistik och skydd mot fusk** |
| Innehållsklassning | Kategori: övriga appar. Onlineinnehåll: ja, eftersom appen visar produktlistor. Inget våld, sex, språk, droger eller spel om pengar. Användare kan inte skriva till varandra, bara välja ur fasta listor när de tipsar om kort i en butik. Ett tips visar att någon, utan namn, var i butiken, så på frågan om plats delas med andra är svaret ja. Inga köp i appen |

## Datasäkerhet

Samlar appen in data? **Ja.** Krypteras den på vägen? **Ja.** Kan man skapa konto? **Nej.**

| Uppgift | Samlas in | Delas | Varför |
| --- | --- | --- | --- |
| Enhets-id eller andra id:n (Firebase-id) | Ja | Nej | Appens funktion, för notiserna |
| Ungefärlig plats (orten man väljer själv) | Ja | Nej | Appens funktion, för rätt larm |
| Exakt plats (butiken man tipsar om, frivilligt) | Ja | Nej | Appens funktion |
| Användar-id (slumpat id för den som tipsar, frivilligt) | Ja | Nej | Appens funktion, skydd mot fusk |
| Annat användargenererat innehåll (tipset, frivilligt) | Ja | Nej | Appens funktion |

**Med annonser läggs det här till**, enligt Googles egen lista för annonskoden:

| Uppgift | Samlas in | Delas | Varför |
| --- | --- | --- | --- |
| Enhets-id eller andra id:n (annons-id) | Ja | Ja | Annonsering, statistik, skydd mot fusk |
| Ungefärlig plats (från IP-adressen) | Ja | Ja | Annonsering, statistik, skydd mot fusk |
| Interaktioner i appen | Ja | Ja | Annonsering, statistik, skydd mot fusk |
| Diagnostik | Ja | Ja | Annonsering, statistik, skydd mot fusk |

Källor: firebase.google.com/docs/android/play-data-disclosure och developers.google.com/admob/android/privacy/play-data-disclosure

## Slutet test

Inskickat för granskning den 25 december 2026, version 17. Bilderna i butiken är märkta som gjorda med AI.

Nya privata konton måste ha minst 12 testare som är med 14 dagar i sträck innan appen får släppas till alla. Ta med 20, så gör det inget om någon hoppar av. Testarna måste ta bort testversionen från GitHub först, för den är signerad med en annan nyckel.
