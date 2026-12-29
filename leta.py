import json,os,re,html,time
from urllib.request import Request,urlopen
os.makedirs('ut',exist_ok=True);UA={'User-Agent':'PacktownBot/1.0 (+https://packtown.se)','Accept-Language':'sv'}
R={}
def h(u,n=None):
    try:
        with urlopen(Request(u,None,UA),timeout=40) as r:
            t=r.read().decode('utf-8','replace');R[u]=[r.status,r.url,len(t)];return t
    except Exception as e:
        R[u]=[str(e)[:120]];return ''
    finally:time.sleep(1)
def spara(n,t):open('ut/'+n,'w').write(t)
for n,b in(('leksak','https://leksaksaffaren.com'),('hobby','https://hobbyheroes.se'),('pokebox','https://pokeboxsverige.se')):
    spara(n+'-robots.txt',h(b+'/robots.txt'))
    spara(n+'-hem.html',h(b+'/'))
    p=h(b+'/products.json?limit=250')
    if p.startswith('{'):spara(n+'-products.json',p)
    s=h(b+'/sitemap.xml');spara(n+'-sitemap.xml',s[:400000])
    for i,u in enumerate([html.unescape(x) for x in re.findall(r'<loc>([^<]+)',s) if x.endswith('.xml') or '.xml?' in x or '.gz' not in x and 'sitemap' in x][:6]):spara(f'{n}-sm{i}.xml',h(u)[:3000000])
for u in('https://leksaksaffaren.com/pokemon','https://leksaksaffaren.com/search?q=pokemon','https://leksaksaffaren.com/sok?q=pokemon','https://hobbyheroes.se/collections/all','https://hobbyheroes.se/search?q=pokemon','https://pokeboxsverige.com/'):
    spara(re.sub(r'\W+','_',u)[8:60]+'.html',h(u))
json.dump(R,open('ut/r.json','w'),indent=1)
