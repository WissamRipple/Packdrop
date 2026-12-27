import os
from urllib.request import Request,urlopen
os.makedirs('ut',exist_ok=True);UA={'User-Agent':'PacktownBot/1.0 (+https://packtown.se)','Accept-Language':'sv'}
def h(u):
    with urlopen(Request(u,None,UA),timeout=60) as r:return r.read().decode('utf-8','replace')
open('ut/hiku.json','w').write(h('https://admin.hiku.se/api/public/machines'));open('ut/stcg.html','w').write(h('https://svenskatcg.se/hitta-automat'))
