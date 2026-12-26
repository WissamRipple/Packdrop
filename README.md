# Packtown

## Testare sökes!

Packtown säger till när Pokémonkort fylls på i svenska butiker. Välj din stad och få en notis. Innan appen kan släppas på Google Play behöver den testas av en mindre grupp. Det är gratis.

1. **Gå med i testgruppen:** https://groups.google.com/g/packtown-testare
2. **Tacka ja och ladda ner appen:** https://play.google.com/apps/testing/com.egmt.packtown

Använd samma Google-konto i båda stegen och ha kvar appen i minst 14 dagar. Du behöver en Android-telefon, finnas i Sverige och ha fyllt 18 år. Har du en äldre Packtown härifrån, ta bort den först. Frågor: egmtindustries@gmail.com

<img src="play/bilder/Testare%20sokes.png" width="360" alt="Testare sökes. QR-koden går till testgruppen på Google Grupper.">

Hemsida: https://packtown.se

Fristående app. Inte kopplad till Nintendo, The Pokémon Company eller butikerna.

## Om projektet

Välj stad, få en notis när en butik fyller på Pokémonkort. Man kan jaga särskilda set, söka i allt som finns i lager och välja varutyper.

- `app/` Androidappen. Skärmen ligger i `app/src/main/assets/index.html`. Frågar efter nya larm ungefär var 15:e minut i bakgrunden.
- `vakt/` Vakten som läser butikernas sidor. Körs av GitHub Actions var tionde minut och sparar larmen (`larm.json`) och allt som går att köpa (`varor.json`) i grenen `data`.
- `vakt/server.py` och `server/satt-upp.sh` Vakten på en egen server i Google Cloud, med direktnotiser. Se nedan.
- `play/` Utkast till integritetspolicy och text för Google Play.
- `vakt/butiker.json` Butikerna. En ny Shopify-butik är tre rader.

Testversionen byggs vid varje push och hamnar under Releases som `Packtown.apk`.
Repot måste vara publikt, annars kan appen inte läsa larmen.

## Server och direktnotiser

GitHub kör schemalagda jobb när det finns plats, i praktiken med 40 minuters mellanrum eller mer. Servern kollar ungefär var femte minut och väcker telefonerna direkt.

1. Skapa projektet `packtown` på console.firebase.google.com och koppla ett betalkonto till det.
2. Öppna shell.cloud.google.com och kör `bash <(curl -sL https://raw.githubusercontent.com/WissamRipple/Packdrop/main/server/satt-upp.sh)`
3. Spara raden som skrivs ut som `app/push.json`. Nästa bygge får direktnotiser och läser larmen från servern.
4. Ta bort `schedule` i `.github/workflows/vakt.yml` när alla har den nya versionen.

Servern hämtar ny kod från `main` var sjätte timme. Loggen: `gcloud compute ssh vakt --zone=us-central1-a --command='journalctl -u vakt -n 50'`

## Bilder

Vakten sparar bara länken till butikens egen produktbild. Appen visar bilden direkt från butiken, inget kopieras hit.
Sätt `"bilder": false` på en butik i `butiker.json` för att visa appens teckningar i stället. Be om butikens okej innan appen släpps.

## Pengar

1. **Annonslänkar.** Fyll i `annons` för en butik i `butiker.json`, med `{url}` där produktens adress ska in. Då går alla länkar den vägen och märks "Annonslänk" i appen, vilket marknadsföringslagen kräver.
2. **Plus.** `GRATIS_VANTAN_MIN` i `app/build.gradle` gör att gratisanvändare får larmet så många minuter senare. Köpet läggs in med Google Play Billing när appen finns i Play Console.

## Innan den släpps på Google Play

- Play-versionen byggs vid varje push som en provad, osignerad fil (`play/Packtown-osignerad.aab` i grenen `bygge`). Signera den med den hemliga nyckeln, som aldrig får ligga i repot.
- Texter, svar till formulären och hur annonser slås på ligger i `play/`.
- Slutet test med minst 12 testare i 14 dagar för nya privata utvecklarkonton.
- Fråga butikerna om lov att läsa deras lager och visa deras bilder.
- Pokémon får inte vara med i appens namn eller ikon. Skriv att appen inte hör ihop med The Pokémon Company.
