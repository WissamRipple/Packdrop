import sys,json,re,time,urllib.parse
sys.path.insert(0,'vakt')
from vakt import hamta
from bs4 import BeautifulSoup
def spara(n,t): open('ut/'+n,'w',encoding='utf-8').write(t)
def text(h):
    s=BeautifulSoup(h,'html.parser')
    for x in s(['script','style','noscript']): x.decompose()
    return re.sub(r'\s+',' ',s.get_text(' '))
wh={}
for i in (2,5,9,11,14,15,19,27,31,32,33,34):
    try:
        h=hamta(f'https://www.webhallen.com/se/store/{i}');s=BeautifulSoup(h,'html.parser')
        wh[i]={'titel':s.title.get_text() if s.title else '','meta':[m.get('content','')[:400] for m in s.find_all('meta') if (m.get('name') or m.get('property') or '') in('description','og:title','og:description','og:url')],'kan':[l.get('href') for l in s.find_all('link',rel='canonical')],'ld':[x.get_text()[:900] for x in s.find_all('script',type='application/ld+json')],'adr':[h[max(0,m.start()-120):m.end()+120] for m in re.finditer(r'\b\d{3} ?\d{2}\s+[A-ZÅÄÖ][A-Za-zåäöÅÄÖ]+|"address"|"city"|"latitude"',h)][:6]}
    except Exception as e: wh[i]=str(e)[:200]
    time.sleep(.5)
for u in ['https://www.webhallen.com/api/store/2','https://www.webhallen.com/api/store/15','https://www.webhallen.com/api/stores/2','https://www.webhallen.com/api/store/all','https://www.webhallen.com/api/content/stores','https://www.webhallen.com/api/config','https://www.webhallen.com/api/bootstrap','https://www.webhallen.com/api/block/5-stores']:
    try: h=hamta(u);wh[u]=h[:6000] if h.strip()[:1] in '[{' else 'HTML '+str(len(h))
    except Exception as e: wh[u]='FEL '+str(e)[:200]
    time.sleep(.4)
spara('wh.json',json.dumps(wh,ensure_ascii=False,indent=1))
ut={}
h=hamta('https://www.lekiababyagavleborg.se/pages/butiker');lk=sorted({urllib.parse.urljoin('https://www.lekiababyagavleborg.se/',a['href'].strip()) for a in BeautifulSoup(h,'html.parser').find_all('a',href=True) if '/pages/' in a['href']})
for u in lk+['https://dynastyvault.se/contact','https://alaragames.se/pages/contact-us']:
    try:t=text(hamta(u));ut[u]=[t[max(0,m.start()-140):m.end()+120] for m in re.finditer(r'\b\d{3} ?\d{2}\s+[A-ZÅÄÖ][a-zåäö]+|[A-ZÅÄÖ][a-zåäö]+(?:gatan|vägen|torget|gränd)\s+\d+',t)][:4]
    except Exception as e: ut[u]=str(e)[:200]
    time.sleep(.4)
spara('adr2.json',json.dumps(ut,ensure_ascii=False,indent=1))
