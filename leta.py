import json,re,time,urllib.parse,urllib.request
UA={'User-Agent':'Packtown/0.18 (https://github.com/WissamRipple/Packdrop; egmtindustries@gmail.com)'}
from bs4 import BeautifulSoup
def get(u,d=None):
    return urllib.request.urlopen(urllib.request.Request(u,d,UA),timeout=90).read().decode('utf-8','replace')
out={}
q='[out:json][timeout:80];area["ISO3166-1"="SE"][admin_level=2]->.s;(nwr["name"~"^(Åhléns|SF[ -]?[Bb]okhandeln|Science Fiction|Coolcard|Cool Card|Mystery ?[Ss]hack|Dragon.?s [Ll]air|Speltrollet|Swepoke|MTG ?[Bb]utiken|World of Board ?[Gg]ames|Röda [Gg]oblinen|RGB ?Kingz|Spelgalaxen|Kortarkivet|TCG ?Picks)"](area.s););out center tags;'
for host in ('https://overpass-api.de/api/interpreter','https://overpass.kumi.systems/api/interpreter','https://maps.mail.ru/osm/tools/overpass/api/interpreter'):
    try:
        r=json.loads(get(host,urllib.parse.urlencode({'data':q}).encode()))
        out['osm']=[{'t':e['type'][0]+str(e['id']),'lat':e.get('lat') or e['center']['lat'],'lon':e.get('lon') or e['center']['lon'],**{k:v for k,v in e['tags'].items() if k.startswith('addr:') or k in('name','brand','shop','branch','website','opening_hours','disused:shop')}} for e in r['elements']];break
    except Exception as e: out.setdefault('fel',[]).append([host,str(e)[:200]])
sidor={'SF':['https://www.sfbok.se/sv/butiker','https://www.sfbok.se/sv/butik/goteborg','https://www.sfbok.se/sv/kontakt'],'Coolcard':['https://www.coolcard.se/','https://www.coolcard.se/butiker','https://www.coolcard.se/info/butiker','https://www.coolcard.se/page/butiker','https://www.coolcard.se/kontakt'],'Mystery':['https://mysteryshack.se/','https://mysteryshack.se/kontakt','https://mysteryshack.se/contact'],'Dragon':['https://dragonslair.se/','https://dragonslair.se/pages/kontakt','https://dragonslair.se/pages/butiken','https://dragonslair.se/pages/contact'],'Speltrollet':['https://speltrollet.se/','https://speltrollet.se/pages/kontakt','https://speltrollet.se/pages/contact','https://speltrollet.se/pages/butik'],'Swepoke':['https://www.swepoke.se/','https://www.swepoke.se/kontakt','https://www.swepoke.se/contact'],'MTG':['https://mtgbutiken.quickbutik.com/','https://mtgbutiken.quickbutik.com/contact','https://mtgbutiken.quickbutik.com/kontakt'],'WoBG':['https://www.worldofboardgames.com/','https://www.worldofboardgames.com/kontakt','https://www.worldofboardgames.com/butik'],'Goblinen':['https://www.goblinen.com/','https://www.goblinen.com/pages/kontakt','https://www.goblinen.com/pages/contact','https://www.goblinen.com/pages/butiken'],'RGB':['https://rgbkingz.com/','https://rgbkingz.com/pages/contact','https://rgbkingz.com/pages/kontakt'],'Spelgalaxen':['https://spelgalaxen.se/','https://spelgalaxen.se/pages/contact','https://spelgalaxen.se/pages/kontakt'],'Kortarkivet':['https://www.kortarkivet.se/','https://www.kortarkivet.se/pages/contact','https://www.kortarkivet.se/pages/kontakt'],'TCGPicks':['https://tcgpicks.com/','https://tcgpicks.com/contact','https://tcgpicks.com/kontakt'],'Ahlens':['https://www.ahlens.se/varuhus','https://www.ahlens.se/hitta-varuhus','https://www.ahlens.se/']}
out['sidor']={}
for n,l in sidor.items():
    for u in l:
        try: t=get(u)
        except Exception as e: out['sidor'][u]='FEL '+str(e)[:80]; time.sleep(1); continue
        s=BeautifulSoup(t,'html.parser'); lankar=sorted({a['href'] for a in s.find_all('a',href=True) if re.search('kontakt|contact|butik|oppet|öppet|hitta|varuhus|about|om-oss|store',a['href'],re.I)})[:25]
        tx=s.get_text(' ',strip=True); tr=[tx[max(0,m.start()-140):m.end()+90] for m in re.finditer(r'\b\d{3} ?\d{2}\s+[A-ZÅÄÖ][a-zåäöA-ZÅÄÖ]+|Öppettider|öppettider|Besöksadress|besöksadress',tx)][:6]
        out['sidor'][u]={'adr':tr,'l':lankar}; time.sleep(1.2)
json.dump(out,open('ut/svar.json','w'),ensure_ascii=False,indent=0)
