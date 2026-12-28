import json,os,re,html,time
from urllib.request import Request,urlopen
os.makedirs('ut',exist_ok=True);UA={'User-Agent':'PacktownBot/1.0 (+https://packtown.se)','Accept-Language':'sv'}
def h(u):
    with urlopen(Request(u,None,UA),timeout=40) as r:return r.read().decode('utf-8','replace')
LIVE=re.compile(r'(?i)rip ?(&|and|n|-)? ?ship|öppnas? (endast |bara )?live|endast live|live ?break|vault|livestream|\bstream',)
R={}
v=json.load(open('shopar.json'))
for b,bas in v.items():
    r={}
    try:
        C=[]
        for s in (1,2,3):
            c=json.loads(h(f'{bas}/collections.json?limit=250&page={s}'))['collections'];C+=c;time.sleep(.8)
            if len(c)<250:break
        r['antal']=len(C)
        for c in C:
            d=re.sub(r'<[^>]+>',' ',c.get('description') or '')
            if LIVE.search(c['title']+' '+c['handle'].replace('-',' ')) or LIVE.search(d):
                try:p=json.loads(h(f"{bas}/collections/{c['handle']}/products.json?limit=250"))['products']
                except Exception as e:p=[];r.setdefault('fel',[]).append(str(e)[:60])
                r.setdefault('kol',[]).append({'t':c['title'],'h':c['handle'],'d':re.sub(r'\s+',' ',d)[:260],'p':[(x['handle'],x['title'],any(a['available'] for a in x['variants']),[a['title'] for a in x['variants']][:4]) for x in p]});time.sleep(.8)
    except Exception as e:r['fel']=str(e)[:90]
    R[b]=r
json.dump(R,open('ut/r.json','w'),ensure_ascii=False)
