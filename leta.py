import urllib.request,re,os
os.makedirs('ut',exist_ok=True)
UA={'User-Agent':'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/130.0 Safari/537.36','Accept-Language':'sv-SE,sv;q=0.9','Cookie':'localization=SE; cart_currency=SEK'}
for n,u in(('fp.json','https://frizzecollects.com/products.json?limit=250&page=1'),('fs.html','https://frizzecollects.com/policies/shipping-policy'),('fh.html','https://frizzecollects.com/')):
    t=urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=30).read().decode('utf-8','replace');open('ut/'+n,'w').write(t)
