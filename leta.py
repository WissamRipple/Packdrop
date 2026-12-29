import sys,json,os
sys.path.insert(0,'vakt');import vakt
os.makedirs('ut',exist_ok=True);o={}
for h in('offcenter.se','collectix.se'):
    try:
        p=json.loads(vakt.hamta(f'https://{h}/products.json?limit=250&page=1'))['products']
        o[h]=[len(p),sum(any(v['available'] for v in x['variants']) for x in p),[(x['title'][:60],x['product_type'],x['variants'][0]['price']) for x in p if any(v['available'] for v in x['variants'])][:8]]
    except Exception as e:o[h]=str(e)[:200]
json.dump(o,open('ut/r.json','w'),ensure_ascii=False)
