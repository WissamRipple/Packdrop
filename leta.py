import json,re,sys,time,collections
sys.path.insert(0,'vakt');import vakt
from bs4 import BeautifulSoup
bas='https://www.sfbok.se/sv/spel/samlarkortspel-tcg-ccg/'
ut={'hyllor':{},'karta':[],'lista':{}}
def las(h):
    t=''.join(json.loads('"'+m+'"') for m in re.findall(r'self\.__next_f\.push\(\[1,"(.*?)"\]\)</script>',h,re.S));r={}
    for m in re.finditer(r'\{"displayName":"(?:[^"\\]|\\.)*","slug"',t):
        try:x,_=json.JSONDecoder().raw_decode(t[m.start():])
        except ValueError:continue
        if 'warehouseInventories' in x:r[x['skuCode']]={'namn':x['displayName'],'pris':x['price']['bestPriceInclVat'],'lager':{w['warehouseCode']:w['quantity'] for w in x['warehouseInventories']},'status':x.get('stockStatus'),'kommande':x.get('isUpcoming')}
    return t,r
for k in('pokemon-trading-card-game','magic-the-gathering','disney-lorcana-tcg','cyberpunk-tcg','star-wars-unlimited','yu-gi-oh','','pokemon-trading-card-game?page=2','magic-the-gathering?page=2','?page=2'):
    try:h=vakt.hamta((bas+k).rstrip('/').replace('/?','?'))
    except Exception as e:ut['hyllor'][k]=str(e);continue
    t,r=las(h);l=set(re.findall(r'href="(/sv/spel/samlarkortspel-tcg-ccg/(?:[a-z-]+/)?\d+/[^"?#]+)"',h));ut['hyllor'][k]=[len(r),len(l),re.findall(r'(\d+) produkter',h)[:3]];ut['lista'][k]=r
    if k in('pokemon-trading-card-game','magic-the-gathering',''):
        for p in sorted(l)[:14]:
            time.sleep(1.2)
            try:v=vakt.hamta('https://www.sfbok.se'+p)
            except Exception as e:continue
            sku=re.search(r'/(\d+)/',p)[1];of=re.findall(r'"availability":"https://schema.org/(\w+)"(?:[^{}]|\{[^{}]*\}|\{[^{}]*\{[^{}]*\}[^{}]*\})*?\}',v)
            S=[json.loads(s.string) for s in BeautifulSoup(v,'html.parser').find_all('script',type='application/ld+json') if '"offers"' in (s.string or '')]
            o=[(y.get('availableAtOrFrom',{}).get('@id','webb').split('#')[-1],y['availability'][-10:]) for s in S for x in s.get('@graph',[s]) for y in (x.get('offers') or []) if isinstance(y,dict)]
            ut['karta'].append([sku,r.get(sku),o])
    time.sleep(1.2)
json.dump(ut,open('ut/sf.json','w'),ensure_ascii=False,indent=0)
