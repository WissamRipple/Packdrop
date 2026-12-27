import json,subprocess,sys,time,re
sys.path.insert(0,'vakt')
b=json.load(open('vakt/butiker.json'));alla=b
b=[x for x in b if x['id'] in('lekiabutik','gekas','lekia','maxgaming')];json.dump(b,open('vakt/butiker.json','w'),ensure_ascii=False)
def k(c):
    r=subprocess.run(c,shell=True,capture_output=True,text=True);open('ut/kor.txt','a').write(c+'\n'+r.stdout[-6000:]+r.stderr[-2500:]+'\n')
k('python vakt/vakt.py ut/data');k('python tester/kontroll.py ut/data/spelvaror.json 40')
subprocess.run('mv ut/data/* ut/',shell=True)
from vakt import hamta,varor_shopify
from bs4 import BeautifulSoup
text=lambda h:re.sub(r'\s+',' ',BeautifulSoup(re.sub(r'(?is)<(script|style|noscript).*?</\1>','',h),'html.parser').get_text(' '))
ut={}
# Butikernas sidor: länkar och ett varukort, så att de går att ställa in
SID={'pokefeds':['https://pokefeds.se/pokmon'],'pokekid':['https://pokekid.se/booster-packs','https://pokekid.se/'],'finesse':['https://finessetcg.se/pokemon'],'holovault':['https://holovault.se/'],'leksaksborgen':['https://www.leksaksborgen.se/sv/articles/1045/pokemon','https://www.leksaksborgen.se/sv/articles/169/samlarkort-och-tillbehor'],
'leksakscity':['https://www.leksakscity.se/kategorier/pokemon'],'arcade':['https://arcadedreams.se/shop/samlarkortspel','https://arcadedreams.se/'],'hako':['https://hakotcg.se/'],'medvind':['https://medvindtcg.se/'],'boosters':['https://boosters.se/'],'elyx':['https://www.elyxtcg.se/'],'neuro':['https://neurotcg.se/'],'ekem':['https://ekemcards.se/'],
'njorth':['https://njorthcardvault.se/'],'gzcards':['https://gzcards.se/'],'samlarverket':['https://samlarverket.com/booster-boxes'],'samlarprylar':['https://samlarprylar.nu/pokemon-kort/boxar'],'retro':['https://retrospelbutiken.se/'],'hobbyb':['https://hobbybutiken.com/'],'packpoke':['https://packpoke.se/'],'tcgbutik':['https://tcgbutik.se/'],'gimmick':['https://gimmick.se/'],'pennybridge':['https://pennybridgecollectibles.se/'],'bitzboxen':['https://bitzboxen.se/'],'melty':['https://melty.se/'],'norderian':['https://norderian.se/'],'spelinorr':['https://spelinorr.se/'],'tcgdeals':['https://tcgdeals.se/'],'mindstage':['https://mindstage.se/'],'gameshop':['https://gameshop.se/'],'collectorspoint':['https://collectorspoint.se/'],'spelkortsbutiken':['https://spelkortsbutiken.se/'],'hemmakvall':['https://www.hemmakvall.se/'],'ginza':['https://www.ginza.se/'],'alvglans':['https://alvglans.se/'],'dollarstore':['https://www.dollarstore.se/'],'kjell':['https://www.kjell.com/se/varumarken/pokemon'],'discshop':['https://www.discshop.se/'],'cdon':['https://cdon.se/'],'jollyroom':['https://www.jollyroom.se/'],'power':['https://www.power.se/'],'komplett':['https://www.komplett.se/'],'coop':['https://www.coop.se/'],'clas':['https://www.clasohlson.com/se/'],'biltema':['https://www.biltema.se/'],'mediamarkt':['https://www.mediamarkt.se/'],'br':['https://www.br-leksaker.se/'],'toysrus':['https://www.toysrus.se/'],'kandyz':['https://kandyz.se/'],'spelbutiken':['https://spelbutiken.se/'],'pressbyran':['https://www.pressbyran.se/']}
for n,l in SID.items():
    for u in l:
        try:
            h=hamta(u);s=BeautifulSoup(h,'html.parser');kr=[]
            for e in s.find_all(string=re.compile(r'\d\s*(kr|SEK|:-)')):
                p=e
                for _ in range(7):
                    p=p.parent
                    if p is None:break
                    a=p.find('a',href=True)
                    if a and len(p.get_text(' ',strip=True))>12:kr.append([a['href'][:110],re.sub(r'\s+',' ',p.get_text(' ',strip=True))[:170]]);break
                if len(kr)>5:break
            ut[u]={'n':len(h),'titel':(s.title.get_text() if s.title else '')[:90],'kr':kr,'lankar':sorted({a['href'][:100] for a in s.find_all('a',href=True) if re.search(r'pok|samlarkort|tcg|kortspel|trading',a['href'],re.I)})[:22],'motor':[m for m in('shopify','woocommerce','quickbutik','abicart','wix','prestashop','magento','nyehandel','starweb','askas','jetshop','litium','lovable','next') if m in h.lower()]}
        except Exception as e: ut[u]=str(e)[:160]
        time.sleep(.3)
for d in('hobbybutiken.com','hakotcg.se','medvindtcg.se','boosters.se','gimmick.se','melty.se','kandyz.se'):
    try: ut['meta '+d]=hamta(f'https://{d}/meta.json')[:400]
    except Exception as e: ut['meta '+d]=str(e)[:80]
json.dump(ut,open('ut/sidor.json','w',encoding='utf-8'),ensure_ascii=False,indent=0)
