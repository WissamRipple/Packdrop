import json,re,sys,time,urllib.parse
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0,'vakt');import vakt
from bs4 import BeautifulSoup
D={'4cards.se':['/policies/terms-of-service','/pages/om-oss','/pages/contact','/policies/privacy-policy'],'cardbulk.se':['/policies/privacy-policy','/policies/terms-of-service','/pages/contact','/'],'cardcastle.se':['/policies/terms-of-service','/policies/contact-information','/policies/privacy-policy','/pages/contact','/pages/om-oss','/'],
'rabtcg.se':['/villkor','/om-oss','/kontakt','/integritet','/'],'johtocards.se':['/','/villkor','/kontakt','/om-oss','/kopvillkor','/kopvillkor/','/integritetspolicy/','/om-oss/'],'pokekid.se':['/sidor/terms-and-conditions','/contact','/sidor/om-pokekid'],'holovault.se':['/kontakt/','/integritetspolicy/','/kopvillkor/','/om-oss/'],'netgrade.se':['/om-oss','/kontakt','/policy','/villkor'],'tcgcardhouse.se':['/pages/om-oss','/policies/contact-information'],'collectix.se':['/pages/om-oss'],'elitecard.se':['/policies/contact-information'],'cardberry.se':['/policies/contact-information','/pages/about'],'kortborsen.se':['/policies/contact-information']}
def en(kv):
    d,L=kv;ut=[]
    for p in L:
        try:S=BeautifulSoup(vakt.hamta(f'https://{d}{p}'),'html.parser')
        except Exception as e:ut.append([p,str(e)[:60]]);continue
        lankar=sorted({a['href'] for a in S.find_all('a',href=True) if re.search('villkor|kontakt|om-|foretag|about|terms|imprint',a['href'],re.I)})[:12] if p=='/' else []
        for x in S(['script','style','svg']):x.decompose()
        t=re.sub(r'\s+',' ',S.get_text(' '));ut.append([p,len(t),[t[max(0,m.start()-80):m.end()+120] for m in re.finditer(r'(?i)org\.?\s?(nr|nummer|anisation)|enskild firma|f-skatt|\bmoms(reg)?|\b\d{3} ?\d{2} [A-ZÅÄÖ]|drivs av|personnummer|innehavare',t)][:5],lankar]);time.sleep(.5)
    return d,ut
with ThreadPoolExecutor(13) as p:json.dump(dict(p.map(en,D.items())),open('ut/f.json','w'),ensure_ascii=False,indent=0)
