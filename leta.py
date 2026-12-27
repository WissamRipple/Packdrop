import json,re,sys,time
sys.path.insert(0,'vakt');import vakt
ut={}
for d in('dragonslair.se','manatorsk.com','aquitaz.se','spelgalaxen.se','rgbkingz.com','www.goblinen.com','nordicsportscards.se'):
    k=[]
    try:
        for s in range(1,8):
            c=json.loads(vakt.hamta(f'https://{d}/collections.json?limit=250&page={s}'))['collections']
            if not c:break
            k+=[[x['handle'],x['title'],x.get('products_count')] for x in c];time.sleep(1)
    except Exception as e:k.append(str(e)[:90])
    ut[d]=k
json.dump(ut,open('ut/kol.json','w'),ensure_ascii=False,indent=0)
