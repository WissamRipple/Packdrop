import json,re,sys,time,urllib.parse
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0,'vakt');import vakt
from bs4 import BeautifulSoup
T={'kortlabbet':['https://www.kortlabbet.se/category/pokemon-engelska','https://www.kortlabbet.se/category/pokemon-japanska'],
'holovault':['https://holovault.se/pokemonkort/booster-packs/','https://holovault.se/produkt/chaos-rising-boosterpaket-engelsk/','https://holovault.se/'],
'pokekid':['https://pokekid.se/boxar','https://pokekid.se/sidor/om-pokekid'],
'ellie':['https://elliecollectables.se/'],'hako':['https://hakotcg.se/'],'holofever':['https://holofever.se/','https://holofever.se/p/ascended-heroes-elite-trainer-box'],
'gameshop':['https://gameshop.se/product/kortspel/1667828/one-piece-the-time-of-battle-booster/','https://gameshop.se/attribute/brand/pokemon/'],
'mindstage':['https://mindstage.se/product-category/cardgames/pokemon/'],'4nerds':['https://4nerds.se/produkt-kategori/pokemon-tcg/'],'aaspel':['https://aaspel.se/kategori/tcg/pokemon-booster-boxes','https://aaspel.se/kategori/tcg/magic'],
'spelbutiken':['https://spelbutiken.se/','https://spelbutiken.se/leksaker/samlarkort/'],'boardgamer':['https://boardgamer.se/'],'leksaksborgen':['https://www.leksaksborgen.se/sv/articles/2.169.39101/pokemon-japanska-pokemon-m1l-mega-brave-booster-box-pokemon'],
'gaminghub':['https://gaminghub.se/category/pokemon','https://gaminghub.se/'],'magicmick':['https://magicmick.se/'],'kortstugan':['https://kortstugan.se/'],
'hobby':['https://hobbybutiken.com/collections.json?limit=250'],'lekobusa':['https://lekobusa.se/'],'lekextra':['https://lekextra.se/'],'candyplanet':['https://www.candyplanet.se/'],'arcadedreams':['https://arcadedreams.se/shop/pokemon'],'3spel':['https://www.3spel.se/kategori/kortspel-2/'],'cdon':['https://cdon.se/robots.txt','https://cdon.se/leksaker/samlarkort/pokemonkort/']}
def en(kv):
    k,L=kv;ut=[]
    for u in L:
        try:h=vakt.hamta(u)
        except Exception as e:ut.append([u,str(e)[:100]]);continue
        if u.endswith('250'):
            ut.append([u,[[c['handle'],c['title'],c.get('products_count')] for c in json.loads(h)['collections'] if re.search('pok|tcg|one|magic|lorcana|kort|yu',c['handle'])]]);continue
        S=BeautifulSoup(h,'html.parser');ln=sorted({urllib.parse.urlsplit(urllib.parse.urljoin(u,a['href'])).path for a in S.find_all('a',href=True)})
        ld=[x.string[:700] for x in S.find_all('script',type='application/ld+json') if x.string and 'Offer' in x.string][:2]
        for x in S(['script','style','svg']):x.decompose()
        t=re.sub(r'\s+',' ',S.get_text(' '))
        ut.append([u,len(h),t[:1500],'...'+t[-900:],ln[:70],ld,[t[max(0,m.start()-60):m.end()+60] for m in re.finditer(r'(?i)org\.? ?n(r|ummer)|leveranstid|importvara|beställningsvara|i lager|slutsåld|slut i lager|kommer snart|öppnar',t)][:10]]);time.sleep(1)
    return k,ut
with ThreadPoolExecutor(22) as p:json.dump(dict(p.map(en,T.items())),open('ut/titta.json','w'),ensure_ascii=False,indent=0)
