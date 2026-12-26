import json,re,time,urllib.parse,urllib.request
from bs4 import BeautifulSoup
UA={'User-Agent':'Packtown/0.18 (https://github.com/WissamRipple/Packdrop; egmtindustries@gmail.com)'}
def get(u): return urllib.request.urlopen(urllib.request.Request(u,None,UA),timeout=60).read().decode('utf-8','replace')
out={'hus':[],'text':{},'geo':{}}
h=get('https://www.ahlens.se/varuhus'); open('ut/varuhus.html','w').write(h)
t=BeautifulSoup(h,'html.parser').get_text(' ',strip=True)
for m in re.finditer(r'Åhléns ([^|]{2,50}?) (?:Åhléns \1 )?(Öppet idag: ?[\d:]+ ?- ?[\d:]+|Stängt idag|Stängt|Öppet[^A-Z]{0,30}) Adress och kontaktuppgifter (.{5,90}?) Telefon',t): out['hus'].append(m.groups())
for u in ['https://www.sfbok.se/sv/butiker/goteborg','https://www.sfbok.se/sv/butiker/stockholm','https://www.sfbok.se/sv/butiker/malmo','https://www.sfbok.se/sv/butiker/linkoping','https://speltrollet.se/pages/spelbutiken-pa-virkesvagen-9h','https://mtgbutiken.quickbutik.com/var-butik','https://www.goblinen.com/pages/hitta-till-oss-i-nya-butiken','https://www.kortarkivet.se/pages/kontakta-oss','https://tcgpicks.com/hitta-oss','https://www.swepoke.se/sidor/store','https://www.worldofboardgames.com/butiken.php','https://www.coolcard.se/page/om-oss-besok-oss']:
    try:
        s=BeautifulSoup(get(u),'html.parser'); x=(s.find('main') or s).get_text(' ',strip=True); i=[m.start() for m in re.finditer(r'(?i)adress|vägen \d|gatan \d|öppettider',x)]
        out['text'][u]=x[max(0,(i[0] if i else 0)-200):][:1100]
    except Exception as e: out['text'][u]='FEL '+str(e)[:90]
    time.sleep(1.2)
A={'Coolcard|Göteborg':'Åvägen 42, Göteborg','Coolcard|Stockholm':'Tyska Brinken 22, Stockholm','Coolcard|Karlstad':'Östra Torggatan 2, Karlstad','Mystery Shack|Göteborg':'Odinsgatan 26, Göteborg',"Dragon's Lair|Stockholm":'Kungsholmstorg 8, Stockholm','Swepoke|Malmö':'Lantmannagatan 57, Malmö','World of Board Games|Umeå':'Björnvägen 11, Umeå','RGB Kingz|Helsingborg':'Fågelsångsgatan 29, Helsingborg','Spelgalaxen|Malmö':'Södra Förstadsgatan 41, Malmö','Kortarkivet|Halmstad':'Svartalundvägen 1, Halmstad','Speltrollet|Stockholm':'Virkesvägen 9, Stockholm','SF|Göteborg':'Kungsgatan 19, Göteborg','SF|Malmö':'Södra Förstadsgatan 26, Malmö','SF|Linköping':'Nygatan 20, Linköping','SF|Stockholm':'Västerlånggatan 48, Stockholm'}
for n,_,a in out['hus']: A['Åhléns|'+n]=a
for k,a in A.items():
    for q in (a,re.sub(r'(\d+)\s*[-–A-Za-z]\S*',r'\1',a),re.sub(r', \d{3} ?\d{2}',',',a)):
        try: r=json.loads(get('https://nominatim.openstreetmap.org/search?'+urllib.parse.urlencode({'q':q,'countrycodes':'se','format':'json','limit':1,'addressdetails':1})))
        except Exception as e: r=[]; out['geo'].setdefault('fel',[]).append(str(e)[:80])
        time.sleep(1.1)
        if r: out['geo'][k]=[a,round(float(r[0]['lat']),5),round(float(r[0]['lon']),5),r[0]['display_name'][:110],r[0]['type']];break
    else: out['geo'][k]=[a,None]
json.dump(out,open('ut/svar.json','w'),ensure_ascii=False)
