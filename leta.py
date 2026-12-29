import sys,json,os,time,re
sys.path.insert(0,'vakt');import vakt
os.makedirs('ut',exist_ok=True);R={}
for u in('https://www.webhallen.com/api/product/','https://www.webhallen.com/api/productdiscovery/search/toploader?page=1'):
    try:
        if u.endswith('/'):continue
        d=json.loads(vakt.hamta(u));p=d['products'][0];R['nycklar']=list(d);R['p']={k:v for k,v in p.items() if 'categ' in k.lower() or k in('id','name','mainCategoryPath')}
        q=json.loads(vakt.hamta('https://www.webhallen.com/api/product/%d'%p['id']))['product'];R['kat']={k:v for k,v in q.items() if 'categ' in k.lower() or 'path' in k.lower()}
    except Exception as e:R['fel']=str(e)
json.dump(R,open('ut/r.json','w'),ensure_ascii=False,indent=0)
