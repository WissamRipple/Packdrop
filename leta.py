import json,os,re,math
from urllib.request import Request,urlopen
os.makedirs('ut',exist_ok=True);UA={'User-Agent':'Mozilla/5.0 (compatible; PacktownBot/1.0; +https://packtown.se)','Accept-Language':'sv'}
def h(u,t=120,b=False):
    try:
        with urlopen(Request(u,None,UA),timeout=t) as r:x=r.read();return x if b else x.decode('utf-8','replace')
    except Exception as e:return 'FEL '+str(e)[:120]
R={u:h(u)[:700] for u in['https://admin.hiku.se/robots.txt','https://hiku.se/robots.txt','https://svenskatcg.se/robots.txt','https://static.youmivending.com/robots.txt']}
a=json.loads(h('https://admin.hiku.se/api/public/machines'));open('ut/hiku.json','w').write(json.dumps(a,ensure_ascii=False))
G='https://raw.githubusercontent.com/nvkelso/natural-earth-vector/master/geojson/'
def forenkla(p,e):
    if len(p)<3:return p
    (x1,y1),(x2,y2)=p[0],p[-1];L=math.hypot(x2-x1,y2-y1);m,i=0,0
    for k in range(1,len(p)-1):
        x,y=p[k];d=abs((x2-x1)*(y1-y)-(x1-x)*(y2-y1))/L if L else math.hypot(x-x1,y-y1)
        if d>m:m,i=d,k
    return forenkla(p[:i+1],e)[:-1]+forenkla(p[i:],e) if m>e else [p[0],p[-1]]
proj=lambda lo,la:(lo*math.cos(math.radians(59)),-la)
def yta(p):return abs(sum(p[i][0]*p[i-1][1]-p[i-1][0]*p[i][1] for i in range(len(p))))/2
ut={}
l=json.loads(h(G+'ne_10m_admin_0_countries.geojson',300))
for f in l['features']:
    if f['properties'].get('ADM0_A3')=='SWE':
        g=f['geometry'];pol=g['coordinates'] if g['type']=='MultiPolygon' else [g['coordinates']]
        r=[[proj(*c[:2]) for c in q[0]] for q in pol];r=[p for p in r if yta(p)>.012]
        ut['land']=[[[round(x,3),round(y,3)] for x,y in (forenkla(p[:len(p)//2+1],.022)[:-1]+forenkla(p[len(p)//2:],.022))] for p in r]
s=json.loads(h(G+'ne_10m_lakes.geojson',300)); ut['sjo']=[]
for f in s['features']:
    n=str(f['properties'].get('name') or '')
    if not f['geometry']:continue
    g=f['geometry'];pol=g['coordinates'] if g['type']=='MultiPolygon' else [g['coordinates']]
    for q in pol:
        lo,la=q[0][0][:2]
        if 11<lo<19 and 55<la<62:
            p=[proj(*c[:2]) for c in q[0]]
            if yta(p)>.02:ut['sjo'].append([n,[[round(x,3),round(y,3)] for x,y in (forenkla(p[:len(p)//2+1],.02)[:-1]+forenkla(p[len(p)//2:],.02))]])
json.dump(ut,open('ut/karta.json','w'));json.dump(R,open('ut/r.json','w'),ensure_ascii=False)
