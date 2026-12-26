import urllib.request,re,html
ut=open("ut/kontakt.txt","w")
x=html.unescape(urllib.request.urlopen(urllib.request.Request('https://www.gekas.se/om-oss/press-och-media/',headers={'User-Agent':'Mozilla/5.0 Chrome/130','Accept-Language':'sv'}),timeout=30).read().decode('utf-8','replace'))
m=re.search(r'<main[\s\S]*?</main>',x);x=re.sub(r'<(script|style)[\s\S]*?</\1>','',m[0] if m else x)
x=re.sub(r'<a[^>]*href="mailto:([^"]+)"[^>]*>',r' [\1] ',x);print(re.sub(r'\s+',' ',re.sub(r'<[^>]+>',' ',x))[:2500],file=ut)
