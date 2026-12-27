import json,re,sys,time,collections,urllib.parse
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0,'vakt');import vakt,spel
from bs4 import BeautifulSoup
D={'S':[('acotcg.se','ACO TCG'),('cardpoint.se','Cardpoint'),('mdcards.se','MDcards'),('nerdbutiken.se','Nerdbutiken'),('gamedungeon.se','Game Dungeon'),('cardhubsweden.se','CardHub Sweden'),('greenscards.se','Greenscards'),('nackasportscards.se','Nacka Sports Cards'),('4cards.se','4 Cards'),('pokedax.se','Pokedax'),('hobbybutiken.com','Hobbybutiken'),('cardberry.se','Cardberry'),('cardfreaks.se','Card Freaks'),('elitecard.se','Elitecard'),('kortkojan.se','Kortkojan'),('kortborsen.se','Kortbörsen'),('hobbyprofessorn.se','Hobbyprofessorn'),('goodpulls.se','Good Pulls'),('cardcottage.se','Card Cottage'),('cardbulk.se','Cardbulk'),('cardcastle.se','Card Castle'),('collectix.se','Collectix'),('drakendavids.se','Drakendavids'),('gimmick.se','Gimmick')],
'W':[('rabtcg.se','RAB TCG'),('johtocards.se','Johtocards'),('korthajen.se','Korthajen'),('lekobusa.se','Lek och Busa'),('arkencollect.se','Arken Collect'),('kortstugan.se','Kortstugan'),('lekextra.se','Lekextra'),('www.candyplanet.se','Candy Planet'),('4nerds.se','4Nerds'),('www.3spel.se','3Spel'),('mindstage.se','Mindstage'),('geekz.se','Geekz'),('pokestasch.se','PokeStasch'),('cardvalleytcg.se','CardValley TCG'),('cardstalgia.se','CardStalgia')]}
HB='sweden|/om|kontakt|kassa|konto|login|blog|nyhet|guide|villkor'
H={'pokefeds.se':['/','/pokmon'],'pokekid.se':['/','/booster-packs','/boxar','/30th'],'finessetcg.se':['/','/pokemon'],'holovault.se':['/pokemonkort/','/pokemonkort/booster-packs/','/pokemonkort/booster-boxar/'],'www.leksaksborgen.se':['/sv/articles/169/samlarkort-och-tillbehor','/sv/articles/1045/pokemon'],'arcadedreams.se':['/shop/pokemon','/shop/tcg'],'spelbutiken.se':['/leksaker/spel/kortspel/'],'happycandy.se':['/samlarkort/','/samlarkort/pokemon/'],'lekochgott.se':['/','/varumarken/pokemon'],'geekbutiken.se':['/pokemon/'],'gaminghub.se':['/category/samlarkortspel','/category/pokemon'],'magicmick.se':['/','/magic-the-gathering/booster-boxes'],'www.kortlabbet.se':['/','/category/pokemon-engelska','/category/pokemon-japanska'],'holofever.se':['/'],'gameboard.se':['/'],'gamemaniacs.se':['/','/category/kortspel-2'],'www.hobbymaterial.se':['/v/pokemon'],'aaspel.se':['/','/kategori/tcg'],'korthamnen.se':['/','/one-piece/boosterboxar'],'buslabbet.se':['/pokemon/'],'cdon.se':['/leksaker/samlarkort/'],'hakotcg.se':['/'],'merlinsloot.se':['/butik/Pokemon-TCG-c191509099/'],'elliecollectables.se':['/'],'kortkammaren.se':['/'],'glitched.se':['/'],'kortboxen.se':['/'],'cardvilo.se':['/'],'lootboxen.se':['/'],'www.spelexperten.com':['/sallskapsspel/pokemon/','/leksaker/samlarkort-2/'],'gameshop.se':['/produkt-kategori/kortspel/','/attribute/brand/pokemon/'],'spelkortsbutiken.se':['/'],'jimsgames.se':['/'],'japanspelshop.se':['/'],'hobbytoys.se':['/'],'www.kjell.com':['/se/sok?query=pokemon'],'www.dollarstore.se':['/sok?q=pokemon','/search?q=pokemon'],'abcleksaker.se':['/sv/articles/839/kortspel'],'boardgamer.se':['/tcg/'],'lekliv.se':['/'],'www.coop.se':['/handla/sok/?q=pokemon'],'www.jollyroom.se':['/sok?q=pokemon'],'www.clasohlson.com':['/se/search?text=pokemon'],'www.lekextra.se':['/produkt-kategori/pokemon/']}
def forsok(typ,dom,namn):
    b=dict(id='x',namn=namn,typ=typ,plats='Webblagret',stader=[],nat=True,hem=f'https://{dom}/',annons='',bara='pok[eé]mon',sidor=25,url=f'https://{dom}/products.json?limit=250&page={{sida}}' if typ=='shopify' else f'https://{dom}/wp-json/wc/store/v1/products?per_page=100&page={{sida}}')
    r={'d':dom,'namn':namn,'typ':typ}
    try:
        a={};v=vakt.skanna(b,vila=.6,andra=a);l=vakt.i_lager(b,v);la=vakt.i_lager(b,a)
        r.update(varor=len(v),lager=len(l),andra=dict(collections.Counter(x['spel'] for x in la)),ex=[x['namn'][:60]+' '+x['pris'] for x in l[:12]],exa=[x['spel']+': '+x['namn'][:50]+' '+x['pris'] for x in la[:8]],slut=[x['namn'][:50] for x in v.values() if not x['lager']][:5])
        fel=[];ratt=0
        for x in (l+la)[:14]:
            try:kr,finns=vakt.fakta(vakt.hamta(x['url']))
            except Exception as e:fel.append(str(e)[:50]);continue
            if kr and abs(kr-x['kr'])>=1 or finns is False: fel.append([x['namn'][:40],x['pris'],kr,finns,x['url']])
            elif kr: ratt+=1
            time.sleep(.6)
        r.update(ratt=ratt,fel=fel)
    except Exception as e: r['stopp']=str(e)[:200]
    try:
        t=re.sub(r'\s+',' ',BeautifulSoup(re.sub(r'(?is)<(script|style).*?</\1>','',vakt.hamta(f'https://{dom}/')),'html.parser').get_text(' '));r['adr']=[t[max(0,m.start()-70):m.end()+30] for m in re.finditer(r'\b\d{3} ?\d{2}\s+[A-ZÅÄÖ][a-zåäö]+|[Ff]ysisk butik|[Bb]esök (?:vår|oss)|[Hh]ämta i ',t)][:4]
    except Exception:pass
    return r
def html(dom,sidor):
    ut=[]
    for s in sidor:
        u='https://'+dom+s
        try:h=vakt.hamta(u)
        except Exception as e:ut.append([s,str(e)[:90]]);continue
        S=BeautifulSoup(h,'html.parser');ln=collections.Counter()
        for a in S.find_all('a',href=True):
            p=urllib.parse.urlsplit(urllib.parse.urljoin(u,a['href']))
            if p.netloc.removeprefix('www.')==dom.removeprefix('www.') and p.path.count('/')>=1: ln[p.path]+=1
        gr=collections.defaultdict(set)
        for p in ln: gr[p.rstrip('/').rsplit('/',1)[0]].add(p)
        bast=(0,'',{})
        for g,ps in gr.items():
            lank='^'+re.escape(g).replace('\\-','-')+'/[^/]+/?$'
            try:v=vakt.varor_html(h,dict(typ='html',url=u,lank=lank))
            except Exception:continue
            n=sum(1 for x in v.values() if x['pris'])
            if n>bast[0]:bast=(n,lank,v)
        v=bast[2];kat=sorted({p for p in ln if re.search(r'pok|tcg|samlarkort|kortspel|booster|one-?piece|magic|lorcana|yu-?gi|riftbound|digimon|star-wars|gundam|elite|display|trading',p,re.I) and not re.search(bast[1] or '^$',p)})[:30]
        ut.append([s,len(h),(S.title.get_text() if S.title else '').strip()[:60],bast[1],bast[0],dict(collections.Counter(str(x['lager']) for x in v.values())),[f"{x['namn'][:55]} | {x['pris']} | {x['lager']}" for x in list(v.values())[:7]],kat]);time.sleep(.8)
    try:rob=[l for l in vakt.hamta('https://'+dom+'/robots.txt').splitlines() if re.match(r'(?i)disallow|user-agent: \*',l)][:14]
    except Exception as e:rob=str(e)[:60]
    return {'d':dom,'robots':rob,'sidor':ut}
with ThreadPoolExecutor(30) as p:
    f=[p.submit(forsok,'shopify',*x) for x in D['S']]+[p.submit(forsok,'woo',*x) for x in D['W']];g=[p.submit(html,k,v) for k,v in H.items()]
    json.dump([x.result() for x in f],open('ut/prov.json','w'),ensure_ascii=False,indent=0);json.dump([x.result() for x in g],open('ut/html.json','w'),ensure_ascii=False,indent=0)
