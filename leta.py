import sys,re,json,time
sys.path.insert(0,'vakt')
import vakt
from concurrent.futures import ThreadPoolExecutor
W='https://www.webhallen.com/api/productdiscovery/search/{}?page=1&touchpoint=DESKTOP&totalProductCountSet=true'
S={'webhallen':[W.format(x) for x in('nauctis','flowing%20fists','riftbound%20legacy','lorcana%20inkdark','one%20piece%20card%20game','star%20wars%20unlimited')],
'wobg':['https://www.worldofboardgames.com/yu-gi-oh-tcg-immortal-phoenix-booster-pack-9-kort','https://www.worldofboardgames.com/magic-the-gathering-star-trek-play-booster-box-30-boosters','https://www.worldofboardgames.com/robots.txt'],
'sfbok':['https://www.sfbok.se/sv/spel/samlarkortspel-tcg-ccg?page=3','https://www.sfbok.se/sv/spel/samlarkortspel-tcg-ccg?page=4'],
'alphaspel':['https://alphaspel.se/1762-pokemon-tcg/?page=6','https://alphaspel.se/1760-magic-the-gathering/','https://alphaspel.se/4544-star-wars-unlimited-ccg/upcoming/','https://alphaspel.se/1763-yu-gi-oh/','https://alphaspel.se/1763-yu-gi-oh/?page=3'],
'mtgbutiken':['https://mtgbutiken.quickbutik.com/robots.txt'],
'nerdbutiken':['https://nerdbutiken.se/collections.json?limit=250','https://nerdbutiken.se/products/magic-the-gathering-marvel-darkhold-destiny-arcanum-bundle-engelska.js'],
'spelgalaxen':['https://spelgalaxen.se/products/star-wars-unlimited-legacy-of-skywalker-booster-display'],
'cardland':['https://www.cardland.se/forbokningar'],
}
def en(x):
    id,us=x
    for i,u in enumerate(us):
        try:t=vakt.hamta(u);open(f'ut/{id}_{i}.html','w').write(t);print(id,i,len(t),u,flush=True)
        except Exception as e:print(id,i,'FEL',e,u,flush=True)
        time.sleep(2.5)
with ThreadPoolExecutor(12) as p:list(p.map(en,S.items()))
