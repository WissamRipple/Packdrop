import sys,json,os,re,html
sys.path.insert(0,'vakt');import vakt
from urllib.parse import urljoin,urlsplit
from concurrent.futures import ThreadPoolExecutor
os.makedirs('ut',exist_ok=True)
B=json.load(open('vakt/butiker.json'));S={}
for b in B:
    u=str(b.get('url','')); 
    if u.startswith('http') and b.get('typ')!='flode':S.setdefault('https://'+urlsplit(u).netloc+'/',b.get('namn') or b['id'])
O=re.compile(r'affiliate|partnerprogram|ambassad|provision|referral|samarbet|bli partner|goaffpro|uppromote|refersion|adtraction|awin1?\.|tradedoubler|adrecord|addrevenue|partner-ads|collabs\.shopify|tradetracker',re.I)
def f(x):
    u,n=x
    try:s=vakt.hamta(u)
    except Exception as e:return n,u,'FEL '+str(e)[:40],[]
    l={(html.unescape(re.sub('<[^>]+>','',t)).strip()[:50],urljoin(u,h)[:110]) for h,t in re.findall(r'<a\b[^>]*href="([^"]+)"[^>]*>(.*?)</a>',s,re.S) if O.search(h+' '+re.sub('<[^>]+>','',t))}
    k=set(m.lower() for m in re.findall(r'goaffpro|uppromote|refersion|adtraction|awin1|dwin1|tradedoubler|adrecord|addrevenue|partner-ads|tradetracker|collabs\.shopify|socialsnowball',s,re.I))
    return n,u,','.join(sorted(k)),sorted(l)[:4]
with ThreadPoolExecutor(20) as p:R=list(p.map(f,S.items()))
json.dump(R,open('ut/r.json','w'),ensure_ascii=False)
