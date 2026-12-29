import json,os,time
from urllib.request import Request,urlopen
from urllib.parse import urlencode
os.makedirs('ut',exist_ok=True);R=[]
for q in('Tegelgatan 1, 694 32 Hallsberg, Sverige','Tegelgatan, Hallsberg, Sverige','Hallsberg, Sverige'):
    r=json.loads(urlopen(Request('https://nominatim.openstreetmap.org/search?'+urlencode({'q':q,'format':'json','limit':3}),None,{'User-Agent':'PacktownBot/1.0 (+https://packtown.se)'}),timeout=40).read());R.append([q,[[x['display_name'],x['lat'],x['lon'],x['type']] for x in r]]);time.sleep(2)
json.dump(R,open('ut/r.json','w'),ensure_ascii=False,indent=1)
