import sys,json,os,random,time
sys.path.insert(0,'vakt');import vakt
from concurrent.futures import ThreadPoolExecutor
os.makedirs('ut',exist_ok=True)
d=json.loads(vakt.hamta('https://raw.githubusercontent.com/WissamRipple/Packdrop/tillbehor/tillbehor.json'));G={}
for r in d['varor']:
    n,b=d['butiker'][r[1]];u=r[4] if r[4].startswith('http') else b+r[4]
    G.setdefault(n,[]).append((r[0],r[2],r[3],u,len(r)>7 and r[7]))
random.seed(1)
def prova(x):
    n,l=x;ut=[]
    l=[r for r in l if '?variant=' not in r[3]] or l
    j=[r for r in l if r[4]];val=random.sample(j,min(3,len(j)))+random.sample(l,min(4,len(l)))
    for s,namn,kr,u,_ in val:
        try:
            if 'webhallen' in u:
                p=json.loads(vakt.hamta('https://www.webhallen.com/api/product/'+u.split('/product/')[1].split('-')[0]))['product'];k,f=float(p['price']['price']),(p['stock'].get('web') or 0)>0
            else:k,f=vakt.fakta(vakt.hamta(u))
            ut.append([n,namn[:60],kr,k,f,u])
        except Exception as e:ut.append([n,namn[:60],kr,str(e)[:50],None,u])
        time.sleep(1.2)
    return ut
with ThreadPoolExecutor(40) as p:R=[r for l in p.map(prova,G.items()) for r in l]
json.dump(R,open('ut/r.json','w'),ensure_ascii=False)
