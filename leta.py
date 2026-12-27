import sys,re,json,time
sys.path.insert(0,'vakt')
import vakt
from concurrent.futures import ThreadPoolExecutor
S={'whp':['https://www.webhallen.com/api/product/404551','https://www.webhallen.com/api/product/404538','https://www.webhallen.com/robots.txt','https://www.webhallen.com/api/productdiscovery/search/pokemon?page=1&touchpoint=DESKTOP&totalProductCountSet=true'],
'alf':['https://alphaspel.se/1762-pokemon-tcg/?page=3','https://alphaspel.se/1762-pokemon-tcg/?page=4','https://alphaspel.se/1762-pokemon-tcg/?page=5','https://alphaspel.se/4544-star-wars-unlimited-ccg/','https://alphaspel.se/7964-riftbound-league-of-legends-tcg/'],
'bang':['https://bangerpack.se/robots.txt','https://bangerpack.se/pokemon/delta-reign'],
'nordictcg':['https://nordictcg.se/robots.txt','https://nordictcg.se/']}
def en(x):
    id,us=x
    for i,u in enumerate(us):
        try:t=vakt.hamta(u);open(f'ut/{id}_{i}.html','w').write(t);print(id,i,len(t),u,flush=True)
        except Exception as e:print(id,i,'FEL',e,u,flush=True)
        time.sleep(2.5)
with ThreadPoolExecutor(12) as p:list(p.map(en,S.items()))
