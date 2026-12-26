import json,re,sys,time,html,gzip,urllib.request,urllib.parse,concurrent.futures as cf
sys.path.insert(0,'vakt');import vakt
H=vakt.hamta
U='''artstcg.se beamcardshop.com cardclub.se cardhaven.se cgpremium.se csmegastore.se dynastyvault.se firegames.se hobbybutiken.com pokeboxsverige.com racardshop.com speloteket.se truebinder.se ttvault.se tinymisters.com tcgbutik.se legend.se theswedishfish.se alaragames.se cardcave.se gamedungeon.se play-e.com swetcg.se kidsdreamstore.se www.lekiababyagavleborg.se fantasianorth.com frogmedvanner.se tcgmarket.se magickort.se gameshop.se petdragon.se lekextra.se leksaker.se nordictcg.se kortlagret.se cardbutiken.se packtopia.se kortshop.se kortverket.se samlarkompaniet.se kortkraft.se pokekraft.se kortparadiset.se'''.split()
def html_(id,url,lank,**k): return {'id':id,'namn':id,'typ':'html','url':url,'lank':lank,'sidor':3,'koll':24,**k}
B=[html_('alphaspel','https://alphaspel.se/1762-pokemon-tcg/?page={sida}','^/1762-pokemon-tcg/[^/]+$',sidor=6),
 html_('arcadedreams','https://arcadedreams.se/shop/pokemon?page={sida}','^/shop/[^/]+/[^/]+$',sidor=2),
 html_('cardland','https://www.cardland.se/pokemon?page={sida}','^/pokemon/[^/]+$',sidor=6),
 html_('playoteket','https://playoteket.com/80-pokemon?page={sida}',r'^/[^/]+/\d+-[^/]+\.html$',sidor=6),
 html_('spelexperten','https://www.spelexperten.com/sallskapsspel/pokemon/',r'^/sallskapsspel/pokemon/.+\.html$',sidor=1),
 html_('sweetnerds','https://sweetnerds.se/sv/categories/{kol}?page={sida}','^/sv/products/[^/]+$',kollektioner=['pokemon-eng','pokemon-jpch','pokemon-30th-celebration'],sidor=4),
 html_('nordicpulls','https://nordicpulls.se/produkter?kategori={kol}','^/produkt/[^/]+$',kollektioner=['booster','booster-box','bundle','collection'],sidor=1),
 html_('linne','https://www.linneelektronik.com/kategorier/samlarkort','^/butik/[^/]+$',sidor=1),
 html_('pokekort','https://pokekort.se/katalog?typ={kol}','^/kort/[0-9a-f-]+$',kollektioner=['booster','box','etb'],sidor=1,tyst=True),
 html_('packdrop','https://packdrop.se/shop','^/produkt/[^/]+$',sidor=1),
 html_('terratide','https://terratide.se/sv-se/samlarkort?Filter=41¤5:41¤5_Pokemon','^/sv-se/samlekort/',sidor=1,bara='pok'),
 html_('butiklyktan','https://butiklyktan.se/butik','^/produkter/[^/]+$',sidor=1,bara='pok'),
 html_('skapamer','https://www.skapamer.se/samlarkort','^/pokemon-[^/]+$',sidor=1,tyst=True),
 html_('randomnerd','https://www.randomnerd.se/pokemon','^/pokemon/[^/]+',sidor=1),
 html_('spelochsant','https://www.spelochsant.se/kategori/kortspel','^/produkt/[^/]+',sidor=1),
 html_('samlarverket','https://samlarverket.com/{kol}','^/(product|produkt)[^/]*/[^/]+$',kollektioner=['booster-packs','booster-boxes','booster-bundles'],sidor=1),
 html_('leksaksborgen','https://www.leksaksborgen.se/sv/articles/1045/pokemon',r'^/sv/articles/2\.',sidor=1)]
def auto(d):
    try: t=H('https://'+d+'/')
    except Exception as e: return {'id':d,'fel':str(e)[:90]}
    ti=(re.findall(r'<title[^>]*>([^<]{0,90})',t) or [''])[0].strip();org=re.findall(r'(?:org\.? ?(?:nr|nummer)[^0-9]{0,12})(\d{6}-?\d{4})',t,re.I)[:1]
    b={'id':d,'namn':d,'titel':html.unescape(ti),'org':org,'sidor':15,'bara':'pok[eé]mon'}
    try:
        if 'products' in json.loads(H(f'https://{d}/products.json?limit=1')): return {**b,'typ':'shopify','url':f'https://{d}/products.json?limit=250&page={{sida}}'}
    except Exception: pass
    try:
        if isinstance(json.loads(H(f'https://{d}/wp-json/wc/store/v1/products?per_page=1')),list): return {**b,'typ':'woo','url':f'https://{d}/wp-json/wc/store/v1/products?per_page=100&page={{sida}}','sidor':30}
    except Exception: pass
    gzip.open('ut/x_'+re.sub(r'\W+','_',d)+'.html.gz','wt',encoding='utf-8').write(t)
    return {**b,'fel':'okänd plattform','lankar':sorted({a for a in re.findall(r'href="([^"#]{2,120})"',t) if re.search('pok|tcg|booster|samlarkort|kategori|collection',a,re.I)})[:25]}
def prova(b):
    if b.get('fel'): return b
    a={};s=time.time()
    try: v=vakt.skanna(b,andra=a if b['typ']!='html' else None,vila=1)
    except Exception as e:
        if b['typ']=='html':
            try: gzip.open('ut/f_'+b['id']+'.html.gz','wt',encoding='utf-8').write(H(b['url'].replace('{kol}',(b.get('kollektioner') or [''])[0]).replace('{sida}','1')))
            except Exception: pass
        return {**b,'fel':str(e)[:220]}
    fore={k:x['pris'] for k,x in v.items()}
    if b['typ']=='html':
        try: vakt.redda_priser(v,{},H,time.time(),vila=.6,lita=True)
        except Exception as e: b['prisfel']=str(e)[:100]
    l=[x for x in v.values() if x['lager'] is True]
    return {**b,'antal':len(v),'lager':len(l),'okant':sum(x['lager'] is None for x in v.values()),'sek':round(time.time()-s),'andra':len(a),'andralager':sum(x['lager'] for x in a.values()),'spel':sorted({x['spel'] for x in a.values()}),'prov':[[x['namn'][:70],fore[k],x['pris'],x['lager'],bool(x['bild']),x['url']] for k,x in v.items()][:60],'prov2':[[x['namn'][:60],x['pris'],x['spel']] for x in a.values() if x['lager']][:8]}
def wh():
    ut={}
    for n,u in {'sok':'https://www.webhallen.com/api/productdiscovery/search/pokemon%20booster?page=1&touchpoint=DESKTOP&totalProductCount=0','kat':'https://www.webhallen.com/api/productdiscovery/category/12776?page=1&touchpoint=DESKTOP&totalProductCount=0','prod':'https://www.webhallen.com/api/product/397280','gammal':'https://www.webhallen.com/api/search/product?query%5BsortBy%5D=sales&query%5BsearchString%5D=pokemon&query%5BminPrice%5D=0&query%5BmaxPrice%5D=999999&page=1','man':'https://www.webhallen.com/api/productdiscovery/manufacturer/7047?page=1&touchpoint=DESKTOP&totalProductCount=0'}.items():
        try: ut[n]=H(u)[:6000]
        except Exception as e: ut[n]='FEL '+str(e)
        time.sleep(1)
    return ut
with cf.ThreadPoolExecutor(30) as p:
    w=p.submit(wh);svar=list(p.map(lambda x:prova(auto(x)) if isinstance(x,str) else prova(x),U+B));json.dump({'svar':svar,'wh':w.result()},open('ut/prov.json','w'),ensure_ascii=False)
