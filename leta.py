import json,re,sys,time,html,gzip,urllib.request,urllib.parse,concurrent.futures as cf
UA={'User-Agent':'PacktownBot/0.1 (lagerbevakning av samlarkort; kontakt: github.com/WissamRipple/Packdrop)','Accept-Language':'sv-SE,sv','Cookie':'localization=SE; cart_currency=SEK'}
def get(u,t=20,n=3_000_000):
    u=urllib.parse.quote(u,safe="%/:?=&#+,;@!$'()*~[]")
    with urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=t) as r: return r.status,r.geturl(),r.read(n).decode('utf-8','replace')
SID='''alphaspel.se arcadedreams.se www.billiglek.se cardland.se collectorspoint.se gameshop.se geekz.se gimmick.se www.leksaksborgen.se www.linneelektronik.com netgrade.se nordicpulls.se packdrop.se playoteket.com www.pokebutiken.se pokekort.se pokepow.com samlarverket.com randomnerd.se www.retrospelbutiken.se www.skapamer.se www.spelexperten.com www.spelochsant.se www.sweetnerds.se www.tcgcenter.se www.tvspelsborsen.se butiklyktan.se nerdbutiken.se spelbutiken.se geekbutiken.se kortlagret.se www.kortlagret.se kortboxen.se www.webhallen.com www.legendspel.se www.orionspel.se www.terratide.se terratide.se mindstagegames.se www.prisfyndet.se www.gamesmania.se www.fantasiaweb.se www.lekextra.se tcgsweden.se'''.split()
KATALOG='''https://boosterfynd.se/ https://boosterfynd.se/butiker https://boosterfynd.se/spel/one-piece https://boosterpack.se/ https://boosterpack.se/butiker https://tcgkort.se/ https://tcgkort.se/butiker https://pokejakt.se/ https://pokejakt.se/butiker https://pokejakt.se/utforska https://tcgkollen.se/pokemon/ https://tcgkollen.se/pokemon/booster-pack/ https://tcgkollen.se/guider/pokemon-prisjamforelse https://tcgkollen.se/guider/kopa-pokemonkort https://tcgkollen.se/butiker/stockholm/ https://tcgkollen.se/butiker/goteborg/ https://tcgkollen.se/butiker/malmo/ https://www.notimon.se/butiker https://www.notimon.se/set/delta-reign https://pokefinders.com/se https://restock.rarefinds.se/ https://kortcentralen.se/ https://kortcentralen.se/natbutiker'''.split()
RE=re.compile(r'pok[eé]?mon|tcg|samlarkort|kortspel|booster|one-?piece|magic|lorcana|trading',re.I)
def en(d):
    ut={'d':d,'sidor':[]}
    try: k,u,t=get('https://'+d+'/')
    except Exception as e: ut['fel']=str(e)[:90];return ut
    try: ut['robots']=get('https://'+d+'/robots.txt',10)[2][:1500]
    except Exception as e: ut['robots']=str(e)[:40]
    sidor={u:t};rot='{0.scheme}://{0.netloc}'.format(urllib.parse.urlsplit(u))
    l=[urllib.parse.urljoin(u,html.unescape(a)).split('#')[0] for a in re.findall(r'href=["\']([^"\'#]{2,200})["\']',t)]
    l=[x for x in dict.fromkeys(l) if x.startswith(rot) and RE.search(urllib.parse.unquote(x[len(rot):])) and not re.search(r'\.(css|js|png|jpg|webp|svg|ico|xml)|/blog|cart|login',x)]
    l.sort(key=lambda x:(not re.search(r'pok',x,re.I),len(x)));ut['lankar']=l[:40]
    for x in l[:5]:
        time.sleep(1)
        try: k,v,s=get(x);sidor[v]=s
        except Exception as e: ut['sidor'].append([x,str(e)[:60]])
    for i,(v,s) in enumerate(sidor.items()):
        f=re.sub(r'\W+','_',d)+f'_{i}.html.gz';gzip.open('ut/'+f,'wt',encoding='utf-8').write(s);ut['sidor'].append([v,f,len(s),len(re.findall(r'\d ?kr\b|:-|SEK',s))])
    return ut
def kat(u):
    try:
        k,v,t=get(u);d={x.lower() for x in re.findall(r'https?:(?:\\?/){2}(?:www\.)?([a-z0-9åäö.-]+\.(?:se|com|nu|store|shop|eu))',t,re.I)}
        gzip.open('ut/kat_'+re.sub(r'\W+','_',u[8:])+'.html.gz','wt',encoding='utf-8').write(t);return u,sorted(d)
    except Exception as e: return u,str(e)[:80]
with cf.ThreadPoolExecutor(24) as p:
    a=p.map(en,SID);b=p.map(kat,KATALOG);json.dump({'sid':list(a),'kat':list(b)},open('ut/sid.json','w'),ensure_ascii=False)
