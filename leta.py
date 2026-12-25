import sys,re,json,time
sys.path.insert(0,'vakt')
import vakt
from bs4 import BeautifulSoup
out=[]
def p(*a): out.append(' '.join(str(x) for x in a))
def h(u,f=''):
    try:
        t=vakt.hamta(u); p('OK',u,len(t))
    except Exception as e: p('FEL',u,e); t=''
    if f: open('ut/'+f,'w').write(t)
    time.sleep(1.5); return t
for i,u in enumerate(('https://www.lekia.se/varumarken/pokemon','https://www.lekia.se/leksaker/samlarkort')):
    b={"id":"lekia","typ":"html","url":u,"lank":r"^/leksaker/samlarkort/[^/?#]+$"}
    t=h(u,f'lista{i}.html'); p(BeautifulSoup(t,'html.parser').get_text(' ',strip=True)[1200:7000] if i==0 else '')
    for k,v in vakt.varor_html(t,b).items(): p(k,json.dumps(v,ensure_ascii=False))
for i,u in enumerate(('pokemon-deck-world-championships','pokemon-destined-rivals-4-pocket-portfolio')):
    t=h('https://www.lekia.se/leksaker/samlarkort/'+u,f'vara{i}.html'); p(vakt.fakta(t) if t else ''); p(BeautifulSoup(t,'html.parser').get_text(' ',strip=True)[1200:3500])
t=open('ut/vara0.html').read()
for u in sorted(set(re.findall(r'<script[^>]*src="([^"]+\.js)',t))):
    j=h('https://www.lekia.se'+u) if u.startswith('/') else ''
    for m in list(re.finditer(r'selectedStore|storeStock|StoresStock|inventories',j))[:6]: p('  JS',j[max(0,m.start()-200):m.end()+300].replace('\n',' '))
for u in ('https://kandyz.se/sitemap.xml','https://kandyz.se/?s=pokemon','https://kandyz.se/?s=samlarkort'):
    t=h(u); p(BeautifulSoup(t,'html.parser').get_text(' ',strip=True)[:1800])
open('ut/svar.txt','w').write('\n'.join(out))
