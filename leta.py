import json,os,re,html,time
from urllib.request import Request,urlopen
os.makedirs('ut',exist_ok=True);UA={'User-Agent':'PacktownBot/1.0 (+https://packtown.se)','Accept-Language':'sv'}
R={}
def h(u):
    try:
        with urlopen(Request(u,None,UA),timeout=40) as r:
            t=r.read().decode('utf-8','replace');R[u]=[r.status,r.url,len(t)];return t
    except Exception as e:
        R[u]=[str(e)[:120]];return ''
    finally:time.sleep(1.2)
B='https://www.hobbyheroes.se'
for n,u in(('kort','/samlarkort-tillbehor/'),('parm','/samlarkort-tillbehor/kortparmar-album/'),('spel','/spel-pussel/kortspel/'),('frakt','/frakt-returer-reklamation'),('om','/om-oss/'),('sok','/?s=pokemon&post_type=product'),('alb','/vattentatt-samlarkortsalbum-20-x-25-cm-med-bla-drakar/')):
    open(f'ut/{n}.html','w').write(h(B+u))
open('ut/api.json','w').write(h(B+'/wp-json/wc/store/v1/products?per_page=100&search=pokemon'))
open('ut/apikort.json','w').write(h(B+'/wp-json/wc/store/v1/products/categories?per_page=100'))
s=h(B+'/sitemap_index.xml');open('ut/sm.xml','w').write(s)
P=[]
for u in re.findall(r'<loc>([^<]+)',s):
    if 'product' in u:P+=re.findall(r'<loc>([^<]+)',h(u))
json.dump(P,open('ut/prod.json','w'),indent=0)
json.dump(R,open('ut/r.json','w'),indent=1)
