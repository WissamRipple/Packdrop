import sys,json,re,time,urllib.parse
sys.path.insert(0,'vakt')
from vakt import hamta
def spara(n,t): open('ut/'+n,'w',encoding='utf-8').write(t)
ut={}
for n,q in {'hemlingby':'Ingenjörsgatan 5, Gävle','nian':'Drottninggatan 9, Gävle','hudik':'Furulundsvägen 5, Hudiksvall','soderhamn':'Stickvägen 1, Söderhamn','valbo':'Valbovägen 307, Valbo','alara':'Föreningsgatan 16, Trollhättan','netgrade':'Vårbergs centrum, Stockholm','netgrade2':'Vårbergstorget, Stockholm','dynasty':'Skolgatan 43, Borås'}.items():
    try: ut[n]=[(x['lat'],x['lon'],x['display_name'][:120],x.get('type')) for x in json.loads(hamta('https://nominatim.openstreetmap.org/search?format=json&limit=3&countrycodes=se&q='+urllib.parse.quote(q)))]
    except Exception as e: ut[n]=str(e)[:200]
    time.sleep(1.5)
for u in ['https://www.webhallen.com/api/store/se','https://www.webhallen.com/api/product/396748?touchpoint=DESKTOP','https://www.webhallen.com/robots.txt']:
    try:t=hamta(u);ut[u]=[len(t),t[:3000]]
    except Exception as e: ut[u]=str(e)[:200]
    time.sleep(1)
spara('geo.json',json.dumps(ut,ensure_ascii=False,indent=1))
