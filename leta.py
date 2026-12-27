# Läser om varje butik från grunden: allt som ser ut som ett oöppnat kortpaket och som inte finns på Packtown.
import json,re,sys,time,collections,urllib.parse
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0,'vakt');import vakt,spel,sortera
from bs4 import BeautifulSoup
U='https://raw.githubusercontent.com/WissamRipple/Packdrop/data/'
import urllib.request
las=lambda f:json.loads(urllib.request.urlopen(U+f,timeout=60).read())
visas=collections.defaultdict(set)
norm=lambda u:urllib.parse.urlsplit(urllib.parse.unquote(u)).path.rstrip('/').lower()
for f in('varor.json','spelvaror.json'):
    for v in las(f): visas[v['butik']].add(norm(v['url']))
B=json.load(open('vakt/butiker.json'));SB={}
for x in json.load(open('vakt/spelbutiker.json')): SB.setdefault(x['id'],[]).append(x)
PAKET=re.compile(r'booster|display|elite trainer|\betb\b|bundle|\btins?\b|collection|\bbox\b|\bdeck|blister|\bpack\b|starter|trove|premium|\bset\b|lek\b|paket|låda',re.I)
KORT=re.compile(r'pok[eé]mon|one ?piece|\bmagic\b|\bmtg\b|lorcana|yu-?gi|riftbound|star wars:? unlimited|digimon|dragon ?ball|gundam|weiss|flesh (and|&) blood|union arena|final fantasy|\btcg\b|\bccg\b|trading card|booster|kortspel|samlarkort|vanguard|shadowverse|hololive|sorcery|altered|grand archive|naruto|universus|battle spirits|godzilla|metazoo|force of will|elestrals|cyberpunk|palworld|star trek|topps|panini|kayou',re.I)
def skal(namn,kat,pok):
    s=[]
    m=vakt.UTAN.search(namn);n=vakt.MED.search(namn);g=spel.vilket(namn,kat)
    if re.search('pok[eé]mon',namn+' '+kat,re.I) and not g: s.append('pokemon');s.append('UTAN:'+m[0].lower() if m else 'saknar ord' if not n else 'borde synas')
    elif g: u=spel.UTAN.search(namn);s.append(g);s.append('UTAN:'+u[0].lower() if u else 'saknar ord' if not spel.MED.search(namn) else 'borde synas')
    else: s.append('okänt spel')
    return ' | '.join(s)
def en(b):
    r={'id':b['id'],'namn':b['namn'],'typ':b['typ'],'visas':len(visas[b['namn']]),'saknas':[]};net=urllib.parse.urlsplit(b['url']).netloc
    def lagg(url,namn,kat,pris):
        if norm(url) in visas[b['namn']]: r['traff']=r.get('traff',0)+1;return
        if PAKET.search(namn) and KORT.search(namn+' '+kat): r['saknas'].append([skal(namn,kat,0),namn[:90],kat[:60],pris,norm(url)[-70:]])
    try:
        if b['typ']=='shopify':
            for s in range(1,41):
                p=json.loads(vakt.hamta(f'https://{net}/products.json?limit=250&page={s}'))['products']
                if not p:break
                r['alla']=r.get('alla',0)+len(p)
                for x in p:
                    v=[y for y in x['variants'] if y.get('available')]
                    if v: lagg(f"https://{net}/products/{x['handle']}",x['title'],'|'.join([x.get('product_type') or '',x.get('vendor') or '',*(x.get('tags') if isinstance(x.get('tags'),list) else [])]),min(float(y['price']) for y in v))
                time.sleep(.6)
        elif b['typ']=='woo':
            for s in range(1,41):
                p=json.loads(vakt.hamta(f'https://{net}/wp-json/wc/store/v1/products?per_page=100&page={s}'))
                if not p:break
                r['alla']=r.get('alla',0)+len(p)
                for x in p:
                    if x.get('is_in_stock') and x.get('is_purchasable'): lagg(x['permalink'],vakt.tecken.unescape(x['name']),'|'.join(c['name'] for c in x.get('categories',[])),int(x['prices']['price'] or 0)/100)
                time.sleep(.6)
        else:
            # Vanliga sidor: vilka hyllor med kortspel finns i menyn och kartan, utöver dem vi läser?
            hittade=collections.Counter()
            for u in(b['hem'],f'https://{net}/'):
                try:
                    for a in BeautifulSoup(vakt.hamta(u),'html.parser').find_all('a',href=True):
                        p=urllib.parse.urlsplit(urllib.parse.urljoin(u,a['href']))
                        if p.netloc.removeprefix('www.')==net.removeprefix('www.'):hittade[p.path+('?'+p.query if re.search('kat|kol|typ|cat',p.query) else '')]+=1
                except Exception as e:r['nav']=str(e)[:80]
                time.sleep(1)
            r['hyllor']=sorted(x for x in hittade if re.search(r'pok|one-?piece|magic|mtg|lorcana|yu-?gi|riftbound|star-?wars|digimon|dragon-?ball|gundam|weiss|flesh|union-arena|final-fantasy|tcg|ccg|kortspel|samlarkort|booster|display|elite|etb|blister|tins?$|bundle|japan|kines|korean',x,re.I) and norm(x) not in visas[b['namn']])[:90]
            r['laser']=[b['url'],b.get('lank'),b.get('kollektioner'),*[[y['url'],y.get('kollektioner')] for y in SB.get(b['id'],[])]]
    except Exception as e:r['stopp']=str(e)[:200]
    return r
with ThreadPoolExecutor(40) as p: ut=list(p.map(en,[b for b in B if b['typ'] not in('ahlens','webhallenhus','lekiahus','nyheter')]))
json.dump(ut,open('ut/revision.json','w'),ensure_ascii=False,indent=0)
