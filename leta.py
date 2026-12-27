import json,re,sys,time,urllib.parse
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0,'vakt');import vakt
from bs4 import BeautifulSoup
T={'sf':['https://www.sfbok.se/sv/spel/samlarkortspel-tcg-ccg/pokemon-trading-card-game/750949/pokemon-tcg-delta-reign-booster-bundle','https://www.sfbok.se/sv/spel/samlarkortspel-tcg-ccg','https://www.sfbok.se/robots.txt'],
'swepoke':['https://www.swepoke.se/','https://www.swepoke.se/alla-produkter/one-piece/op-booster-packs'],'bang':['https://bangerpack.se/','https://bangerpack.se/pokemon'],'wobg':['https://www.worldofboardgames.com/sallskapsspel/lorcana_tcg/','https://www.worldofboardgames.com/magic_the_gathering_tcg?dt=list'],
'gameshop':['https://gameshop.se/robots.txt','https://gameshop.se/?s=booster&post_type=product'],'nobutik':['https://www.gemlek.se/samlarkort'],
'ellie':['https://elliecollectables.se/butik/Pokemon-TCG-c193531630/'],'hako':['https://hakotcg.se/','https://hakotcg.se/produkt/c30-etb/']}
def en(kv):
    k,L=kv;ut=[]
    for u in L:
        try:h=vakt.hamta(u)
        except Exception as e:ut.append([u,str(e)[:100]]);continue
        S=BeautifulSoup(h,'html.parser');ln=sorted({urllib.parse.urlsplit(urllib.parse.urljoin(u,a['href'])).path for a in S.find_all('a',href=True)})
        raa=[h[max(0,m.start()-200):m.end()+900] for m in re.finditer(r'(?i)stockholm|availab|stock_?status|inventory',h)][:8] if k in('sf','ellie') else []
        for x in S(['script','style','svg']):x.decompose()
        t=re.sub(r'\s+',' ',S.get_text(' '))
        ut.append([u,len(h),t[:6000],ln,raa]);time.sleep(1.5)
    return k,ut
with ThreadPoolExecutor(8) as p:json.dump(dict(p.map(en,T.items())),open('ut/titta.json','w'),ensure_ascii=False,indent=0)
