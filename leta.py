import json,os,re,html
from urllib.request import Request,build_opener,HTTPCookieProcessor
os.makedirs('ut',exist_ok=True)
M='Mozilla/5.0 (Linux; Android 15; SM-S921B) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0.0.0 Mobile Safari/537.36';R={}
for u in ['https://accounts.google.com/AccountChooser?continue=https%3A%2F%2Fgroups.google.com%2Fg%2Fpacktown-testare%2Fabout&hl=sv','https://accounts.google.com/AccountChooser?continue=https%3A%2F%2Fplay.google.com%2Fapps%2Ftesting%2Fcom.egmt.packtown&hl=sv']:
    for n,ua in {'chrome':M,'instagram':M.replace('Chrome/','Version/4.0 Chrome/')+' Instagram 390.0.0.0 Android'}.items():
        try:
            with build_opener(HTTPCookieProcessor()).open(Request(u,None,{'User-Agent':ua,'Accept-Language':'sv'}),timeout=40) as r:
                t=r.read().decode('utf-8','replace');R[n+' '+u[60:110]]=[r.status,r.url[:240],re.sub(r'\s+',' ',html.unescape(re.sub(r'<[^>]+>',' ',re.sub(r'(?s)<(script|style)\b.*?</\1>',' ',t))))[:300]]
        except Exception as e:R[n+' '+u[60:110]]=[getattr(e,'code',0),str(e)[:120]]
json.dump(R,open('ut/r.json','w'),ensure_ascii=False)
