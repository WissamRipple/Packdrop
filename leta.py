import urllib.request,re,os,json,ssl
os.makedirs('ut',exist_ok=True)
UA={'User-Agent':'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130.0 Safari/537.36','Accept-Language':'sv-SE,sv;q=0.9'}
def g(u):
    try:
        r=urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=20);return r.status,r.geturl(),r.read().decode('utf-8','replace')
    except urllib.error.HTTPError as e:return e.code,u,''
    except Exception as e:return 0,u,str(e)[:80]
f=open('ut/svar.txt','w')
for d in 'nerdnest.se www.nerdnest.se nerdnest.nu nerdnest.com nerd-nest.se nerdnesttcg.se nerdnestsweden.se nerdnest.store frizzecollects.se www.frizzecollects.se frizzecollects.com www.frizzecollects.com frizzecollect.se frizze.se frizzecards.se'.split():
    s,u,t=g('https://'+d+'/')
    ti=re.search(r'<title[^>]*>(.*?)</title>',t,re.S)
    print(d,s,u,len(t),ti and ti[1].strip()[:90],[k for k in('Shopify','woocommerce','quickbutik','abicart','wix','squarespace','starweb','SEK','kr') if k in t],'' if s else t,file=f)
    if s==200 and len(t)>2000:
        open('ut/'+d+'.html','w').write(t)
        for p in('robots.txt','products.json?limit=250','collections.json?limit=250','wp-json/wc/store/v1/products?per_page=100','sitemap.xml','policies/shipping-policy'):
            s2,u2,t2=g('https://'+d+'/'+p);print('  ',p,s2,len(t2),file=f)
            if s2==200:open('ut/'+d+'_'+p.split('?')[0].replace('/','_'),'w').write(t2)
f.close()
