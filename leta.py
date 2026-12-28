import json,os,re,html,time
from urllib.request import Request,urlopen
os.makedirs('ut',exist_ok=True);UA={'User-Agent':'PacktownBot/1.0 (+https://packtown.se)','Accept-Language':'sv'}
def h(u):
    with urlopen(Request(u,None,UA),timeout=40) as r:return r.read().decode('utf-8','replace')
def text(t):return re.sub(r'\s+',' ',html.unescape(re.sub(r'<[^>]+>',' ',re.sub(r'(?s)<(style|script)\b.*?</\1>',' ',t))))
S=json.load(open('sidor.json'));R={}
v=json.load(open('live.json'))
import itertools
for u in S['s']+['https://tcgcardhouse.se/collections/rip-ship','https://tcgcardhouse.se/pages/frakt-och-retur','https://tcgcardhouse.se/pages/om-oss']+['https://tcgcardhouse.se/products/'+x for x in ('black-bolt-oppnas-live','white-flare-oppnas-live','mega-evolution-booster-pack-oppnas-live')]+S['t'][:12]+[x['url'] for x in v if x['butik']=='Cardgame']+['https://cardgame.se/']:
    if u in R:continue
    try:s=text(h(u))
    except Exception as e:R[u]='FEL '+str(e)[:80];continue
    i=s.find('Artikeln har lagts till');R[u]=s[max(i,0):][:2600];time.sleep(1.2)
json.dump(R,open('ut/r.json','w'),ensure_ascii=False,indent=1)
