import json,time,os,re,html
from urllib.request import Request,urlopen
from urllib.parse import urlencode
os.makedirs('ut',exist_ok=True);UA={'User-Agent':'Mozilla/5.0 (compatible; PacktownBot/1.0; +https://packtown.se)','Accept-Language':'sv'}
def h(u,t=60):
    try:
        with urlopen(Request(u,None,UA),timeout=t) as r:return r.read().decode('utf-8','replace')
    except Exception as e:return 'FEL '+str(e)[:120]
ren=lambda s:re.sub(r'\s+',' ',html.unescape(re.sub(r'<[^>]+>',' ',re.sub(r'(?s)<(script|style)\b.*?</\1>',' ',s))))
R={}
for u,m in {'https://www.liljeholmstorget.se/':r'Liljeholmstorget \d+|117 \d\d','https://www.liljeholmstorget.se/hitta-hit/':r'Liljeholmstorget \d+|117 \d\d','https://ebrix.se/info/om-ebrix/':r'Bolagsv\w+|70\d ?\d\d','https://fabrikenlandskrona.se':r'(?i)industrigatan 75.{0,40}','https://lerumscentrum.se/foretag/sott-och-salt/':r'(?i)centrumpassagen.{0,60}|\d\d[:.]\d\d.{0,30}','https://www.ica.se/butiker/nara/jonkoping/ica-nara-jonkoping-1003427/start/':r'(?i)Östra Storgatan.{0,60}|\d\d[:.–-]\d\d.{0,40}','https://www.4-gott.se':r'(?i)(Östra Hamngatan|Linnégatan|Avenyn).{0,90}','https://gottidalarna.se':r'(?i)Holmgatan.{0,60}|öppet.{0,120}','https://www.elgiganten.se/store/elgiganten-karlshamn':r'(?i)Nyemölle.{0,60}'}.items():
    t=ren(h(u));R[u]=[t[max(0,x.start()-40):x.end()+60] for x in list(re.finditer(m,t))[:5]] or t[:120]
for q in ["Lerums centrum","Centrumpassagen, Lerum","Solkatten, Lerum","Sushi Arigato, Åkersberga","Rallarvägen 23, Åkersberga","Apotek Rallaren, Åkersberga","Sveaplan, 633 40 Eskilstuna","Mäster Ahls gata, Eskilstuna","Kapellplatsen, Göteborg","Skaraborgsvägen 25, Borås"]:
    try:R[q]=[(x['lat'],x['lon'],x['display_name'][:170]) for x in json.loads(h('https://nominatim.openstreetmap.org/search?'+urlencode({'q':q,'format':'jsonv2','limit':3,'countrycodes':'se'})))]
    except Exception as e:R[q]=str(e)
    time.sleep(1.2)
json.dump(R,open('ut/r.json','w'),ensure_ascii=False)
