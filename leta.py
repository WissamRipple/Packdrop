import json,os,re,time
from urllib.request import Request,urlopen
os.makedirs('ut',exist_ok=True);UA={'User-Agent':'PacktownBot/1.0 (+https://packtown.se)','Accept-Language':'sv'};R=[];K=[]
def h(u):
    with urlopen(Request(u,None,UA),timeout=40) as r:return json.loads(r.read().decode('utf-8'))
B='https://www.hobbyheroes.se/wp-json/wc/store/v1/products'
for s in range(1,8):
    d=h(f'{B}?per_page=100&page={s}');R+=d;time.sleep(1)
    if len(d)<100:break
K=[[x['name'],x['count'],x['slug']] for x in h(B+'/categories?per_page=100&hide_empty=false')]
m=re.compile(r'sleeve|toploa|kort|card|binder|p[äa]rm|album|deck|booster|tcg|playmat|spelmatt|pok[eé]mon|one piece|magic|ultra ?pro|gamegenic|dragon shield',re.I)
json.dump({'antal':len(R),'traff':[[x['name'],int(x['prices']['price'])/100,x['is_in_stock'],x['permalink'],[c['name'] for c in x['categories']]] for x in R if m.search(x['name']+' '+' '.join(c['name'] for c in x['categories']))],'kat':K},open('ut/r.json','w'),ensure_ascii=False,indent=0)
