import json,os,re,html,time
from urllib.request import Request,urlopen
os.makedirs('ut',exist_ok=True);UA={'User-Agent':'PacktownBot/1.0 (+https://packtown.se)','Accept-Language':'sv'}
def h(u):
    with urlopen(Request(u,None,UA),timeout=40) as r:return r.read().decode('utf-8','replace')
l=[u.rsplit('/',1)[-1] for u in re.findall(r'<loc>([^<]+)',h('https://addrevenue.io/sitemap_sv.xml')) if '/join/' in u]
B={}
for u in[x for x in l if re.search(r'hobby|hotei|geek|handelsaven|kort|tcg|game|spel|lek|toy|card|collect|manga|anime|comic|serie|pok|nerd|samla|figur|kids|ebrix|cdon|webhall|boost',x)][:45]:
    try:
        s=re.sub(r'\s+',' ',html.unescape(re.sub(r'<[^>]+>',' ',re.sub(r'(?s)<(style|script)\b.*?</\1>',' ',h('https://addrevenue.io/sv/join/'+u)))));i=s.find('Registrera dig nu');B[u]=s[i+17:s.find('Registrera dig nu',i+20)][:330]
    except Exception as e:B[u]=str(e)[:60]
    time.sleep(.8)
json.dump({'alla':l,'B':B},open('ut/r.json','w'),ensure_ascii=False,indent=1)
