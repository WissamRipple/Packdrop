import sys,re,json,time
sys.path.insert(0,'vakt')
import vakt
from concurrent.futures import ThreadPoolExecutor
A=json.load(open('alfa.json'))
al=[k for k,v in A.items() if re.search('TCG|CCG|Card Game|Vanguard|Magic|Lorcana|Gundam|Digimon|Star Wars|Godzilla|Wei|Yu-Gi|Shadow|Hololive|Altered|Forge|Union',v) and not re.search('LCG|Arkham|Champions$',v)]
S={'alphaspel':[f'https://alphaspel.se/{k}/upcoming/' for k in al]+['https://alphaspel.se/1762-pokemon-tcg/upcoming/?page=2'],
'playoteket':['https://playoteket.com/robots.txt','https://playoteket.com/451-foerhandsboka'],
'sfbok':['https://www.sfbok.se/sv/spel/samlarkortspel-tcg-ccg?page=2'],
'webhallen':['https://www.webhallen.com/api/productdiscovery/search/pokemon?page=2&touchpoint=DESKTOP&totalProductCountSet=true']}
D=json.load(open('prod.json'))
def en(x):
    id,us=x
    for i,u in enumerate(us):
        try:t=vakt.hamta(u);open(f'ut/{id}_{i}.html','w').write(t);print(id,i,len(t),u,flush=True)
        except Exception as e:print(id,i,'FEL',e,u,flush=True)
        time.sleep(2.5)
with ThreadPoolExecutor(12) as p:list(p.map(en,[*S.items(),*D.items()]))
