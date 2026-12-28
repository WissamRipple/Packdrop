import json,os,re,html,time
from urllib.request import Request,urlopen
os.makedirs('ut',exist_ok=True);UA={'User-Agent':'PacktownBot/1.0 (+https://packtown.se)','Accept-Language':'sv'}
def h(u):
    with urlopen(Request(u,None,UA),timeout=40) as r:return r.read().decode('utf-8','replace')
def text(t):return re.sub(r'\s+',' ',html.unescape(re.sub(r'<[^>]+>',' ',re.sub(r'(?s)<(style|script)\b.*?</\1>',' ',t))))
R={}
for u in ['https://spelparken.se/','https://spelparken.se/robots.txt','https://spelparken.se/products/destined-rivals-booster-box-oppnas-live','https://spelparken.se/products/mega-evolution-oppnas-live','https://spelparken.se/products/prismatic-upc-oppnas-live','https://tcgcardhouse.se/','https://tcgcardhouse.se/products/inferno-x-booster-pack-oppnas-live','https://cardvalley.se/produkter/surging-sparks-booster-bundle-oppnas-live','https://cardvalley.se/produkter/shining-fates-booster-pack-oppnas-live','https://cardgame.se/engelska-pokmon-produkter/engelskaboosterpacks/pokemon-scarlet-violet-prismatic-evolutions-booster-pack-oppnas-live','https://spelparken.se/pages/live','https://spelparken.se/pages/faq','https://spelparken.se/policies/terms-of-service','https://spelparken.se/collections.json?limit=250']:
    try:t=h(u)
    except Exception as e:R[u]={'fel':str(e)[:90]};continue
    s=text(t) if not u.endswith(('txt','250')) else t
    R[u]={'langd':len(s),'live':[s[max(0,m.start()-140):m.end()+200] for m in list(re.finditer(r'(?i)(?<!TCG )\blive\b|twitch|livestream|\bström|öppnar vi|oöppna',s))[:14]],'lankar':sorted(set(re.findall(r'href="([^"]*(?:live|faq|fraga|villkor|sa-funkar)[^"]*)"',t)))[:25]}
    time.sleep(1.5)
json.dump(R,open('ut/r.json','w'),ensure_ascii=False,indent=1)
