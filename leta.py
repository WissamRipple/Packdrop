import json,os,re,html
from urllib.request import Request,urlopen,build_opener,HTTPCookieProcessor
os.makedirs('ut',exist_ok=True)
A={'mobil':'Mozilla/5.0 (Linux; Android 15; SM-S921B) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0.0.0 Mobile Safari/537.36','dator':'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0 Safari/537.36'}
R={}
for n,ua in A.items():
    for u in ['https://groups.google.com/g/packtown-testare','https://groups.google.com/g/packtown-testare/about','https://play.google.com/apps/testing/com.egmt.packtown','https://play.google.com/store/apps/details?id=com.egmt.packtown','https://packtown.se/appen/','https://packtown.se/uppdatera/']:
        try:
            o=build_opener(HTTPCookieProcessor())
            with o.open(Request(u,None,{'User-Agent':ua,'Accept-Language':'sv'}),timeout=40) as r:
                t=r.read().decode('utf-8','replace');x=re.sub(r'\s+',' ',html.unescape(re.sub(r'<[^>]+>',' ',re.sub(r'(?s)<(script|style)\b.*?</\1>',' ',t))))
                R[n+' '+u]=[r.status,r.url[:160],x[:900]]
        except Exception as e:R[n+' '+u]=[getattr(e,'code',0),str(e)[:100]]
json.dump(R,open('ut/r.json','w'),ensure_ascii=False)
