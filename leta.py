import sys,re,json,time
sys.path.insert(0,'vakt')
import vakt
S=['https://alphaspel.se/1762-pokemon-tcg/353259-pokemon-tcg-mega-evolution-pitch-black-booster-pack','https://alphaspel.se/4544-star-wars-unlimited-ccg/366167-star-wars-unlimited-legacy-of-skywalker-booster-pack','https://alphaspel.se/1762-pokemon-tcg/','https://alphaspel.se/1760-magic-the-gathering/?page=2','https://alphaspel.se/1760-magic-the-gathering/','https://alphaspel.se/1762-pokemon-tcg/?page=2','https://alphaspel.se/3959-one-piece-card-game/','https://alphaspel.se/1763-yu-gi-oh/?page=2']
for i,u in enumerate(S):
    try:t=vakt.hamta(u);open(f'ut/a_{i}.html','w').write(t);print(i,len(t),u,vakt.fakta(t))
    except Exception as e:print(i,'FEL',e,u)
    time.sleep(2)
