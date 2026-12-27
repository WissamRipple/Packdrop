import json,re,os,ssl,time,html
from urllib.request import Request,urlopen
from urllib.parse import urljoin,urlparse,quote
from concurrent.futures import ThreadPoolExecutor
os.makedirs('ut',exist_ok=True)
UA={'User-Agent':'Mozilla/5.0 (compatible; PacktownBot; +https://packtown.se)','Accept-Language':'sv,en;q=0.8'}
def hamta(u,t=12,mx=900000):
    try:
        with urlopen(Request(u,headers=UA),timeout=t) as r:return r.geturl(),r.read(mx).decode('utf-8','replace')
    except Exception as e:return None,str(e)[:80]
ren=lambda s:re.sub(r'\s+',' ',html.unescape(re.sub(r'<[^>]+>',' ',re.sub(r'(?s)<(script|style)\b.*?</\1>',' ',s))))
ORD=re.compile(r'(?i)\b(?!automatisk|automatic|automati|automatch|automatt)(\w*automat(?:en|er|erna|ens)?|\w*vending\w*|obemannad\w*)\b')
KORT=re.compile(r'(?i)pok[eé]mon|booster|samlarkort|\btcg\b|one piece|magic')
def kolla(d):
    ut={'d':d,'t':[]}
    for rot in('https://'+d,'https://www.'+d):
        u,s=hamta(rot)
        if u:break
    if not u:return None
    txt=ren(s);ut['titel']=ren((re.search(r'(?is)<title[^>]*>(.*?)</title>',s)or[0,''])[1])[:90];ut['kort']=bool(KORT.search(txt))
    def tr(u,txt):
        for m in list(ORD.finditer(txt))[:6]:ut['t'].append([u,txt[max(0,m.start()-110):m.end()+130]])
    tr(u,txt)
    L={urljoin(u,html.unescape(h)) for h,i in re.findall(r'(?is)<a\b[^>]*href=["\']([^"\']+)["\'][^>]*>(.*?)</a>',s) if re.search(r'(?i)automat(?!isk)|vending|hitta.?(oss|till)|v[aå]ra.?(platser|butiker)|om-?oss|about|obemannad',h+' '+ren(i))}
    if ut['kort'] or ut['t']:
        for x in sorted(x for x in L if urlparse(x).netloc.endswith(d.split('/')[0]))[:4]:
            a,b=hamta(x)
            if a:tr(a,ren(b))
        a,b=hamta('https://'+urlparse(u).netloc+'/sitemap.xml')
        if a:
            under=re.findall(r'<loc>\s*([^<\s]+)',b)
            for q in[x for x in under if re.search(r'(?i)page|sida|blog|post',x) and '.xml' in x][:3]:
                a2,b2=hamta(html.unescape(q));under+=re.findall(r'<loc>\s*([^<\s]+)',b2) if a2 else[]
            for x in[x for x in under if re.search(r'(?i)automat(?!isk|ic|ion)|vending|obemannad',x)][:5]:ut['t'].append([x,'SIDKARTA'])
    return ut
kanda=json.load(open('doman.json'))
A='poke pokemon pokemonkort kort pack packs booster boosters tcg card cards samlarkort loot rip mystery pull holo slab trainer'.split()
Z='automat automaten automater vending vend maten omaten omat boxen box station maskin maskinen machine 24 247 spot drop'.split()
gissa=[a+z+'.se' for a in A for z in Z]+[a+'-'+z+'.se' for a in A for z in('automat','automaten','vending','box')]+[a+z+'.'+t for a in A for z in('automat','automaten','vending','omaten')for t in('com','nu')]
alla=list(dict.fromkeys(kanda+gissa));t0=time.time()
with ThreadPoolExecutor(48) as p:R=[x for x in p.map(kolla,alla) if x]
json.dump([x for x in R if x['t'] or x['d'] in gissa],open('ut/automat.json','w'),ensure_ascii=False,indent=0)
crt={}
for q in('%kortautomat%','%pokeautomat%','%pokemonautomat%','%packautomat%','%boosterautomat%','%tcgautomat%','%lootbox%.se','%pokevend%','%cardvend%','%tcgvend%','%packvend%','%ripbox%','%pokebox%.se','%tcgbox%.se','%vending%.se','%automaten.se','%varuautomat%'):
    a,b=hamta('https://crt.sh/?output=json&q='+quote(q),60,6000000)
    try:crt[q]=sorted({n for x in json.loads(b) for n in x['name_value'].split('\n')})[:400]
    except Exception:crt[q]=b[:100]
    time.sleep(2)
json.dump(crt,open('ut/crt.json','w'),ensure_ascii=False,indent=0)
print(len(alla),len(R),round(time.time()-t0))
