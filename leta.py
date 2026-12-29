import sys,json,os,re,time,html
sys.path.insert(0,'vakt');import vakt
from bs4 import BeautifulSoup
from urllib.parse import urljoin
from concurrent.futures import ThreadPoolExecutor
os.makedirs('ut',exist_ok=True)
B=[b for b in json.load(open('vakt/butiker.json')) if b['typ'] not in('shopify','woo','flode','nyheter','ahlens','lekiahus','sfhus','webhallenhus')]
T=re.compile(r"sleeve|loader|p[äa]rm|binder|deck-?box|playmat|spelmatt|akryl|acrylic|tillbeh|accessor|kortskydd|kortfick|plastfick|forvaring|förvaring|card-?protect|skydd",re.I)
def las(b):
    ut=set();fel=''
    bas='/'.join(b['url'].split('/')[:3])
    for u in{bas+'/',b['hem']}:
        try:
            s=BeautifulSoup(vakt.hamta(u),'html.parser')
            for a in s.find_all('a',href=True):
                if T.search(a['href']+' '+a.get_text(' ',strip=True)):ut.add((urljoin(u,a['href']).split('#')[0],a.get_text(' ',strip=True)[:50]))
        except Exception as e:fel+=str(e)[:60]
        time.sleep(1.5)
    return b['id'],sorted(ut)[:60],fel
with ThreadPoolExecutor(20) as p:R={i:[u,f] for i,u,f in p.map(las,B)}
W={}
for q in('sleeves','toploader','pärm pokemon','deck box','playmat','akryl'):
    try:
        d=json.loads(vakt.hamta('https://www.webhallen.com/api/productdiscovery/search/'+q.replace(' ','%20')+'?page=1&touchpoint=DESKTOP&totalProductCountSet=true'))
        W[q]=[d.get('totalProductCount'),[[p['name'],p.get('categoryTree'),(p.get('price') or {}).get('price'),(p.get('stock') or {}).get('web')] for p in d.get('products',[])[:12]]]
    except Exception as e:W[q]=str(e)[:80]
    time.sleep(1.5)
json.dump({'R':R,'W':W},open('ut/r.json','w'),ensure_ascii=False,indent=0)
