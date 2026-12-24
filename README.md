# Packtown

Välj stad, få en notis när en butik fyller på Pokémonkort. Man kan jaga särskilda set, söka i allt som finns i lager och välja varutyper.

- `app/` Androidappen. Skärmen ligger i `app/src/main/assets/index.html`. Frågar efter nya larm ungefär var 15:e minut i bakgrunden.
- `vakt/` Vakten som läser butikernas sidor. Körs av GitHub Actions var tionde minut och sparar larmen (`larm.json`) och allt som går att köpa (`varor.json`) i grenen `data`.
- `play/` Utkast till integritetspolicy och text för Google Play.
- `vakt/butiker.json` Butikerna. En ny Shopify-butik är tre rader.

Testversionen byggs vid varje push och hamnar under Releases som `Packtown.apk`.
Repot måste vara publikt, annars kan appen inte läsa larmen.

## Bilder

Vakten sparar bara länken till butikens egen produktbild. Appen visar bilden direkt från butiken, inget kopieras hit.
Sätt `"bilder": false` på en butik i `butiker.json` för att visa appens teckningar i stället. Be om butikens okej innan appen släpps.

## Pengar

1. **Annonslänkar.** Fyll i `annons` för en butik i `butiker.json`, med `{url}` där produktens adress ska in. Då går alla länkar den vägen och märks "Annonslänk" i appen, vilket marknadsföringslagen kräver.
2. **Plus.** `GRATIS_VANTAN_MIN` i `app/build.gradle` gör att gratisanvändare får larmet så många minuter senare. Köpet läggs in med Google Play Billing när appen finns i Play Console.

## Innan den släpps på Google Play

- Riktig push (Firebase Cloud Messaging) i stället för var 15:e minut, och en egen server för vakten. GitHubs schema är ofta sent.
- Egen signeringsnyckel, integritetspolicy och ett slutet test med minst 12 testare i 14 dagar för nya privata utvecklarkonton.
- Fråga butikerna om lov att läsa deras lager.
- Pokémon får inte vara med i appens namn eller ikon. Skriv att appen inte hör ihop med The Pokémon Company.
