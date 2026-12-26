import json,re,sys,time,html,gzip,urllib.request,urllib.parse,concurrent.futures as cf
sys.path.insert(0,'vakt');import vakt
H=vakt.hamta
def spar(n,t): gzip.open('ut/'+n+'.html.gz','wt',encoding='utf-8').write(t)
TXT=lambda t:re.sub(r'\s+',' ',re.sub(r'<[^>]+>',' ',re.sub(r'<(script|style)[\s\S]*?</\1>','',html.unescape(t))))
SV='artstcg.se beamcardshop.com cardclub.se pokeboxsverige.com truebinder.se ttvault.se tinymisters.com cardcave.se swetcg.se gamedungeon.se tcgmarket.se theswedishfish.se frogmedvanner.se pokekort.se packdrop.se nordicpulls.se sweetnerds.se www.cardland.se www.skapamer.se www.linneelektronik.com dynastyvault.se racardshop.com terratide.se alphaspel.se netgrade.se butiklyktan.se'.split()
def vem(d):
    ut=[]
    for p in ('/policies/legal-notice','/policies/contact-information','/policies/terms-of-service','/pages/om-oss','/pages/kontakt','/pages/contact','/om-oss','/kontakt','/kopvillkor','/villkor','/foretagsinformation','/info/om-oss','/om-oss/','/kontakt/','/kopvillkor/','/sv/pages/om-oss','/kundservice','/'):
        try: t=TXT(H('https://'+d+p))
        except Exception: continue
        for m in re.finditer(r'org(?:anisations)?\.? ?-?(?:nr|nummer)|\bVAT\b|SE\d{10}01|enskild firma|\b\d{3} ?\d{2} [A-ZÅÄÖ][a-zåäö]+|Sverige|Sweden|Danmark|Denmark|Norge',t):
            ut.append(t[max(0,m.start()-50):m.end()+60])
            if len(ut)>5: break
        if len(ut)>5: break
        time.sleep(.5)
    return d,ut[:6]
SIDOR={'dyn0':'https://dynastyvault.se/engelska-pokemonkort','dyn1':'https://dynastyvault.se/japanska-booster-boxar','dyn2':'https://dynastyvault.se/japanska-losa-booster','ra0':'https://racardshop.com/','ra1':'https://racardshop.com/pokemon','net0':'https://netgrade.se/','net1':'https://netgrade.se/kategori/pokemon','net2':'https://netgrade.se/shop','lyk0':'https://butiklyktan.se/butik','lyk1':'https://butiklyktan.se/butik?q=pokemon','lyk2':'https://butiklyktan.se/butik?kategori=pokemon','spe1':'https://www.spelexperten.com/sallskapsspel/pokemon/','spe2':'https://www.spelexperten.com/sallskapsspel/pokemon/pokemon-tcg/','sos1':'https://www.spelochsant.se/kategori/kortspel/pokemon-kort','csm':'https://www.csmegastore.se/search?q=pokemon','csm2':'https://csmegastore.se/','cgp':'https://cgpremium.se/','legend':'https://legend.se/','ginza':'https://www.ginza.se/sok/?q=pokemon%20booster','ginza0':'https://www.ginza.se/','jolly':'https://www.jollyroom.se/sok?text=pokemon%20booster','cool':'https://www.coolstuff.se/search?q=pokemon%20booster','party':'https://www.partykungen.se/search?q=pokemon%20booster','play':'https://playoteket.com/80-pokemon','playe':'https://playoteket.com/25-kortspel?q=Tillg%C3%A4nglighet-I+lager','coop':'https://www.coop.se/handla/sok/?q=pokemon%20booster','rusta':'https://www.rusta.com/sv-se/search?q=pokemon','ur':'https://www.power.se/search/?q=pokemon%20booster','mm':'https://www.mediamarkt.se/sv/search.html?query=pokemon%20booster','kj':'https://www.kjell.com/se/sok?query=pokemon','komp':'https://www.komplett.se/search?q=pokemon%20booster','inet':'https://www.inet.se/hitta?q=pokemon','smyths':'https://www.lekextra.se/?s=pokemon&post_type=product','lekx':'https://lekextra.se/wp-json/wc/store/v1/products?search=pokemon&per_page=20','leksaker':'https://leksaker.se/wp-json/wc/store/v1/products?search=pokemon&per_page=30','gshop':'https://gameshop.se/attribute/brand/pokemon/','arc':'https://arcadedreams.se/shop/tcg','arcs':'https://arcadedreams.se/sitemap.xml','rand':'https://www.randomnerd.se/ovriga-tcgs/one-piece','tcgb':'https://tcgbutik.se/pokemon/','sver':'https://samlarverket.com/booster-packs','bfb':'https://boosterfynd.se/butiker','tkb':'https://tcgkort.se/butiker','tkollen':'https://tcgkollen.se/om','pjb':'https://pokejakt.se/butiker','tkp':'https://tcgkollen.se/pokemon/','tkb2':'https://tcgkollen.se/guider/billiga-pokemonkort'}
def sida(x):
    n,u=x
    try: t=H(u)
    except Exception as e: return n,u,'FEL '+str(e)[:80]
    spar(n,t);return n,u,len(t)
def wh():
    ut=[]
    for q in ('pokemon booster','pokemon','one piece card game','magic the gathering booster','lorcana'):
        for p in range(1,30):
            try: j=json.loads(H('https://www.webhallen.com/api/productdiscovery/search/'+urllib.parse.quote(q)+f'?page={p}&touchpoint=DESKTOP&totalProductCount=0'))
            except Exception as e: ut.append([q,p,str(e)[:80]]);break
            if p==1: ut.append([q,{k:(v if not isinstance(v,(list,dict)) else len(v)) for k,v in j.items()}])
            if not j.get('products'): ut.append([q,'slut',p]);break
            for x in j['products']: ut.append([q,x['id'],x['name'],x['categoryTree'],x['price'] and x['price']['price'],x['regularPrice'] and x['regularPrice']['price'],{k:v for k,v in (x['stock'] or {}).items() if k!='webStock'} if isinstance(x.get('stock'),dict) else {},x.get('release'),x.get('image') or x.get('thumbnail')])
            time.sleep(1)
            if q!='pokemon booster' and p>2: break
    try: ut.append(['butiker',H('https://www.webhallen.com/api/store')[:20000]])
    except Exception as e: ut.append(['butiker',str(e)])
    return ut
with cf.ThreadPoolExecutor(20) as p:
    w=p.submit(wh);v=p.map(vem,SV);s=p.map(sida,SIDOR.items());json.dump({'vem':dict(v),'sidor':list(s),'wh':w.result()},open('ut/tva.json','w'),ensure_ascii=False)
