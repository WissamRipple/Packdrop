import hashlib,json,re,time,urllib.error,urllib.parse,urllib.request,datetime
from concurrent.futures import ThreadPoolExecutor
UA={'User-Agent':'PacktownBot/0.1 (lagerbevakning av samlarkort; kontakt: github.com/WissamRipple/Packdrop)','Accept-Language':'sv-SE,sv','Cookie':'localization=SE; cart_currency=SEK'}
def get(u,d=None): return urllib.request.urlopen(urllib.request.Request(u,d,UA),timeout=100).read().decode('utf-8','replace')
SPEL=re.compile(r'one ?piece|weiss|wei[sß]|schwarz|lorcana|yu-?gi-?oh|ygo|magic|mtg|digimon|dragon ?ball|riftbound|star ?wars|gundam|union ?arena|final ?fantasy|flesh|digi|altered|sorcery|bandai|cardfight|vanguard|hololive|grand archive|naruto|jujutsu|bleach|godzilla|shadowverse',re.I)
but=json.load(open('butiker2.json'))
def shop(b):
    ut={'varor':[],'koll':[],'lankar':[]}
    try:
        rot='https://'+urllib.parse.urlsplit(b['url']).netloc
        if b['typ']=='shopify':
            if '/collections/' not in b['url']:
                for s in range(1,b['sidor']+1):
                    p=json.loads(get(b['url'].replace('{sida}',str(s))))['products']
                    if not p: break
                    for x in p:
                        t=f"{x['title']} {x.get('vendor','')} {x.get('product_type','')} {x.get('tags','')}"
                        if re.search('pok[eé]mon',t,re.I) and not SPEL.search(x['title']): continue
                        ut['varor'].append([x['title'],x.get('vendor',''),x.get('product_type',''),x.get('tags','') if isinstance(x.get('tags'),str) else ', '.join(x.get('tags') or [])[:160],any(v.get('available') for v in x['variants']),x['variants'][0].get('price'),x['handle']])
                    time.sleep(1)
            for s in range(1,5):
                k=json.loads(get(f'{rot}/collections.json?limit=250&page={s}'))['collections']
                ut['koll']+=[[c['title'],c['handle'],c.get('products_count')] for c in k if SPEL.search(c['title']+' '+c['handle'])]
                if len(k)<250: break
                time.sleep(1)
        else:
            h=get(rot+'/')+get(b['hem'])
            ut['lankar']=sorted({urllib.parse.urljoin(rot,m) for m in re.findall(r'href="([^"#]{3,160})"',h) if SPEL.search(m)})[:60]
    except Exception as e: ut['fel']=str(e)[:200]
    return b['id'],ut
with ThreadPoolExecutor(40) as p: json.dump(dict(p.map(shop,but)),open('ut/spel.json','w'),ensure_ascii=False)
q='[out:json][timeout:170];area["ISO3166-1"="SE"][admin_level=2]->.s;node["place"~"^(city|town|village|suburb|quarter|borough|hamlet)$"]["name"](area.s);out;'
for host in ('https://overpass-api.de/api/interpreter','https://overpass.kumi.systems/api/interpreter'):
    try:
        json.dump([[e['tags']['name'],e['tags']['place'],round(e['lat'],4),round(e['lon'],4),e['tags'].get('population','')] for e in json.loads(get(host,urllib.parse.urlencode({'data':q}).encode()))['elements']],open('ut/orter.json','w'),ensure_ascii=False);break
    except Exception as e: print(e)
