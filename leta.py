import json,os,re,html,time
from urllib.request import Request,urlopen
os.makedirs('ut',exist_ok=True);UA={'User-Agent':'PacktownBot/1.0 (+https://packtown.se)','Accept-Language':'sv'}
R={}
def h(u):
    try:
        with urlopen(Request(u,None,UA),timeout=40) as r:return [r.status,r.url,r.read().decode('utf-8','replace')]
    except Exception as e:return [str(e)[:100],u,'']
    finally:time.sleep(.6)
for u in('https://addrevenue.io/sv','https://addrevenue.io/favicon.ico','https://addrevenue.io/sv/privacy-policy','https://addrevenue.io/sv/privacy','https://addrevenue.io/sv/integritetspolicy','https://addrevenue.io/sv/blog/advertiser/sa-har-satter-du-upp-din-produktfeed'):
    s,v,t=h(u);x=re.sub(r'\s+',' ',html.unescape(re.sub(r'<[^>]+>',' ',re.sub(r'(?s)<(style|script|svg)\b.*?</\1>',' ',t))))
    R[u]=[s,v,len(t),[a for a in re.findall(r'href="([^"]+)"',t) if re.search('priv|integ|cookie|gdpr|villkor|terms',a)][:12],[x[max(0,m.start()-200):m.start()+260] for m in re.finditer(r'(?i)uppdatera|varje timme|dygn|24 tim|kakor|cookies',x)][:8]]
json.dump(R,open('ut/r.json','w'),ensure_ascii=False,indent=1)
