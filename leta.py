import json,os,re,html,time
from urllib.request import Request,urlopen
os.makedirs('ut',exist_ok=True);UA={'User-Agent':'PacktownBot/1.0 (+https://packtown.se)','Accept-Language':'sv'}
def h(u):
    with urlopen(Request(u,None,UA),timeout=40) as r:return r.read().decode('utf-8','replace')
R=[]
for v in json.load(open('live.json')):
    x=dict(v)
    try:
        if '/products/' in v['url']:
            j=json.loads(h(v['url']+'.js'));x['titel']=j['title'];x['val']=[(a['title'],a['available'],a['price']/100) for a in j['variants']][:8];x['taggar']=j.get('tags',[])[:15]
            x['text']=re.sub(r'\s+',' ',html.unescape(re.sub(r'<[^>]+>',' ',j.get('description') or '')))
        else:
            t=h(v['url']);t=re.sub(r'(?s)<(style|script)\b.*?</\1>',' ',t);x['text']=re.sub(r'\s+',' ',html.unescape(re.sub(r'<[^>]+>',' ',t)))
        t=x.pop('text');x['live']=[t[max(0,m.start()-90):m.end()+110] for m in list(re.finditer(r'(?i)\blive\b|stream|öppna[sr]?\b|oöppna|sealed|twitch|tiktok',t))[:5]];x['langd']=len(t)
    except Exception as e:x['fel']=str(e)[:100]
    R.append(x);time.sleep(1.2)
json.dump(R,open('ut/r.json','w'),ensure_ascii=False)
