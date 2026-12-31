import urllib.request,re,os
os.makedirs('ut',exist_ok=True)
UA={'User-Agent':'Mozilla/5.0 (compatible; PacktownBot; +https://packtown.se)','Accept-Language':'sv-SE,sv;q=0.9'}
f=open('ut/svar.txt','w')
for u in('https://q0bkap-f7.myshopify.com/robots.txt','https://q0bkap-f7.myshopify.com/products.json?limit=250&page=1'):
    try:
        r=urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=30);t=r.read().decode('utf-8','replace');print(u,r.status,r.geturl(),len(t),file=f);open('ut/'+('robots.txt' if 'robots' in u else 'nn_p.json'),'w').write(t)
    except Exception as e:print(u,str(e)[:90],file=f)
f.close()
