import urllib.request,re,html
ut=open("ut/kontakt.txt","w")
for u in ('https://www.gekas.se/om-oss/press-och-media/','https://www.gekas.se/kundservice/'):
    x=urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'Mozilla/5.0 Chrome/130','Accept-Language':'sv'}),timeout=30).read().decode('utf-8','replace');x=html.unescape(x)
    print('==',u,sorted(set(re.findall(r'(?:mailto:|tel:)[^"]+',x))),file=ut)
    m=re.search(r'<main[\s\S]*?</main>',x);t=re.sub(r'\s+',' ',re.sub(r'<[^>]+>',' ',re.sub(r'<(script|style)[\s\S]*?</\1>','',m[0] if m else x)))
    for k in re.finditer(r'(?i)kontakta oss|presskontakt|telefon|formulär|mejla',t):print('  ..',t[max(0,k.start()-120):k.start()+260],file=ut)
