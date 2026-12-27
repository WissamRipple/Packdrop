import json,re,sys,time
sys.path.insert(0,'vakt');import vakt
u='https://www.sfbok.se/sv/spel/samlarkortspel-tcg-ccg/pokemon-trading-card-game'
h=vakt.hamta(u);open('ut/lista.html','w').write(h)
time.sleep(2);h=vakt.hamta(u+'/750949/pokemon-tcg-delta-reign-booster-bundle');open('ut/vara.html','w').write(h)
for i,x in enumerate(('https://bangerpack.se/pokemon','https://www.swepoke.se/ovriga-tcg/magic-the-gathering','https://www.swepoke.se/alla-produkter/one-piece/op-booster-packs','https://www.worldofboardgames.com/sallskapsspel/magic_the_gathering_tcg/','https://www.worldofboardgames.com/sallskapsspel/pokemon_tcg/','https://bangerpack.se/tcg-samlarkort/one-piece')):
    try:open(f'ut/s{i}.html','w').write(vakt.hamta(x))
    except Exception as e:open(f'ut/s{i}.html','w').write(str(e))
    time.sleep(1)
