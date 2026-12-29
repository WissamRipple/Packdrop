import json,os
from urllib.request import Request,build_opener,HTTPRedirectHandler,HTTPCookieProcessor
from urllib.parse import quote
os.makedirs('ut',exist_ok=True);R=[]
class V(HTTPRedirectHandler):
    def redirect_request(s,q,fp,code,msg,h,u):R.append([code,u[:330]]);return super().redirect_request(q,fp,code,msg,h,u)
o=build_opener(V,HTTPCookieProcessor())
v=[x for x in json.loads(o.open(Request('https://raw.githubusercontent.com/WissamRipple/Packdrop/data/varor.json')).read()) if 'pokeboxsverige' in x['url'] and x.get('vid')][5]
u=f"https://pokeboxsverige.com/cart/{v['vid']}:1?storefront=true"
try:
    r=o.open(Request('https://addrevenue.io/t?a=988665&c=3473877&u='+quote(u,safe=''),None,{'User-Agent':'Mozilla/5.0 (Linux; Android 14) AppleWebKit/537.36 Chrome/130 Mobile Safari/537.36 PacktownBot','Accept-Language':'sv'}),timeout=40);t=r.read().decode('utf-8','replace')
    R.append([r.status,r.url,v['namn'],v['namn'][:18].lower() in t.lower(),t.count('/products/')])
except Exception as e:R.append(str(e)[:200])
json.dump(R,open('ut/r.json','w'),ensure_ascii=False,indent=1)
