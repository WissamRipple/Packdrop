import sys,json,os,re,html,time
sys.path.insert(0,'vakt');import vakt
from urllib.parse import urljoin,urlsplit,unquote
from concurrent.futures import ThreadPoolExecutor
os.makedirs('ut',exist_ok=True)
S={}
for b in json.load(open('vakt/butiker.json')):
    u=str(b.get('url',''))
    if u.startswith('http'):S.setdefault('https://'+urlsplit(u).netloc+'/',(b.get('namn') or b['id'],b.get('typ')))
M=re.compile(r'[A-Za-z0-9._+-]+@[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)*\.(?:se|com|nu|eu|net|store|shop|io|org)\b')
BORT=re.compile(r'sentry|wixpress|example|exempel|domain\.|email\.com|\.png|\.jpg|shopify|klarna|postnord|imy\.se|arn\.se|konsument|datainspektion|dinadress|namn@|mail@mail|din@',re.I)
def cf(s):
    def d(m):
        h=m.group(1);k=int(h[:2],16);return ' '+''.join(chr(int(h[i:i+2],16)^k) for i in range(2,len(h),2))+' '
    return re.sub(r'data-cfemail="([0-9a-f]+)"',d,s)
def f(x):
    bas,(n,typ)=x;c={};sidor=[bas]
    def ta(u):
        try:s=cf(vakt.hamta(u))
        except Exception:return ''
        for m in M.findall(html.unescape(unquote(s))):
            m=m.strip('.-').lower()
            if not BORT.search(m):c[m]=c.get(m,0)+1
        return s
    s=ta(bas)
    l=[]
    for h in re.findall(r'href="([^"#]+)"',s):
        v=urljoin(bas,html.unescape(h))
        if urlsplit(v).netloc==urlsplit(bas).netloc and re.search(r'kontakt|contact|om-oss|about|kundservice|kopvillkor|villkor|terms',v,re.I) and v not in l:l.append(v)
    l.sort(key=lambda v:(not re.search('kontakt|contact',v,re.I),len(v)))
    for v in (l[:3]+[bas+'policies/contact-information',bas+'policies/terms-of-service'] if typ=='shopify' else l[:4]):
        ta(v);time.sleep(.6)
    d='.'.join(urlsplit(bas).netloc.split('.')[-2:]);egen=[m for m in c if m.endswith('@'+d)]
    r=sorted(egen or c,key=lambda m:(not re.match('info|kontakt|hej|support|kundservice|kundtjanst|order|butik|hello|contact',m),-c[m]))
    return n,bas,bool(egen),r[:4]
with ThreadPoolExecutor(24) as p:R=list(p.map(f,S.items()))
json.dump(R,open('ut/r.json','w'),ensure_ascii=False)
