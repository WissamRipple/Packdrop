src=open('titta_bas.py').read().split('def en(kv)')
exec(src[0]);T={'ellie':['https://elliecollectables.se/butik/Pokemon-TCG-Mega-Nihil-Zero-Booster-Box-JP-p816421661','https://elliecollectables.se/butik/Pokemon-TCG-Mega-Lucario-ex-Figure-Collection-p811070228'],
'sf':['https://www.sfbok.se/sv/spel/samlarkortspel-tcg-ccg/pokemon-trading-card-game','https://www.sfbok.se/sv/spel/samlarkortspel-tcg-ccg/pokemon-trading-card-game/750949/pokemon-tcg-delta-reign-booster-bundle','https://www.sfbok.se/sv/spel/samlarkortspel-tcg-ccg/magic-the-gathering'],
'swepoke':['https://www.swepoke.se/alla-produkter/delta-reign-booster-bundle','https://www.swepoke.se/alla-produkter/one-piece/op-booster-box'],'bang':['https://bangerpack.se/pokemon/boosters-packs/pokemon-151-booster'],'wobg':['https://www.worldofboardgames.com/sallskapsspel/magic_the_gathering_tcg/','https://www.worldofboardgames.com/pokemon-tcg-pitch-black-elite-trainer-box-max-1-st-per-kund'],
'gameshop':['https://gameshop.se/produkt-kategori/kortspel/page/2/']}
exec('def en(kv)'+src[1].split('with ThreadPool')[0]);json.dump(dict(ThreadPoolExecutor(6).map(en,T.items())),open('ut/titta.json','w'),ensure_ascii=False,indent=0)
