# Alla .se- och .nu-adresser är offentliga (zonedata.iis.se, CC BY). Plockar ut dem som låter som en kortbutik och tittar en gång på varje förstasida.
import subprocess,re,json,sys,time,collections
from concurrent.futures import ThreadPoolExecutor
import urllib.request,ssl
def spara(n,t): open('ut/'+n,'w',encoding='utf-8').write(t)
logg=[]
def zon(z):
    r=subprocess.run(f'dig @zonedata.iis.se {z}. AXFR +onesoa +noall +answer +time=60 +retry=1',shell=True,capture_output=True,text=True,timeout=240)
    s={l.split()[0].rstrip('.').lower() for l in r.stdout.splitlines() if '\tNS\t' in l or ' NS ' in l};logg.append(f'{z}: {len(s)} adresser {r.stderr[:200]} {r.stdout[:200] if len(s)<10 else ""}');return {x for x in s if x.count('.')==1}
alla=set()
for z in('se','nu')*3:
    if any(x.endswith('.'+z) for x in alla): continue
    time.sleep(2)
    try: alla|=zon(z)
    except Exception as e: logg.append(f'{z}: {e}')
spara('logg.txt','\n'.join(logg))
JA=re.compile(r'kort(?!et|a|nas|fil|tid|dist|hus$)|card(?!io|in|an|el|ell|ig|iff|on)|vault|collect|samla|pull|(?<!back)pack(?!a|ning|et|ar|hus)|pokes|nerd|n[oö]rd(?!i|b[oy]|en$|an|v|s|m|e)|xn--nrd|geek|otaku|manga|anime|comic|serie(?!l)|spel(?!man|et$)|game|gaming|lek(?!s?tion|ar|and|amen|tor|sand|eber|mans|eryd|plats|park|terap)|toy(?!ota)|hobby|figur|tcg|poke|booster|mtg|magic|duel|arena|goblin|dragon|drake|wizard|quest|guild|dice|t[aä]rning|br[aä]de|fantas|scifi|retro|presenta?ff|present|kiosk|godis|candy|sweets?|japan|tokyo|kawaii|loot|treasure|skatt(?!e)|rare|mint(?!a)|holo|shiny|psa|slab|grade|charm|dex(?!c)|ball(?!et|ong|on)|trainer|evolution|gym(?=card|leader|shop)')
NEJ=re.compile(r'visitkort|kreditkort|gratulation|kortedala|k[oö]rkort|vykort|julkort|creditcard|giftcard|greeting|businesscard|presentkort|postcard|backpack|sixpack|flashcard|football|fotboll|handball|handboll|baseball|basketball|volleyball|floorball|innebandy|paintball|golf|casino|bingo|betting|odds|slot|poker|lotto|fyrverkeri|retrofit|fastighet|bygg|konsult|bilar|motor|entrepr|advokat|hotell|camping|dansk|tennis|padel|gymnas|skola|forskola|kyrka|matta|kok$')
redan=set(open('redan.txt').read().split())
k=sorted(x for x in alla if JA.search(x.rsplit('.',1)[0]) and not NEJ.search(x) and x not in redan);spara('kandidater.txt','\n'.join(k));logg.append(f'{len(alla)} adresser, {len(k)} nya att titta på')
spara('logg.txt','\n'.join(logg))
import random;random.seed(1);random.shuffle(k)
ctx=ssl.create_default_context();BOT='PacktownBot/0.1 (lagerbevakning av samlarkort; kontakt: github.com/WissamRipple/Packdrop)'
def titta(d):
    for u in(f'https://{d}/',f'https://www.{d}/'):
        try:
            q=urllib.request.Request(u,headers={'User-Agent':BOT,'Accept-Language':'sv-SE,sv','Accept':'text/html'})
            with urllib.request.urlopen(q,timeout=6,context=ctx) as s:h=s.read(400000).decode('utf-8','replace');slut=s.geturl()
        except urllib.error.HTTPError as e: return {'d':d,'fel':e.code} if e.code in(401,403,429,503) else None
        except Exception: continue
        l=h.lower();t=(re.findall(r'<title[^>]*>([^<]{0,120})',h,re.I) or [''])[0].strip()
        p=len(re.findall(r'pok[eé&][^<>]{0,8}mon|pok[eé]mon|pok&eacute;mon',l));a=len(re.findall(r'one piece|lorcana|yu-gi-oh|magic: ?the gathering|riftbound|booster',l))
        plats='shopify' if 'cdn.shopify' in l or 'shopify' in l[:200000] else 'woo' if 'woocommerce' in l else 'wix' if 'wixstatic' in l else 'quickbutik' if 'quickbutik' in l else 'abicart' if 'abicart' in l or 'textalk' in l else 'starweb' if 'starweb' in l else 'squarespace' if 'squarespace' in l else 'wiki' if 'wikinggruppen' in l else 'prestashop' if 'prestashop' in l else 'nyehandel' if 'nyehandel' in l else 'ecwid' if 'ecwid' in l else 'webnode' if 'webnode' in l else 'lovable' if 'lovable' in l else ''
        kund=len(re.findall(r'varukorg|kundvagn|add to cart|lägg i|köp nu|\d kr\b|sek\b',l))
        return {'d':d,'u':slut,'t':t,'p':p,'a':a,'s':plats,'k':kund,'n':len(h)}
    return None
t0=time.time();ut=[]
with ThreadPoolExecutor(260) as p:
    for r in p.map(titta,k):
        if r: ut.append(r)
        if time.time()-t0>720: logg.append('tiden tog slut');break
    p.shutdown(wait=False,cancel_futures=True)
bra=[r for r in ut if r.get('p') or r.get('a',0)>1]
spara('traffar.json',json.dumps(bra,ensure_ascii=False,indent=0));logg.append(f'{len(ut)} svarade, {len(bra)} nämner kort eller sa nej, {time.time()-t0:.0f} s');spara('logg.txt','\n'.join(logg))

# ---- Prova att läsa lagret hos varje fynd ----
sys.path.insert(0,'vakt');import vakt
kanda=open('vakt/butiker.json').read()
def info(d):
    r={'d':d}
    try:
        m=json.loads(vakt.hamta(f'https://{d}/meta.json'));r.update(land=m.get('country'),val=m.get('currency'),stad=m.get('city'),namn=m.get('name'),antal=m.get('published_products_count'),typ='shopify')
    except Exception as e: r['meta']=str(e)[:60]
    b=dict(id='x',namn=r.get('namn') or d,plats='Webblagret',stader=[],nat=True,hem=f'https://{d}/',annons='',bara='pok[eé]mon')
    for t,u in(('shopify',f'https://{d}/products.json?limit=250&page={{sida}}'),('woo',f'https://{d}/wp-json/wc/store/v1/products?per_page=100&page={{sida}}')):
        if r.get('typ') and r['typ']!=t: continue
        try:
            andra={};v=vakt.skanna({**b,'typ':t,'url':u,'sidor':15},vila=.5,andra=andra);l=[x for x in v.values() if x['lager']]
            r.update(typ=t,varor=len(v),lager=len(l),andra=sum(1 for x in andra.values() if x['lager']),ex=[x['namn'][:50]+' '+x['pris'] for x in l[:4]]);return r
        except Exception as e: r[t]=str(e)[:110]
    try:
        h=vakt.hamta(f'https://{d}/');r['lankar']=sorted({x for x in re.findall(r'href="([^"#?]{3,120})"',h) if re.search(r'pok|tcg|samlarkort|booster|kortspel|elite',x,re.I)})[:14];r['txt']=len(h)
    except Exception as e:r['hem']=str(e)[:80]
    return r
gamla=[];redanprov=json.load(open('prov1.json'));lista={}
for x in gamla+bra:
    if x.get('fel') or x.get('p',0)+x.get('a',0)<2: continue
    u=re.sub(r'^https?://(www\.)?','',x['u']).split('/')[0]
    if u in kanda or any(y['d']==u for y in redanprov) or 'energybooster' in u or 'tradera' in u or (x.get('p',0)==0 and re.search('boost',u) and 'valvet' not in u and u!='boosters.se'): continue
    lista[u]=x
lista=sorted(lista,key=lambda u:-(lista[u].get('p',0)*2+lista[u].get('a',0)))[:420]
logg.append(f'{len(lista)} provas');spara('logg.txt','\n'.join(logg));prov=[]
with ThreadPoolExecutor(40) as p:
    fut=[p.submit(info,u) for u in lista];t1=time.time()
    for f in fut:
        try: prov.append(f.result(timeout=max(1,260-(time.time()-t1))))
        except Exception as e: pass
    spara('prov.json',json.dumps(prov,ensure_ascii=False,indent=0));logg.append(f'{len(prov)} provade, {time.time()-t0:.0f} s');spara('logg.txt','\n'.join(logg))
    import os;os._exit(0)
