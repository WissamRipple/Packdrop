import json,os,re,html,time
from urllib.request import Request,urlopen
os.makedirs('ut',exist_ok=True);UA={'User-Agent':'PacktownBot/1.0 (+https://packtown.se)','Accept-Language':'sv'}
def h(u):
    with urlopen(Request(u,None,UA),timeout=40) as r:return r.geturl(),r.read().decode('utf-8','replace')
R={}
try:
    s=h('https://addrevenue.io/sitemap_sv.xml')[1];l=re.findall(r'<loc>([^<]+)',s);R['sitemap']=len(l);R['traff']=[u for u in l if re.search(r'(?i)pok|kort|tcg|spel|game|lek|toy|hobby|card|serie|manga|villkor|affiliate',u)][:60];R['exempel']=l[:40]
except Exception as e:R['sitemap']=str(e)
for u in['join/pokebox-sverige','join/pokebox','join/pokeboxsverige','join/gameshop','join/gameshop-se','join/najell','affiliate','terms-of-use']:
    try:
        g,t=h('https://addrevenue.io/sv/'+u);s=re.sub(r'\s+',' ',html.unescape(re.sub(r'<[^>]+>',' ',re.sub(r'(?s)<(style|script)\b.*?</\1>',' ',t))));R[u]=[g,s[:7000 if u in('affiliate','terms-of-use') else 2500]]
    except Exception as e:R[u]=str(e)[:80]
    time.sleep(1)
json.dump(R,open('ut/r.json','w'),ensure_ascii=False,indent=1)
