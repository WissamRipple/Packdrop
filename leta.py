import json,re,sys,time,urllib.request,urllib.parse
sys.path.insert(0,'vakt');import vakt
from bs4 import BeautifulSoup
ut={}
for k,u in {'kortlabbet':'https://www.kortlabbet.se/om-oss','kortlabbet2':'https://www.kortlabbet.se/','mdcards':'https://mdcards.se/','nerdbutiken':'https://nerdbutiken.se/','gamedungeon':'https://gamedungeon.se/','spelbutiken':'https://spelbutiken.se/pages/about/','kortstugan':'https://kortstugan.se/','magicmick':'https://magicmick.se/','cardhub':'https://cardhubsweden.se/','rab':'https://rabtcg.se/','kortborsen':'https://kortborsen.se/','elitecard':'https://elitecard.se/','kortkojan':'https://kortkojan.se/','hobbyprofessorn':'https://hobbyprofessorn.se/','cardcottage':'https://cardcottage.se/','cardfreaks':'https://cardfreaks.se/','pokefeds':'https://pokefeds.se/','finesse':'https://finessetcg.se/','aaspel':'https://aaspel.se/om-oss'}.items():
    try:
        S=BeautifulSoup(re.sub(r'(?is)<(script|style|svg).*?</\1>','',vakt.hamta(u)),'html.parser');t=re.sub(r'\s+',' ',S.get_text(' '))
        ut[k]=[t[max(0,m.start()-110):m.end()+60] for m in re.finditer(r'\b\d{3} ?\d{2}\s+[A-ZÅÄÖ][A-Za-zåäö]+|[Ff]ysisk butik|[Bb]esök (?:vår|oss)|[Hh]ämta i |[Öö]ppettider|[Bb]utik i |gatan \d+|vägen \d+',t)][:7]
    except Exception as e:ut[k]=str(e)[:80]
    time.sleep(.5)
for q in('Norra Stapeltorgsgatan 11, Gävle','Storgatan 18, Askersund','Sveavägen 14, Stockholm','Kungsgatan 21, Göteborg'):
    try:
        r=urllib.request.Request('https://nominatim.openstreetmap.org/search?format=json&limit=2&countrycodes=se&q='+urllib.parse.quote(q),headers={'User-Agent':'Packtown/1.0 (https://packtown.se)'})
        ut['geo '+q]=[[x['display_name'][:120],x['lat'],x['lon']] for x in json.loads(urllib.request.urlopen(r,timeout=30).read())]
    except Exception as e:ut['geo '+q]=str(e)[:80]
    time.sleep(1.5)
json.dump(ut,open('ut/adr.json','w'),ensure_ascii=False,indent=1)
