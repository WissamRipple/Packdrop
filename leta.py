import json,re,sys,time,urllib.parse
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0,'vakt')
import vakt
from bs4 import BeautifulSoup
B={}
for x in json.load(open('vakt/butiker.json'))+json.load(open('vakt/spelbutiker.json')):
    if x.get('namn') and x.get('typ') not in('webhallenhus','lekiahus','sfhus'): B.setdefault(x['namn'],x.get('hem') or x.get('url'))
VAD=re.compile(r'frakt|leverans|shipping|delivery|villkor|terms|kundservice|kundtj|faq|fragor|frågor|vanliga|betaln|kop-?info|köp-?info|sa-handlar|information|policy',re.I)
BAST=re.compile(r'frakt|shipping|leverans|delivery',re.I)
ORD=re.compile(r'frakt|leverans|porto\b|postnord|instabox|budbee|dhl|schenker|ombud|brev|shipping|early ?bird|airmee|hemleverans',re.I)
KR=re.compile(r'\d[\d\s.,]*\s*(?:kr|sek|:-)|(?:kr|sek)\s*\d+',re.I)
def text(h):
    s=BeautifulSoup(h,'html.parser')
    for t in s(['script','style','noscript','svg']):t.decompose()
    return re.sub(r'[ \t\xa0]+',' ',s.get_text('\n',strip=True))
def bitar(t,tak=1800):
    L=[l.strip() for l in t.split('\n') if l.strip()];ta=set()
    for i,l in enumerate(L):
        om=' '.join(L[max(0,i-3):i+4])
        if re.search(r'frakt|porto|shipping',l,re.I) and len(l)<1500 or (ORD.search(l) or KR.search(l)) and ORD.search(om) and KR.search(om) and len(l)<1500:
            ta.update(range(max(0,i-1),min(len(L),i+2)))
    return ' ¦ '.join(L[i] for i in sorted(ta))[:tak]
KVAR=json.load(open('kvar.json'))
SH=set()
for x in json.load(open('vakt/butiker.json'))+json.load(open('vakt/spelbutiker.json')):
    if x.get('typ')=='shopify':SH.add(x.get('namn'))
import threading;LAS=threading.Lock();T=[0]
def lugnt(u):
    for n in range(3):
        with LAS:
            time.sleep(max(0,T[0]+2.2-time.time()));T[0]=time.time()
            try:return vakt.hamta(u)
            except Exception as e:
                if '429' not in str(e) or n==2:raise
                time.sleep(25)
def butik(a):
    namn,hem=a;p=urllib.parse.urlsplit(hem);rot=f'{p.scheme}://{p.netloc}';ut={'hem':rot,'sidor':{}}
    try:h=lugnt(rot+'/')
    except Exception as e:
        try:h=lugnt(hem)
        except Exception as e:ut['fel']=str(e)[:80];return namn,ut
    ut['shopify']='cdn.shopify' in h;s=BeautifulSoup(h,'html.parser');K={}
    b=bitar(text(h),700)
    if b:ut['sidor']['/']=b
    for x in s.find_all('a',href=True):
        u=urllib.parse.urljoin(rot+'/',x['href']).split('#')[0]
        if urllib.parse.urlsplit(u).netloc!=p.netloc:continue
        t=x.get_text(' ',strip=True)+' '+urllib.parse.unquote(urllib.parse.urlsplit(u).path)
        if VAD.search(t) and not re.search(r'/products?/|privacy|integritet|refund|cookie',u,re.I):K.setdefault(u,(0 if BAST.search(t) else 1,len(K)))
    if ut['shopify']:K.setdefault(rot+'/policies/shipping-policy',(0,-1))
    for u in sorted(K,key=K.get)[:5]:
        try:b=bitar(text(lugnt(u)))
        except Exception as e:continue
        if b:ut['sidor'][u[len(rot):]]=b
    return namn,ut
T0=time.time()
ut={}
for a in B.items():
    if a[0] in KVAR and time.time()-T0<1290:
        n,x=butik(a);ut[n]=x
json.dump(ut,open('ut/frakt.json','w'),ensure_ascii=False,indent=1);print(len(ut),sum(1 for x in ut.values() if x['sidor']),file=sys.stderr)
