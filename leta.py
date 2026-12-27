import sys,json,re,time
sys.path.insert(0,'vakt')
from vakt import hamta
from bs4 import BeautifulSoup
def spara(n,t): open('ut/'+n,'w',encoding='utf-8').write(t)
def text(h):
    s=BeautifulSoup(h,'html.parser')
    for x in s(['script','style','noscript']): x.decompose()
    return re.sub(r'\s+',' ',s.get_text(' '))
SIDOR={'alara':['https://alaragames.se/','https://alaragames.se/pages/contact','https://alaragames.se/pages/kontakt','https://alaragames.se/pages/om-oss','https://alaragames.se/pages/butiken'],
'netgrade':['https://netgrade.se/','https://netgrade.se/kontakt','https://netgrade.se/om-oss','https://netgrade.se/butik'],
'dynasty':['https://dynastyvault.se/','https://dynastyvault.se/kontakt','https://dynastyvault.se/om-oss','https://dynastyvault.se/butik'],
'lekia':['https://www.lekiababyagavleborg.se/','https://www.lekiababyagavleborg.se/pages/contact','https://www.lekiababyagavleborg.se/pages/vara-butiker','https://www.lekiababyagavleborg.se/pages/butiker','https://www.lekiababyagavleborg.se/pages/kontakt']}
ut={}
for k,l in SIDOR.items():
    for u in l:
        try:
            h=hamta(u);t=text(h);i=[t[max(0,m.start()-160):m.end()+80] for m in re.finditer(r'\b\d{3} ?\d{2}\s+[A-ZÅÄÖ][a-zåäö]+|[Öö]ppettider|[A-ZÅÄÖ][a-zåäö]+(?:gatan|vägen|torget)\s+\d+',t)][:8]
            lk=sorted({a.get('href') for a in BeautifulSoup(h,'html.parser').find_all('a',href=True) if re.search('kontakt|contact|om-|about|butik|hitta',a['href'],re.I)})[:25]
            ut[u]={'n':len(t),'adr':i,'lankar':lk}
        except Exception as e: ut[u]=str(e)[:200]
        time.sleep(.5)
spara('adresser.json',json.dumps(ut,ensure_ascii=False,indent=1))
wh={}
for u in ['https://www.webhallen.com/api/store','https://www.webhallen.com/api/stores','https://www.webhallen.com/api/store/list','https://www.webhallen.com/api/v1/store','https://www.webhallen.com/api/v1/stores','https://www.webhallen.com/se/stores','https://www.webhallen.com/se/butiker','https://www.webhallen.com/se/info/13-Vara-butiker','https://www.webhallen.com/se/store/2']:
    try: h=hamta(u);wh[u]=h[:300000] if h.strip()[:1] in '[{' else 'HTML '+str(len(h))+' '+' | '.join(re.findall(r'"/?se/(?:store|butik)[^"]*"',h)[:40])+' '+text(h)[:600]
    except Exception as e: wh[u]='FEL '+str(e)[:200]
    time.sleep(.5)
spara('webhallen.json',json.dumps(wh,ensure_ascii=False,indent=1))
b=next(x for x in json.load(open('vakt/butiker.json')) if x['id']=='webhallen')
alla=[]
for s in range(1,13):
    try:
        p=json.loads(hamta(b['url'].replace('{sida}',str(s)))).get('products') or []
        if not p:break
        alla+=[{k:x.get(k) for k in('id','name','categoryTree','stock','price','release','statusCodes','shippingClass','orderCaps')} for x in p if 'Samlarkortspel' in (x.get('categoryTree') or '')]
    except Exception as e: alla.append(str(e)[:200]);break
    time.sleep(.4)
spara('whvaror.json',json.dumps(alla,ensure_ascii=False,indent=0))
