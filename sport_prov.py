import json,re,sys,time
sys.path[:0]=['vakt','vakt/lib'];import vakt,spel,sport
from concurrent.futures import ThreadPoolExecutor
M=re.compile(r"hockey|\bnhl\b|upper deck|fotboll|football|soccer|topps|panini|\bnba\b|\bnfl\b|match attax|adrenalyn|formula 1",re.I)
S=json.load(open('vakt/spelbutiker.json'));A={b['id']:b for b in json.load(open('vakt/butiker.json'))}
orig=vakt.varor_html;MISS={}
def vh(t,b):
    r=orig(t,b)
    for k,v in r.items():
        if M.search(v['namn']+' '+k) and not(spel.vilket(v['namn']) in sport.NAMN and spel.duger(v['namn'])):MISS.setdefault(b['id'],set()).add(v['namn'])
    return r
vakt.varor_html=vh
vill=[x for x in S if x['id'] in('dragonslair','aquitaz','coolcard','cardvalley','maxgaming','mtgbutiken','bangerpack','swepoke','kortlabbet','webhallen','nordicsportscards','shinycards','cardland','sweetnerds','drakendavids')]
def prova(x):
    b={**A[x['id']],**x,'spel':True}
    if x['id'] not in('drakendavids','cardland'):b['kollektioner']={k:v for k,v in x['kollektioner'].items() if re.search(r'sport|hockey|fotboll|nhl|topps|upper|attax|panini|packs-|amerik|baseb|basket|champ',k)}
    try:
        v=vakt.skanna(b,vila=1.5);return x['id'],{g:[(y['namn'],y['pris'],y['lager'],y['url'],bool(y.get('bild'))) for y in v.values() if y['spel']==g] for g in sport.NAMN}
    except Exception as e:return x['id'],f'{type(e).__name__} {e}'[:700]
with ThreadPoolExecutor(15) as p:
    for i,r in p.map(prova,vill):
        print('SVAR',json.dumps([i,r,sorted(MISS.get(i,()))[:60]],ensure_ascii=False))
