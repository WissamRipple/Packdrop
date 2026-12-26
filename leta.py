import urllib.request,urllib.error,json,re
ut=open("ut/indexnow.txt","w");K='f45f8bd1f6fca92a76839ce9f380dcfb'
def h(u,d=None):
    try:
        r=urllib.request.urlopen(urllib.request.Request(u,None if d is None else json.dumps(d).encode(),{'Content-Type':'application/json; charset=utf-8','User-Agent':'packtown'}),timeout=30);return r.status,r.read().decode('utf-8','replace')
    except urllib.error.HTTPError as e:return e.code,e.read().decode('utf-8','replace')[:200]
print('nyckel',h(f'https://packtown.se/{K}.txt'),file=ut)
print('google',h('https://packtown.se/googled79cc296533636ba.html'),file=ut)
s=h('https://packtown.se/sitemap.xml')[1];l=re.findall('<loc>(.*?)</loc>',s);print('sidor',len(l),file=ut)
print('indexnow',h('https://api.indexnow.org/indexnow',{'host':'packtown.se','key':K,'keyLocation':f'https://packtown.se/{K}.txt','urlList':l}),file=ut)
p=h('https://packtown.se/')[1];print('start',len(p),re.findall('<title>.*?</title>',p),'rakna.js' in p,'noindex' in p,file=ut)
