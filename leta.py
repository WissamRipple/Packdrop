import json,os,re,html,time
from urllib.request import Request,urlopen
from urllib.parse import urljoin
from concurrent.futures import ThreadPoolExecutor
os.makedirs('ut',exist_ok=True);UA={'User-Agent':'PacktownBot/1.0 (+https://packtown.se)','Accept-Language':'sv'}
def h(u):
    with urlopen(Request(u,None,UA),timeout=30) as r:return r.read().decode('utf-8','replace')
ORD=re.compile(r'(?i)affiliate|partnerprogram|bli partner|ambassad|refer[- ]?a[- ]?friend|kreatör|creator|influencer|samarbet')
NAT=re.compile(r'(?i)goaffpro|uppromote|refersion|tapfiliate|affiliatly|leaddyno|collabs\.shopify|shopify-collabs|adrecord|addrevenue|adtraction|awin1|dwin1|tradedoubler|tradetracker|partner-ads|bixgrow|socialsnowball|sovrn|skimlinks|adservice')
def prov(a):
    d,n=a;x={'butik':n,'doman':d}
    try:
        t=h('https://'+d+'/');x['natverk']=sorted({m.lower() for m in NAT.findall(t)})
        l={}
        for m in re.finditer(r'(?is)<a\b[^>]*href="([^"#]+)"[^>]*>(.*?)</a>',t):
            s=re.sub(r'\s+',' ',html.unescape(re.sub(r'<[^>]+>',' ',m[2]))).strip()
            if ORD.search(s) or ORD.search(m[1]):l[urljoin('https://'+d+'/',html.unescape(m[1]))]=s[:60]
        x['lankar']=l
        x['sidor']={}
        for u in list(l)[:3]:
            if d.replace('www.','') not in u:continue
            time.sleep(1)
            try:
                s=h(u);x['natverk']=sorted(set(x['natverk'])|{m.lower() for m in NAT.findall(s)});s=re.sub(r'\s+',' ',html.unescape(re.sub(r'<[^>]+>',' ',re.sub(r'(?s)<(style|script)\b.*?</\1>',' ',s))))
                x['sidor'][u]=[s[max(0,m.start()-150):m.end()+250] for m in list(re.finditer(r'(?i)affiliate|provision|kommission|\d+ ?%[^.]{0,40}(försäljning|köp|order)',s))[:4]]
            except Exception as e:x['sidor'][u]=str(e)[:60]
        for u in('/pages/affiliate','/pages/affiliate-program','/pages/samarbeten','/pages/partner'):
            if any(u in k for k in l):continue
            try:
                time.sleep(.6);s=h('https://'+d+u);s=re.sub(r'\s+',' ',html.unescape(re.sub(r'<[^>]+>',' ',re.sub(r'(?s)<(style|script)\b.*?</\1>',' ',s))));k=[s[max(0,m.start()-100):m.end()+250] for m in list(re.finditer(r'(?i)affiliate|provision|kommission',s))[:3]]
                if k:x['sidor'][u]=k
            except Exception:pass
    except Exception as e:x['fel']=str(e)[:80]
    return x
with ThreadPoolExecutor(12) as p:R=list(p.map(prov,json.load(open('hem.json')).items()))
json.dump(R,open('ut/r.json','w'),ensure_ascii=False,indent=1)
