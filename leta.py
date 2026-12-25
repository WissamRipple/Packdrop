import sys,re,json,time,urllib.request
sys.path.insert(0,'vakt')
import vakt
from bs4 import BeautifulSoup
out=[]
def p(*a): out.append(' '.join(str(x) for x in a))
def h(u):
    try:
        t=vakt.hamta(u); p('OK',u,len(t)); return t
    except Exception as e: p('FEL',u,getattr(e,'code',''),e); return ''
t=h('https://www.lekia.se/robots.txt'); p(t[:600])
t=h('https://www.lekia.se/leksaker/samlarkort'); open('ut/lista.html','w').write(t)
s=BeautifulSoup(t,'html.parser')
p(s.get_text(' ',strip=True)[:9000])
p('SID',sorted({a['href'] for a in s.find_all('a',href=True) if re.search(r'page|sida|samlarkort|pokemon',a['href'],re.I)}))
time.sleep(2)
for q in ('?page=2','?p=2'):
    open('ut/lista%s.html'%q[-3],'w').write(h('https://www.lekia.se/leksaker/samlarkort'+q)); time.sleep(2)
for i,u in enumerate(('pokemon-mega-02-elite-trainer-box','pokemon-mini-tin-scarlet-violet')):
    t=h('https://www.lekia.se/leksaker/samlarkort/'+u); open(f'ut/vara{i}.html','w').write(t); time.sleep(2)
    p(vakt.fakta(t) if t else ''); p(BeautifulSoup(t,'html.parser').get_text(' ',strip=True)[:2500])
t=h('https://www.lekia.se/varumarken/pokemon'); time.sleep(2)
t=h('https://www.lekia.se/butiker'); open('ut/butiker.html','w').write(t); p(BeautifulSoup(t,'html.parser').get_text(' ',strip=True)[:6000])
open('ut/svar.txt','w').write('\n'.join(out))
