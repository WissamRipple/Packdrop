import os,json,hashlib,urllib.request
from concurrent.futures import ThreadPoolExecutor as E
os.makedirs('ut',exist_ok=True);fel=[]
def f(u):
    v=u+('&' if '?' in u else '?')+'width=600' if 'cdn.shopify.com' in u or '/cdn/shop/' in u else u
    try:
        b=urllib.request.urlopen(urllib.request.Request(v,headers={'User-Agent':'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/143 Safari/537.36','Accept':'image/png,image/jpeg,image/webp,*/*'}),timeout=40).read()
        if len(b)<6e6:open('ut/'+hashlib.sha1(u.encode()).hexdigest(),'wb').write(b)
    except Exception as e:fel.append([u,str(e)[:90]])
with E(6)as x:list(x.map(f,json.load(open('urls.json'))))
json.dump(fel,open('ut/missade.json','w'))
