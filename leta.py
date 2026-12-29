import sys,json,os,re,time,html
sys.path.insert(0,'vakt');import vakt
from concurrent.futures import ThreadPoolExecutor
os.makedirs('ut',exist_ok=True)
B=[b for b in json.load(open('vakt/butiker.json')) if b['typ'] in('shopify','woo')]
T=re.compile(r"sleeve|top ?loader|magnet(isk|ic)? ?(holder|hållare)|one-?touch|semi[- ]rigid|card saver|pärm|binder|portfolio|album|deck ?box|deckbox|card ?box|playmat|play mat|spelmatt|akryl|acrylic|förvaring|storage|kortfick|pocket pages|plastfick|team bag|ultra ?pro|gamegenic|ultimate guard|dragon shield|vault ?x|kortlåda|kortställ|display ?(stand|case)|tärning|dice",re.I)
def las(b):
    ut,fel=[],''
    bas='https://'+b['url'].split('/')[2]
    for s in range(1,41):
        try:
            if b['typ']=='shopify':
                d=json.loads(vakt.hamta(f'{bas}/products.json?limit=250&page={s}'))['products']
                for p in d:
                    if T.search(f"{p['title']} {p.get('product_type','')} {p.get('tags','')}"):
                        ut.append([p['title'],p.get('vendor',''),p.get('product_type',''),(p.get('tags') if isinstance(p.get('tags'),str) else ', '.join(p.get('tags') or []))[:120],[[v.get('title'),v.get('sku'),v.get('price'),v.get('available')] for v in p['variants']][:12],p['handle'],len(p.get('images') or []),(p.get('images') or [{}])[0].get('src','')])
                if len(d)<200:break
            else:
                d=json.loads(vakt.hamta(f'{bas}/wp-json/wc/store/v1/products?per_page=100&page={s}'))
                for p in d:
                    n=html.unescape(p['name']);c=', '.join(html.unescape(x['name']) for x in p.get('categories') or [])
                    if T.search(n+' '+c):ut.append([n,'',c,'',[[None,p.get('sku'),int(p['prices']['price'] or 0)/100,p.get('is_in_stock')]],p['permalink'],1,(p.get('images') or [{}])[0].get('src','')])
                if len(d)<80:break
        except Exception as e:
            fel=str(e)[:80];break
        time.sleep(b.get('vila',1.5))
    return b['id'],ut,fel
with ThreadPoolExecutor(40) as p:R=list(p.map(las,B))
json.dump({i:{'v':u,'fel':f} for i,u,f in R},open('ut/r.json','w'),ensure_ascii=False)
