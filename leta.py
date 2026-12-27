# Läser nya och ändrade butiker som vakten gör det, och jämför med varje varas egen sida.
import json,sys,time,random,collections,traceback
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0,'vakt');import vakt,spel
B={x['id']:x for x in json.load(open('vakt/butiker.json'))};SP=json.load(open('vakt/spelbutiker.json'))
vill=set(open('vill.txt').read().split())
jobb=[(i+'',B[i]) for i in B if i in vill]+[(x['id']+'~spel',{**B[x['id']],**x,'spel':True}) for x in SP if x['id']+'~spel' in vill or x['id'] in vill]
def kontroll_sf(v):
    """SF Bokhandelns sida har ett pris för nätet och ett för varje butik som har varan."""
    sida = json.loads(next(s.string for s in vakt.BeautifulSoup(vakt.hamta(v["url"]), "html.parser").find_all("script", type="application/ld+json") if '"offers"' in (s.string or "")))
    svar = {o.get("availableAtOrFrom", {}).get("@id", "#nätet").split("-")[-1]: o["availability"].endswith("/InStock") for p in sida["@graph"] for o in p.get("offers") or []}
    pris = next(float(o["price"]) for p in sida["@graph"] for o in p.get("offers") or [])
    rak = lambda h: h.split()[0].lower().translate(str.maketrans("åäö", "aao"))
    return pris, all(svar.get(rak(h)) for h in v["hus"]) if v.get("hus") else any(ja for h, ja in svar.items() if h.endswith("nätet"))

def en(j):
    id,b=j;r={'id':id,'namn':b['namn'],'typ':b['typ']};t=time.time()
    try:
        a={};hela=b.get('andra') or b['typ'] in('shopify','woo') and b.get('bara') and '/collections/' not in b['url'] and not b.get('spel')
        v=vakt.skanna(b,andra=a if hela else None)
        r['s1']=round(time.time()-t)
        if b['typ'] in('html','lista'):r['minne']=len(vakt.redda_priser(v,{},vakt.hamta,time.time(),timmar=b.get('koll',24),lita=True,tyst=bool(b.get('tyst'))))
        l=vakt.i_lager(b,{**v,**a})
        r.update(varor=len(v),andra=len(a),lager=len(l),inget=sum(x['lager'] is None for x in v.values()),slut=[x['namn'][:60] for x in v.values() if x['lager'] is False][:6],namn_=[f"{x.get('spel','pok')[:5]}|{x['typ'][:4]}|{x['namn'][:75]}|{x['pris']}|{'B' if x['bild'] else 'utan bild'}" for x in l])
        fel=[];ratt=0;okl=0
        for x in random.sample(l,min(10,len(l))):
            try:
                kr,finns=kontroll_sf(x) if x['butik'].startswith('SF Bok') else vakt.fakta(vakt.hamta(x['url']))
                if kr is None:kr,finns=vakt.varans_sida(x,vakt.hamta)
            except Exception as e:okl+=1;fel.append('oklart '+str(e)[:60]+x['url'][-50:]);continue
            if (kr and x['pris'] and abs(kr-vakt.tal(x['pris']))>=1) or finns is False:fel.append([x['namn'][:50],x['pris'],kr,finns,x['url']])
            elif kr and x['pris']:ratt+=1
            else:okl+=1
            time.sleep(.8)
        r.update(ratt=ratt,oklart=okl,fel=fel)
    except Exception as e:r['stopp']=str(e)[:300]
    r['tid']=round(time.time()-t);return r
with ThreadPoolExecutor(45) as p:json.dump(list(p.map(en,jobb)),open('ut/prov.json','w'),ensure_ascii=False,indent=0)
