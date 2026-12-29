import sys,json,os,time
sys.path.insert(0,'vakt');import vakt,tillbehor as t
from concurrent.futures import ThreadPoolExecutor
os.makedirs('ut',exist_ok=True)
H={h[0] for h in t.HYLLOR}
B=[b for b in json.load(open('vakt/butiker.json')) if b['typ'] in('shopify','woo','webhallen') or b['id'] in H]
def kor(b):
    m={};t0=time.time()
    try:return b['id'],t.las(b,vakt.hamta,m),'',round(time.time()-t0),m
    except Exception as e:return b['id'],[],f'{type(e).__name__} {e}'[:160],round(time.time()-t0),m
with ThreadPoolExecutor(60) as p:R={i:{'r':r,'fel':f,'tid':s,'m':m} for i,r,f,s,m in p.map(kor,B)}
json.dump(R,open('ut/r.json','w'),ensure_ascii=False)
