import urllib.request,re,html
ut=open("ut/adt.txt","w")
UA={'User-Agent':'Mozilla/5.0 Chrome/143 Safari/537.36','Accept-Language':'sv-SE,sv;q=0.9'}
h=lambda u:html.unescape(urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=40).read().decode('utf-8','replace'))
ren=lambda t:re.sub(r'\s+',' ',re.sub('<[^>]+>',' ',re.sub(r'<(script|style)[\s\S]*?</\1>','',t)))
t=h('https://affiliates.se/natverk/adtraction');L=sorted(set(re.findall(r'/partner/([a-z0-9-]+)',t)));print('affiliates.se adtraction',len(L),' '.join(L),file=ut)
t=h('https://adtraction.com/se/brand-directory/');b=ren(t);i=b.find('Kontorsgiganten');print('katalogen',len(b),b[:300],file=ut);print('NAMN',sorted(set(re.findall(r'(?:alt|title|aria-label)="([^"]{2,40})"',t)))[:900],file=ut)
for n in('webhallen','cdon','lekmer','proshop','akademibokhandeln','adlibris','bokus','leksakscity','gameshop','coolstuff','teknikmagasinet','jollyroom','fyndiq'):
    try:
        x=ren(h('https://affiliates.se/partner/'+n));m=re.search(r'🌐 ?(\w+).{0,8}Prov: ?([^ ]+ ?[^ ]{0,4})',x);p=re.findall(r'Provision ([\d.,]+ ?(?:%|kr)?)',x);print('PROV',n,m and m.groups(),p[:3],file=ut)
    except Exception as e:print('PROV',n,e,file=ut)
