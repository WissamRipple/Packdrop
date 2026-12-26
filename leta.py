import json,re,time,urllib.parse,urllib.request
UA={'User-Agent':'Packtown/0.18 (https://github.com/WissamRipple/Packdrop; egmtindustries@gmail.com)'}
def get(u,d=None): return urllib.request.urlopen(urllib.request.Request(u,d,UA),timeout=120).read().decode('utf-8','replace')
nom=lambda q,n=3:json.loads(get('https://nominatim.openstreetmap.org/search?'+urllib.parse.urlencode({'q':q,'countrycodes':'se','format':'json','limit':n})))
out={'geo':{},'ort':{}}
for q in ['Nygatan 41, Örebro','Sigurdsgatan 35, Västerås','Vasagatan 46, Göteborg','Svartalundsvägen 1, Halmstad','Svartalundvägen, Halmstad','Svartalundsvägen, Halmstad','Kungsgatan 21, Göteborg','Drottningholmsvägen 18, 112 42 Stockholm','Fridhemsplan, Kungsholmen, Stockholm','Byholmsgången 2, Skärholmen','Skärholmen centrum','Vasagatan 25, Västerås','Hertig Johans torg, Skövde','Lantmannagatan 57, 214 48 Malmö','Virkesvägen 9H, Stockholm']:
    try: out['geo'][q]=[[r['lat'],r['lon'],r['display_name'][:110],r['type']] for r in nom(q)]
    except Exception as e: out['geo'][q]=str(e)[:80]
    time.sleep(1.2)
orter=json.load(open('orter.json'))
q='[out:json][timeout:110];area["ISO3166-1"="SE"][admin_level=2]->.s;node["place"~"^(city|town|village|suburb|quarter|neighbourhood|borough|hamlet)$"]["name"~"^('+'|'.join(map(re.escape,orter))+')$"](area.s);out;'
for host in ('https://overpass-api.de/api/interpreter','https://overpass.kumi.systems/api/interpreter'):
    try:
        for e in json.loads(get(host,urllib.parse.urlencode({'data':q}).encode()))['elements']: out['ort'].setdefault(e['tags']['name'],[]).append([round(e['lat'],3),round(e['lon'],3),e['tags']['place'],int(re.sub(r'\D','',e['tags'].get('population','0')) or 0)])
        break
    except Exception as e: out['fel']=str(e)[:200]
json.dump(out,open('ut/svar.json','w'),ensure_ascii=False)
