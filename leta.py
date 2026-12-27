import json,time,os
from urllib.request import Request,urlopen
from urllib.parse import quote,urlencode
os.makedirs('ut',exist_ok=True);UA={'User-Agent':'PacktownBot/1.0 (+https://packtown.se; info@packtown.se)','Accept-Language':'sv'}
def h(u,d=None,t=60):
    try:
        with urlopen(Request(u,d,UA),timeout=t) as r:return json.loads(r.read())
    except Exception as e:return {'fel':str(e)[:120]}
Q=['Riddarplatsen 29, Järfälla','Direkten Riddarspelet, Järfälla','ICA Supermarket Mullsjö','Skaraborgsgatan 3, Mullsjö','Elins Esplanad, Skövde','Köpmannagatan 3, Skövde','Krankroksgatan 17, Västerås','Erikslund Shopping Center, Västerås','Modulvägen 6, Kungens Kurva','Kungens Kurva Shoppingcenter, Huddinge','ICA Supermarket Slagsta, Eskilstuna','Brunsgatan 11, Eskilstuna','Brusensgatan 11, Eskilstuna','Sveavägen 16, Köping',"O'Learys, Köping",'Matpiraten, Hallstahammar','Hammartorget, Hallstahammar','Kriebsensgatan 5, Eskilstuna','Pitchers, Eskilstuna','Monkey Business, Sundbyberg','Monkey Business, Stockholm','Rallaren, Åkersberga','Rallaren, Österåker','Rallarvägen, Åkersberga']
R={}
for q in Q:
    a=h('https://nominatim.openstreetmap.org/search?'+urlencode({'q':q,'format':'jsonv2','limit':3,'countrycodes':'se','addressdetails':1,'extratags':1}));R[q]=[(x['lat'],x['lon'],x['display_name'],x.get('type'),{k:v for k,v in (x.get('extratags')or{}).items() if k in('opening_hours','website')}) for x in a] if isinstance(a,list) else a;time.sleep(1.2)
o='[out:json][timeout:90];area["ISO3166-1"="SE"][admin_level=2]->.s;(nwr["vending"~"card|toys|trading|pokemon",i](area.s);nwr["amenity"="vending_machine"]["name"~"pok|kort|card|tcg|loot",i](area.s);nwr["name"~"^(Rallaren|Matpiraten.*|Monkey Business.*|Pitchers.*)$"](area.s););out center tags;'
R['overpass']=[(e.get('lat')or e.get('center',{}).get('lat'),e.get('lon')or e.get('center',{}).get('lon'),e.get('tags')) for e in h('https://overpass-api.de/api/interpreter',urlencode({'data':o}).encode(),120).get('elements',[])]
json.dump(R,open('ut/lage.json','w'),ensure_ascii=False)
