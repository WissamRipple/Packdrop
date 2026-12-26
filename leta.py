import urllib.request,urllib.error,urllib.parse,re
ut=open("ut/gekas.txt","w")
ua={'User-Agent':'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130 Safari/537.36','Accept-Language':'sv-SE,sv;q=0.9'}
def h(u):
    try:
        r=urllib.request.urlopen(urllib.request.Request(u,headers=ua),timeout=30);return r.status,r.geturl(),r.read()
    except urllib.error.HTTPError as e:return e.code,u,e.read()
    except Exception as e:return 0,str(e),b''
for u in ('https://www.gekas.se/robots.txt','https://www.gekas.se/','https://www.gekas.se/sitemap.xml','https://www.gekas.se/sok?q=pokemon','https://www.gekas.se/search?q=pokemon','https://www.gekas.se/sok/?query=pokemon'):
    k,s,t=h(u);x=t.decode('utf-8','replace')
    print('=====',u,k,s,len(t),file=ut)
    print(x[:1500] if 'robots' in u or 'sitemap' in u else (re.findall(r'<title[^>]*>[^<]*',x)[:1],sorted(set(re.findall(r'href="([^"#]+)"',x)))[:120],len(re.findall('(?i)pok[eé]mon',x)),re.findall(r'(?i).{80}(?:lagersaldo|i lager|saldo).{80}',x)[:6]),file=ut)
