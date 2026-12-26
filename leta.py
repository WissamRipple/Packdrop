import urllib.request,urllib.error,json,re,html,concurrent.futures as cf
ut=open("ut/adt.txt","w")
UA={'User-Agent':'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/143 Safari/537.36','Accept-Language':'sv-SE,sv;q=0.9'}
def h(u,n=6000000):
    try:
        r=urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=30);return r.status,r.geturl(),html.unescape(r.read(n).decode('utf-8','replace'))
    except urllib.error.HTTPError as e:return e.code,u,''
    except Exception as e:return 0,str(e)[:60],''
for u in('https://adtraction.com/se/varumaerken/','https://adtraction.com/se/annonsorer/','https://adtraction.com/se/annonsor/','https://adtraction.com/se/partners/','https://adtraction.com/sitemap.xml','https://affiliates.se/','https://affiliates.se/natverk/adtraction'):
    k,s,t=h(u);L=sorted(set(re.findall(r'href="([^"]+)"',t)));print('==',u,k,s,len(t),[x for x in L if re.search('annonsor|brand|varum|partner/|signup|regist',x)][:12],file=ut)
W='webhallen|elgiganten|åhléns|ahlens|cdon|coolshop|lekia|spelexperten|alphaspel|sf-bokhandeln|sf bokhandeln|bokus|adlibris|proshop|inet|netonnet|kjell|power|gamezone|jollyroom|lekmer|babyland|stor&liten|storochliten|br leksaker|maxgaming|nordic|pokemon|fyndiq|ellos|amazon|akademibokhandeln|hobby|teknikdelar|partykungen|coolstuff|smartphoto|kidsbrandstore|toys|leksaker'
k,s,t=h('https://affiliates.se/')
def ett(n):
    k,s,t=h(f'https://affiliates.se/partner/{n}');m=re.search(r'"description":"([^"]{0,200})',t);p=re.search(r'Provision\s*([\d.,]+ ?%?[^<]{0,12})',re.sub('<[^>]+>',' ',t));nat=re.findall(r'Adtraction|Awin|Tradedoubler|Addrevenue|Partner-ads|Adrecord',t);return n,k,p and p[1].strip(),sorted(set(nat))
N='webhallen elgiganten ahlens cdon coolshop lekia spelexperten alphaspel sf-bokhandeln bokus adlibris proshop inet netonnet kjell-company power jollyroom lekmer storochliten maxgaming fyndiq coolstuff akademibokhandeln teknikmagasinet partykungen leksakscity eurotoys amazon hobbex kidsbrandstore gameshop'.split()
with cf.ThreadPoolExecutor(6) as e:
    for r in e.map(ett,N):print(r,file=ut)
