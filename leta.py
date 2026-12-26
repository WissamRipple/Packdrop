import urllib.request,urllib.error,json,re,concurrent.futures as cf
ut=open("ut/nya.txt","w")
UA={'User-Agent':'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/143 Safari/537.36','Accept-Language':'sv-SE,sv;q=0.9','Cookie':'localization=SE; cart_currency=SEK'}
def h(u,n=400000):
    try:
        r=urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=25);return r.status,r.geturl(),r.read(n).decode('utf-8','replace')
    except urllib.error.HTTPError as e:return e.code,u,''
    except Exception as e:return 0,str(e)[:60],''
D={'Samlarverket':['samlarverket.se'],'Dons TCG':['donstcg.se','donstcg.com','dons-tcg.se'],'Skattkistan TCG':['skattkistantcg.se','skattkistan.se','skattkistantcg.com'],'Spel & sant':['spelochsant.se','spelosant.se','spelsant.se'],'Sweetnerds':['sweetnerds.se'],'Legend':['legend.se','legendgames.se'],'Alphaspel':['alphaspel.se'],'Spelexperten':['www.spelexperten.com','spelexperten.com']}
def prova(x):
    n,d=x;k,s,t=h(f'https://{d}/');rad=[n,d,k,s[:60],re.findall('<title[^>]*>([^<]{0,70})',t)[:1]]
    if k==200:
        rad.append('shopify' if 'cdn.shopify' in t else 'woo' if 'woocommerce' in t else 'abicart' if 'abicart' in t or 'textalk' in t else 'annat')
        if 'cdn.shopify' in t:
            k2,_,p=h(f'https://{d}/products.json?limit=250',9000000)
            try:
                P=json.loads(p)['products'];rad+=[len(P),[(q['title'][:70],q['variants'][0]['price'],any(v['available'] for v in q['variants'])) for q in P if re.search('ultra.?premium|upc',q['title'],re.I)][:8]]
            except Exception as e:rad.append(('products',k2,str(e)[:40]))
            _,_,c=h(f'https://{d}/collections.json?limit=250',3000000)
            try:rad.append([(q['handle'],q['products_count']) for q in json.loads(c)['collections'] if re.search('pok|tcg|kort',q['handle'])][:14])
            except Exception:pass
        else:
            _,_,r=h(f'https://{d}/robots.txt');rad.append(r[:200])
    return rad
with cf.ThreadPoolExecutor(8) as e:
    for r in e.map(prova,[(n,d) for n,l in D.items() for d in l]):print(r,file=ut)
