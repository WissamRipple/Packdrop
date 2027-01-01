#!/bin/bash
# Bygger packtown.se av filerna i webb/ och lägger resultatet i docs/, som GitHub Pages visar.
# Kör: ./hemsida.sh            bygger bara
#      ./hemsida.sh "vad du ändrat"   bygger och skickar ut
# Behöver: git, Python 3 och "pip install fonttools beautifulsoup4".
set -e
cd "$(dirname "$(realpath "$0")")"
D=$(mktemp -d); git fetch -q --depth 1 origin data 2>/dev/null || git fetch -q origin data; for f in varor spelvaror; do git show FETCH_HEAD:$f.json > $D/$f.json; done
git fetch -q --depth 1 origin tillbehor 2>/dev/null || git fetch -q origin tillbehor; git show FETCH_HEAD:tillbehor.json > $D/tillbehor.json
rm -rf webb/ut; cp -r docs webb/ut; rm -rf webb/ut/{lager,korgen,forboka,automater,testa,lista,tillbehor,app,nara,centrering,kopa-pokemonkort}
(cd webb; python3 bygg.py publik; python3 sidor.py ut $D/varor.json $D/spelvaror.json $D/tillbehor.json | tail -1)
cd webb/ut; for m in lager korgen forboka automater testa lista tillbehor app nara centrering kopa-pokemonkort; do [ -f $m/index.html ] || { echo "Sidan $m byggdes inte"; exit 1; }; done; cd ../..
cp webb/ut/{index.html,sitemap.xml,robots.txt,sok.xml,manifest.json,maskot.js,rakna.js,korg.js,forboka.js,automater.js,lista.js,tillbehor.js,nara.js,centrera.js,dagar.js} docs/; cp webb/ut/appen/index.html docs/appen/; cp webb/ut/siffror/index.html docs/siffror/
for m in lager korgen forboka automater testa lista tillbehor app nara centrering kopa-pokemonkort; do rm -rf docs/$m; cp -r webb/ut/$m docs/$m; done
echo "Hemsidan är byggd i docs/"
[ -n "$1" ] || exit 0
git add docs webb; git diff --cached --quiet && { echo "Inget var ändrat"; exit 0; }
git commit -qm "$1"; git pull -q --rebase --autostash origin main; git push -q origin HEAD:main; echo "Hemsidan är skickad och syns om ett par minuter"
