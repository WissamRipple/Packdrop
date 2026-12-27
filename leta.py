import json,os,re,time
from urllib.request import Request,urlopen
os.makedirs('ut',exist_ok=True)
def h(u,ua='Mozilla/5.0 (compatible; PacktownBot/1.0; +https://packtown.se)',t=30):
    try:
        with urlopen(Request(u,None,{'User-Agent':ua,'Accept-Language':'sv'}),timeout=t) as r:return r.status,r.read().decode('utf-8','replace')
    except Exception as e:return getattr(e,'code',0),str(e)[:90]
R={}
for i in range(12):
    c,t=h('https://packtown.se/automater/?x=%d'%time.time())
    if c==200:break
    time.sleep(15)
R['sida']=[c,len(t),re.findall('<title>.*?</title>',t),t.count('<li><b>')]
for u in['https://packtown.se/automater.js','https://packtown.se/sitemap.xml','https://packtown.se/','https://packtown.se/appen/','https://packtown.se/forboka/','https://packtown.se/korgen/']:
    c,t=h(u);R[u]=[c,len(t),'/automater/' in t or 'AUTOMAT' in t]
c,t=h('https://raw.githubusercontent.com/WissamRipple/Packdrop/automater/automater.json');d=json.loads(t);R['data']=[c,len(d['platser'])]
L={}
for p in d['platser']:L.setdefault(p['lank'],[]).append(p['namn'])
R['lankar']={u:[h(u)[0],n] for u,n in L.items()}
b=[v['bild'] for p in d['platser'] for v in p.get('varor',[]) if v['bild']];ok=0;daliga=[]
for u in sorted(set(b)):
    try:
        with urlopen(Request(u,None,{'User-Agent':'Mozilla/5.0'}),timeout=30) as r:
            x=r.read();ct=r.headers.get('content-type','');ok+=ct.startswith('image') and len(x)>800
            if not(ct.startswith('image') and len(x)>800):daliga.append([u,ct,len(x)])
    except Exception as e:daliga.append([u,str(e)[:60]])
R['bilder']=[ok,len(set(b)),daliga[:5]]
import urllib.request
q=json.dumps({'host':'packtown.se','key':'f45f8bd1f6fca92a76839ce9f380dcfb','urlList':['https://packtown.se/automater/','https://packtown.se/','https://packtown.se/appen/']}).encode()
try:R['indexnow']=urlopen(Request('https://api.indexnow.org/indexnow',q,{'Content-Type':'application/json; charset=utf-8'}),timeout=30).status
except Exception as e:R['indexnow']=str(e)
json.dump(R,open('ut/r.json','w'),ensure_ascii=False,indent=0)
