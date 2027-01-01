"""Lär sig namnen på nya Pokémonset, så att prisjämförelsen fungerar även om ingen uppdaterar listan för hand.

Namnen kommer från den öppna listan PokemonTCG/pokemon-tcg-data på GitHub. De sparas i nya_set.json och sortera.py läser dem.
Bara tydliga namn tas med: minst två ord, och inget som redan finns. Går något fel ändras ingenting.
"""
import json, re, sys, urllib.request
from pathlib import Path
import sortera

KALLA = "https://raw.githubusercontent.com/PokemonTCG/pokemon-tcg-data/master/sets/en.json"
FRAN = "2026/11/01"  # allt äldre är redan inlagt för hand
SKRAP = re.compile(r"promo|energ|classic collection|trainer gallery|black star|galarian gallery|mcdonald|trick or trade|battle academy|shiny vault", re.I)


def nya(lista, kanda, hogst=8):
    ut = []
    for s in sorted(lista, key=lambda s: s.get("releaseDate", "")):
        namn, k = str(s.get("name", "")).strip(), sortera.enkel
        if s.get("releaseDate", "") < FRAN or SKRAP.search(namn) or not re.fullmatch(r"[A-Za-zÀ-ÿ0-9'&. -]{8,40}", namn) or len(re.findall(r"[A-Za-zÀ-ÿ]{2,}", namn)) < 2:
            continue
        if k(namn) == k(str(s.get("series", ""))) or k(namn) in {k(x) for x in [*kanda, *ut]}:
            continue
        ut.append(namn)
    return ut if len(ut) <= hogst else []  # så många på en gång betyder att källan har gjort om sig


def main():
    lista = json.loads(urllib.request.urlopen(urllib.request.Request(KALLA, headers={"User-Agent": "Packtown"}), timeout=60).read())
    assert isinstance(lista, list) and len(lista) > 100, "listan ser inte ut som den brukar"
    gamla = json.loads(sortera.NYA.read_text("utf-8")) if sortera.NYA.exists() else []
    hittade = nya(lista, sortera.ENG + sortera.FLER + sortera.SERIER)
    if hittade:
        sortera.NYA.write_text(json.dumps(gamla + hittade, ensure_ascii=False, indent=1) + "\n", "utf-8")
    print("Nya set: " + (", ".join(hittade) or "inga"))


if __name__ == "__main__":
    main()
