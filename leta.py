import json,os,re,html,time
from urllib.request import Request,urlopen
os.makedirs('ut/b',exist_ok=True);UA={'User-Agent':'PacktownBot/1.0 (+https://packtown.se)','Accept-Language':'sv'}
def h(u):
    with urlopen(Request(u,None,UA),timeout=40) as r:return r.read()
R=[]
for i,v in enumerate(json.load(open('fbval.json'))):
    x={**v,'i':i}
    try:open(f'ut/b/{i}','wb').write(h(v['bild']))
    except Exception as e:x['bildfel']=str(e)[:80]
    try:
        t=h(v['url']).decode('utf-8','replace');t=re.sub(r'\s+',' ',html.unescape(re.sub(r'<[^>]+>',' ',re.sub(r'(?s)<(style)\b.*?</\1>',' ',t))))
        x['datum_sida']=[t[max(0,m.start()-50):m.end()+30] for m in list(re.finditer(r'(?i)\b\d{4}-\d\d-\d\d\b|\b\d{1,2}(:e|th|st|nd|rd)?\s+(jan|feb|mar|apr|maj|may)[a-z]*\.?\s*(2027)?|\b(jan|feb|mar|apr|may)[a-z]*\s+\d{1,2}(,|th)?\s*(2027)?',t))[:5]];x['bok']=[t[max(0,m.start()-20):m.end()+25] for m in list(re.finditer(r'(?i)förhandsbok|förbok|pre-?order|boka nu',t))[:3]]
    except Exception as e:x['fel']=str(e)[:80]
    R.append(x);time.sleep(1.5)
json.dump(R,open('ut/r.json','w'),ensure_ascii=False)
