import json,os,re,html,time
from urllib.request import Request,build_opener,HTTPCookieProcessor
os.makedirs('ut',exist_ok=True)
M='Mozilla/5.0 (Linux; Android 15; SM-S921B) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0.0.0 Mobile Safari/537.36'
def h(u):
    try:
        with build_opener(HTTPCookieProcessor()).open(Request(u,None,{'User-Agent':M,'Accept-Language':'sv'}),timeout=40) as r:return r.status,r.url,r.read().decode('utf-8','replace')
    except Exception as e:return getattr(e,'code',0),u,str(e)[:100]
ren=lambda t:re.sub(r'\s+',' ',html.unescape(re.sub(r'<[^>]+>',' ',re.sub(r'(?s)<(script|style)\b.*?</\1>',' ',t))))
R=[]
for i in range(16):
    c,_,t=h('https://packtown.se/testa/?x=%d'%time.time())
    if c==200 and 'Gå med via mejl' in t:break
    time.sleep(12)
R.append(['testarsidan',c,len(t),'id="stegen"' in t])
R.append(['utan snedstreck',*h('https://packtown.se/testa')[:2]])
R.append(['www',*h('https://www.packtown.se/testa/')[:2]])
R.append(['http',*h('http://packtown.se/testa/')[:2]])
for l in re.findall(r'href="(https://[^"]+)"',t):
    l=html.unescape(l);c,u,x=h(l);R.append(['länk',l[:110],c,u[:120],ren(x)[:60] if c==200 else x])
for s in['https://packtown.se/','https://packtown.se/appen/','https://packtown.se/automater/','https://packtown.se/forboka/','https://packtown.se/korgen/','https://packtown.se/lager/pokemon/','https://packtown.se/lager/lager.js','https://packtown.se/uppdatera/']:
    c,_,x=h(s);R.append(['sida',s,c,'ny länk' if '/testa/' in x else '-','GAMMAL' if '/appen/#testa"' in x or 'groups.google' in x else 'ingen gammal'])
c,_,x=h('https://groups.google.com/g/packtown-testare');R.append(['gruppen utloggad',c,'packtown.se/testa' in x,ren(x)[:420]])
c,_,x=h('https://packtown.se/sitemap.xml');R.append(['sitemap',c,'/testa/' in x])
from urllib.request import urlopen
q=json.dumps({'host':'packtown.se','key':'f45f8bd1f6fca92a76839ce9f380dcfb','urlList':['https://packtown.se/testa/','https://packtown.se/appen/','https://packtown.se/']}).encode()
try:R.append(['indexnow',urlopen(Request('https://api.indexnow.org/indexnow',q,{'Content-Type':'application/json; charset=utf-8'}),timeout=30).status])
except Exception as e:R.append(['indexnow',str(e)])
json.dump(R,open('ut/r.json','w'),ensure_ascii=False)
