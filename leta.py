import urllib.request,urllib.parse,json,math
ut=open("ut/osm.txt","w")
q='[out:json][timeout:60];(nwr(around:900,57.1345,12.7145)[shop][name];nwr(around:900,57.1345,12.7145)[name~"[Gg]e-?k[åa]s"];);out tags center geom;'
for srv in ('https://overpass-api.de/api/interpreter','https://overpass.kumi.systems/api/interpreter','https://overpass.private.coffee/api/interpreter'):
    try:
        r=json.load(urllib.request.urlopen(urllib.request.Request(srv,urllib.parse.urlencode({'data':q}).encode(),{'User-Agent':'packtown-karta/1.0 (packtown.se)'}),timeout=90));break
    except Exception as e:print(srv,e,file=ut)
else:r={'elements':[]}
def m(a,b,c,d):return math.hypot(c-a,(d-b)*math.cos(math.radians(57.13)))*111200
for e in r['elements']:
    t=e['tags'];g=e.get('geometry') or [p for x in e.get('members',[]) for p in x.get('geometry',[]) if p]
    if g:
        la=[p['lat'] for p in g];lo=[p['lon'] for p in g];c=((min(la)+max(la))/2,(min(lo)+max(lo))/2);rad=max(m(*c,p['lat'],p['lon']) for p in g)
    else:c=(e.get('lat'),e.get('lon'));rad=0
    if t.get('shop') in('clothes','shoes','hairdresser') :continue
    print(e['type'],e['id'],t.get('name'),{k:v for k,v in t.items() if k in('shop','building','tourism','addr:street','addr:housenumber','brand','operator')},[round(x,5) for x in c],round(rad),file=ut)
