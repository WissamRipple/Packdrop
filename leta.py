import urllib.request,re,os,sys
os.makedirs('svar',exist_ok=True) if False else None
ua={'User-Agent':'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/130 Safari/537.36','Accept-Language':'sv-SE,sv;q=0.9'}
for u in ('https://play.google.com/store/apps/details?id=se.rarefinds.app','https://play.google.com/store/apps/details?id=se.rarefinds.app&hl=sv&gl=SE','https://play.google.com/store/apps/details?id=com.egmt.packtown'):
    try:
        r=urllib.request.urlopen(urllib.request.Request(u,headers=ua),timeout=30);t=r.read();k=r.status
    except urllib.error.HTTPError as e:t=e.read();k=e.code
    print(u,k,len(t),re.findall(rb'<title[^>]*>[^<]*',t)[:2],[m.start() for m in re.finditer(rb'(?i)rare\s?finds',t)][:12],set(re.findall(rb'(?i)rare.{0,8}finds',t)))
