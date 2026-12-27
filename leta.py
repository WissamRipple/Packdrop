import json,os,re,html
from urllib.request import Request,urlopen
os.makedirs('ut',exist_ok=True);UA={'User-Agent':'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/138.0 Safari/537.36','Accept-Language':'sv'}
def h(u,t=60):
    try:
        with urlopen(Request(u,None,UA),timeout=t) as r:return r.read().decode('utf-8','replace')
    except Exception as e:return 'FEL '+str(e)[:120]
ren=lambda s:re.sub(r'\s+',' ',html.unescape(re.sub(r'<[^>]+>',' ',re.sub(r'(?s)<(script|style)\b.*?</\1>',' ',s))))
R={}
for u in ['https://lootboxen.se/','https://kortvalvetab.se/','https://cardhubsweden.se/pages/vara-automater','https://elliecollectables.se/automat-i-arninge/','https://raredrop.se/','https://hiku.se/automater/','https://pokespot.se/','https://pokespot.se/platser.php','https://pakku.se/','https://nordicsign.se/automater','https://gottidalarna.se/','https://ripstation.se/','https://www.valacentrum.se/oppettider/','https://vala.se/oppettider','https://www.tiktok.com/@tcgose']:
    t=ren(h(u));R[u]=t if len(t)<6000 else t[:6000]
json.dump(R,open('ut/r.json','w'),ensure_ascii=False)
