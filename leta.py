import json,os,re,html,time
from urllib.request import Request,urlopen
os.makedirs('ut',exist_ok=True);UA={'User-Agent':'PacktownBot/1.0 (+https://packtown.se)','Accept-Language':'sv'}
R={}
def h(u):
    try:
        with urlopen(Request(u,None,UA),timeout=40) as r:return r.read().decode('utf-8','replace')
    except Exception as e:return 'FEL '+str(e)[:120]
    finally:time.sleep(1)
def text(t):return re.sub(r'\s+',' ',html.unescape(re.sub(r'<[^>]+>',' ',re.sub(r'(?s)<(style|script|svg|noscript)\b.*?</\1>',' ',t))))
for u in('https://pokeboxsverige.com/','https://pokeboxsverige.com/policies/shipping-policy','https://pokeboxsverige.com/pages/frakt','https://pokeboxsverige.com/pages/frakt-leverans','https://gameshop.se/frakt/','https://gameshop.se/kopvillkor/','https://gameshop.se/'):
    s=text(h(u));R[u]=[s[max(0,m.start()-110):m.start()+150] for m in re.finditer(r'(?i)frakt',s)][:12] or s[:200]
R['sidor']=re.findall(r'<loc>([^<]+)',h('https://pokeboxsverige.com/sitemap.xml'))
for u in R['sidor']:
    if 'sitemap_pages' in u and '/no/' not in u:R['pages']=re.findall(r'<loc>([^<]+)',h(html.unescape(u)))
for u in('https://addrevenue.io/faq','https://addrevenue.io/sv/faq','https://addrevenue.io/sv/hjalp','https://help.addrevenue.io/','https://docs.addrevenue.io/','https://addrevenue.io/sitemap_sv.xml'):
    s=h(u);R[u]=[len(s),s[:120],[x for x in re.findall(r'(?:<loc>|href=")([^<"]+)',s) if re.search('help|faq|feed|api|doc',x)][:30],[text(s)[max(0,m.start()-200):m.start()+300] for m in re.finditer(r'(?i)produktfeed|product feed',text(s))][:5]]
json.dump(R,open('ut/r.json','w'),ensure_ascii=False,indent=1)
