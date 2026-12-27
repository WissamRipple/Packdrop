import json,time,os,re
from urllib.request import Request,urlopen
from urllib.parse import urlencode
os.makedirs('ut',exist_ok=True);UA={'User-Agent':'PacktownBot/1.0 (+https://packtown.se)','Accept-Language':'sv'}
def h(u,t=60):
    try:
        with urlopen(Request(u,None,UA),timeout=t) as r:return r.read().decode('utf-8','replace')
    except Exception as e:return 'FEL '+str(e)[:120]
Q=["Linnégatan 45, Göteborg","Kungsportsavenyen 43, Göteborg","Erik Dahlbergsgatan 60, Göteborg","Centrumpassagen 9, Lerum","Östra Storgatan 90, Jönköping","Adolf Mörners plan 2, Örebro","Tunnlandet 1, Bromma","Köpmansgatan 21, Gnosjö","Hornsgatan 90, Stockholm","Marknadsvägen 7, Löddeköpinge","Center Syd, Löddeköpinge","Brännaregatan 3, Hyllinge","Boråsvägen 28, Kinna","Brusensgatan 11, Eskilstuna","Kungsvägen, Sveaplan, Eskilstuna"]
R={}
for q in Q:
    a=h('https://nominatim.openstreetmap.org/search?'+urlencode({'q':q,'format':'jsonv2','limit':2,'countrycodes':'se'}))
    try:R[q]=[(x['lat'],x['lon'],x['display_name'][:140]) for x in json.loads(a)]
    except Exception:R[q]=[a]
    time.sleep(1.15)
s=h('https://svenskatcg.se/hitta-automat');R['stcg']=re.findall(r'.{120}59\.33\d*.{160}',s.replace('\n',' '))[:3];js=re.findall(r'src="([^"]+\.js[^"]*)"',s);R['stcgjs']=js[:12];R['stcglen']=len(s)
json.dump(R,open('ut/lage.json','w'),ensure_ascii=False);open('ut/stcg.html','w').write(s)
for i,j in enumerate(js[:12]):
    t=h(j if j.startswith('http') else 'https://svenskatcg.se'+('' if j.startswith('/') else '/')+j)
    if re.search('brommaplan|lager',t):open(f'ut/js{i}.txt','w').write(t[:400000])
