import urllib.request,urllib.error,json,re,concurrent.futures as cf
ut=open("ut/nya.txt","w")
UA={'User-Agent':'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/143 Safari/537.36','Accept-Language':'sv-SE,sv;q=0.9','Cookie':'localization=SE; cart_currency=SEK'}
def h(u,n=600000):
    try:
        r=urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=25);return r.status,r.geturl(),r.read(n).decode('utf-8','replace')
    except urllib.error.HTTPError as e:return e.code,u,''
    except Exception as e:return 0,str(e)[:60],''
for u in('https://tcgkollen.se/pokemon/30th-celebration/upc/','https://pokejakt.se/slapp/30th-celebration','https://www.notimon.se/set/30th-celebration'):
    k,s,t=h(u,3000000);print('==',u,k,len(t),sorted({re.sub('^www\\.','',d) for d in re.findall(r'https?://([a-z0-9.-]+\.(?:se|com|nu|shop|store))',t)})[:90],file=ut)
def shop(d,n):
    k,s,t=h(f'https://{d}/');print('--',n,d,k,s[:50],'org.nr:',re.findall(r'\b\d{6}-\d{4}\b',t)[:2],'SEK' in t,re.findall('(?i)sverige|sweden|svensk',t)[:3],file=ut)
    for c in('/policies/terms-of-service','/policies/contact-information','/policies/shipping-policy','/pages/om-oss','/pages/kontakt'):
        k,s,t=h(f'https://{d}{c}');x=re.sub(r'\s+',' ',re.sub('<[^>]+>',' ',re.sub(r'<(script|style)[\s\S]*?</\1>','',t)))
        m=re.search(r'(?i)(org(anisations)?\.?.?(nr|nummer)|adress|sverige|sweden).{0,140}',x);print('   ',c,k,m and m[0][:170],file=ut)
    k,s,t=h(f'https://{d}/products.json?limit=250&page=1',9000000)
    try:
        P=json.loads(t)['products'];print('   varor',len(P),'i lager',sum(any(v['available'] for v in q['variants']) for q in P),{q['product_type'] for q in P},file=ut)
        for q in P[:12]:print('     ',q['title'][:80],q['variants'][0]['price'],q['variants'][0]['available'],file=ut)
    except Exception as e:print('   ',e,file=ut)
    k,s,t=h(f'https://{d}/collections.json?limit=250',3000000)
    try:print('   kol',[(q['handle'],q['products_count']) for q in json.loads(t)['collections']],file=ut)
    except Exception as e:print('   ',e,file=ut)
shop('donstcg.com','Dons TCG')
