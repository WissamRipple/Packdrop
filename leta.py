import json,re,time,urllib.request,urllib.parse,collections
Q='''[out:json][timeout:280];area["ISO3166-1"="SE"][admin_level=2]->.a;(
nwr(area.a)["shop"~"^(supermarket|convenience|toys|games|collector|department_store|variety_store|electronics|books|video_games|kiosk|newsagent|comics|hobby|general|computer|stationery|mall)$"]["name"];
nwr(area.a)["amenity"="fuel"]["name"];
);out center tags;'''
d=None
for u in('https://overpass-api.de/api/interpreter','https://overpass.kumi.systems/api/interpreter','https://overpass.private.coffee/api/interpreter'):
    try:
        d=json.loads(urllib.request.urlopen(urllib.request.Request(u,urllib.parse.urlencode({'data':Q}).encode(),{'User-Agent':'PacktownBot/0.1 (kontakt: github.com/WissamRipple/Packdrop)'}),timeout=300).read());break
    except Exception as e: print(u,e);time.sleep(5)
R=[]
for e in d['elements']:
    t=e['tags'];p=e.get('center') or e
    if 'lat' not in p: continue
    if any(k.startswith('disused') or k.startswith('abandoned') for k in t): continue
    R.append([e['type'][0]+str(e['id']),t['name'],t.get('brand',''),t.get('shop') or t.get('amenity'),round(p['lat'],5),round(p['lon'],5),t.get('addr:street',''),t.get('addr:housenumber',''),t.get('addr:city',''),t.get('branch','')])
json.dump(R,open('ut/osm.json','w'),ensure_ascii=False,separators=(',',':'))
print(len(R))
c=collections.Counter(r[3] for r in R);b=collections.Counter((r[2] or r[1]) for r in R)
open('ut/svar.txt','w').write(str(len(R))+'\n'+str(c.most_common())+'\n'+str(b.most_common(150)))
