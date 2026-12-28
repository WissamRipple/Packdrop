import json,os,re,html,time
from urllib.request import Request,urlopen
os.makedirs('ut',exist_ok=True);UA={'User-Agent':'PacktownBot/1.0 (+https://packtown.se)','Accept-Language':'sv'}
def h(u):
    with urlopen(Request(u,None,UA),timeout=40) as r:return r.read().decode('utf-8','replace')
R={}
d=json.load(open('hem.json'));B={n:x for x,n in d.items()}
for n in('Pokébox Sverige','GameShop'):
    t=h('https://'+B[n]+'/');R[n]=[B[n],[t[max(0,m.start()-160):m.end()+160] for m in list(re.finditer('(?i)addrevenue',t))[:4]]]
for u in('https://addrevenue.io/','https://addrevenue.io/sv','https://addrevenue.io/sv/publishers','https://addrevenue.io/publishers','https://addrevenue.io/robots.txt','https://addrevenue.io/sv/program','https://addrevenue.io/advertisers','https://addrevenue.io/sitemap.xml'):
    try:
        t=h(u);R[u]=re.sub(r'\s+',' ',html.unescape(re.sub(r'<[^>]+>',' ',re.sub(r'(?s)<(style|script)\b.*?</\1>',' ',t))))[:3500];R[u+' lankar']=sorted(set(re.findall(r'href="([^"]+)"',t)))[:60]
    except Exception as e:R[u]=str(e)[:80]
    time.sleep(1)
json.dump(R,open('ut/r.json','w'),ensure_ascii=False,indent=1)
