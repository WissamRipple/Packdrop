import json,time,os
from urllib.request import Request,urlopen
from urllib.parse import urlencode
os.makedirs('ut',exist_ok=True);UA={'User-Agent':'PacktownBot/1.0 (+https://packtown.se)','Accept-Language':'sv'}
def h(u,d=None,t=60):
    try:
        with urlopen(Request(u,d,UA),timeout=t) as r:return r.read().decode()
    except Exception as e:return 'FEL '+str(e)[:120]
Q=["O'Learys, Jönköping","Västra Storgatan 16, Jönköping","Go Banana, Borås","Källbäcksrydsgatan 2, Borås","Boråsvägen 28, Kinna","Mölndalsvägen 23, Göteborg","Sega Gubben, Göteborg","Övre Husargatan 10, Göteborg","4-Gott, Göteborg","Östra Hamngatan 5, Göteborg","Kungsportsavenyen, 4-Gott, Göteborg","Linnéplatsen, Göteborg","Sött & Salt, Lerum","Sött och Salt, Lerum","Sött och Salt, Alingsås","Sött & Salt, Alingsås","Sött och Salt, Uddevalla","Sött & Salt, Uddevalla","ICA City Knalleland, Borås","ICA Supermarket City Knalleland","ICA Supermarket Brommaplan","Tunnlandet 3, Bromma","ICA Cityhallen, Växjö","ICA Supermarket Cityhallen, Växjö","ICA Kvantum Stationen, Landskrona","ICA Stationen, Landskrona","Fabriken, Landskrona","Industrigatan 75, Landskrona","Funplays, Hyllinge","Busfabriken, Hyllinge","Väla Centrum, Helsingborg","Marknadsvägen 9, Ödåkra","Emporia, Malmö","Hyllie Boulevard 19, Malmö","Elgiganten, Karlshamn","Nyemöllevägen 3, Karlshamn","ICA Nära Jönköping","ICA Nära Cigarren, Jönköping","Cigarren, Jönköping","Coop Anderstorp","Coop, Anderstorp","ICA Supermarket Gnosjö","ICA, Gnosjö","Ebrix, Örebro","ICA Kvantum Adolfsberg, Örebro","Dovas, Hornsgatan, Stockholm","Dovas, Stockholm","ICA Maxi Arninge","Kundvägen 1, Täby","Liljeholmstorget, Stockholm","Liljeholmstorget Galleria","Charlottenbergs Shoppingcenter","Helga Görlins gata 1, Charlottenberg","Holmgatan 26, Falun","Holmgatan 26C, Falun","Sveaplan, Eskilstuna","Sveaplan Centrum, Eskilstuna","Galleria Trädgården, Varberg","Västra Vallgatan 2, Varberg","Bällstavägen 32, Bromma","Bällstavägen 36, Bromma","Livli Erikslund, Västerås","Livli Kungens Kurva"]
R={}
for q in Q:
    a=h('https://nominatim.openstreetmap.org/search?'+urlencode({'q':q,'format':'jsonv2','limit':3,'countrycodes':'se','addressdetails':1,'extratags':1}))
    try:R[q]=[(x['lat'],x['lon'],x['display_name'],x.get('type'),{k:v for k,v in (x.get('extratags')or{}).items() if k in('opening_hours','website')}) for x in json.loads(a)]
    except Exception:R[q]=[a]
    time.sleep(1.15)
json.dump(R,open('ut/lage.json','w'),ensure_ascii=False)
open('ut/api.txt','w').write('\n=====\n'.join([h('https://admin.hiku.se/robots.txt')[:600],h('https://hiku.se/robots.txt')[:600],h('https://admin.hiku.se/api/public/machines'),h('https://svenskatcg.se/robots.txt')[:600],h('https://svenskatcg.se/hitta-automat')]))
