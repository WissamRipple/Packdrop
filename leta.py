import json,time,urllib.request,urllib.parse
ut={}
for q in('Torggatan 3, Alvesta','Torggatan 3, 342 30 Alvesta','Södra Förstadsgatan 26, Malmö','Nygatan 20, Linköping'):
    r=urllib.request.Request('https://nominatim.openstreetmap.org/search?format=json&limit=2&countrycodes=se&q='+urllib.parse.quote(q),headers={'User-Agent':'Packtown/1.0 (https://packtown.se)'})
    try:ut[q]=[[x['display_name'][:120],x['lat'],x['lon']] for x in json.loads(urllib.request.urlopen(r,timeout=30).read())]
    except Exception as e:ut[q]=str(e)
    time.sleep(1.5)
json.dump(ut,open('ut/adr.json','w'),ensure_ascii=False,indent=1)
