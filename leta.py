import urllib.request,re,html
ut=open("ut/kontakt.txt","w")
for u in ('https://www.gekas.se/for-foretag/samarbeten/','https://www.gekas.se/kundservice/','https://www.gekas.se/kontakt/','https://www.gekas.se/kundservice/kontakta-oss/','https://www.gekas.se/om-oss/press/','https://www.gekas.se/for-foretag/sponsring/'):
    try:
        r=urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'Mozilla/5.0 Chrome/130','Accept-Language':'sv'}),timeout=30);x=r.read().decode('utf-8','replace')
    except Exception as e:print('==',u,e,file=ut);continue
    print('==',r.geturl(),sorted(set(re.findall(r'[\w.+-]+@[\w-]+\.\w+',html.unescape(x)))),[h for h in sorted(set(re.findall(r'href="([^"]+)"',x))) if re.search('kontakt|press|samarb',h)][:12],file=ut)
    m=re.search(r'<main[\s\S]*?</main>',x);t=re.sub(r'\s+',' ',re.sub(r'<[^>]+>',' ',re.sub(r'<(script|style)[\s\S]*?</\1>','',m[0] if m else x)));print(html.unescape(t)[:1500],file=ut)
