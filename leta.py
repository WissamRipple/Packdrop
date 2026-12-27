import json,re,sys,time,urllib.parse
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0,'vakt');import vakt
from bs4 import BeautifulSoup
B=[b for b in json.load(open('vakt/butiker.json')) if b['typ'] in('shopify','woo','html')]
ORG=re.compile(r'(?<!\d)(\d{6}[- ]?\d{4})(?!\d)|SE\s?(\d{10})01(?!\d)')
def ok(n):
    n=re.sub(r'\D','',n)
    if len(n)!=10:return False
    s=0
    for i,c in enumerate(n):
        x=int(c)*(2 if i%2==0 else 1);s+=x-9 if x>9 else x
    return s%10==0
def en(b):
    d=urllib.parse.urlsplit(b['url']).netloc;r={'id':b['id'],'namn':b['namn'],'d':d,'org':[],'adr':[],'mejl':[],'tel':[],'sidor':[]}
    L=['/'];S=None
    if b['typ']=='shopify':L+=['/policies/contact-information','/policies/legal-notice','/policies/terms-of-service','/policies/refund-policy','/policies/privacy-policy','/pages/contact','/pages/kontakt','/pages/om-oss','/pages/kontakta-oss']
    gjort=set()
    while L and len(gjort)<13:
        p=L.pop(0)
        if p in gjort:continue
        gjort.add(p)
        try:h=vakt.hamta(f'https://{d}{p}')
        except Exception:continue
        S=BeautifulSoup(h,'html.parser')
        if p=='/':
            for a in S.find_all('a',href=True):
                u=urllib.parse.urlsplit(urllib.parse.urljoin(f'https://{d}/',a['href']))
                if u.netloc.removeprefix('www.')==d.removeprefix('www.') and re.search(r'kontakt|contact|om-oss|about|villkor|terms|kopvillkor|foretag|integritet|policy|retur|imprint',u.path,re.I) and u.path not in L:L.append(u.path)
        for x in S(['script','style','svg']):x.decompose()
        t=re.sub(r'\s+',' ',S.get_text(' '));r['sidor'].append(p)
        for m in ORG.finditer(t):
            n=re.sub(r'\D','',m[1] or m[2])
            if ok(n) and n not in r['org'] and not re.match(r'0',n):r['org'].append(n);r.setdefault('text',t[max(0,m.start()-90):m.end()+60])
        for m in re.finditer(r'([A-ZÅÄÖ][a-zåäöA-ZÅÄÖ .]{2,30}\d{1,3} ?[A-Z]?,? ?(?:SE-?)?\d{3} ?\d{2},? [A-ZÅÄÖ][A-Za-zåäöÅÄÖ]+)',t):
            if m[1] not in r['adr']:r['adr'].append(m[1])
        r['mejl']=sorted(set(r['mejl'])|set(re.findall(r'[\w.+-]+@[\w-]+\.\w{2,6}',t)))[:4]
        r['tel']=sorted(set(r['tel'])|set(re.findall(r'(?:\+46|\b07\d)[\d \-()]{7,13}',t)))[:2]
        time.sleep(.4)
        if r['org'] and len(gjort)>3:break
    r['adr']=r['adr'][:2];return r
with ThreadPoolExecutor(40) as p:json.dump(list(p.map(en,B)),open('ut/foretag.json','w'),ensure_ascii=False,indent=0)
