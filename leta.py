import json,sys,time,concurrent.futures as cf
sys.path.insert(0,'vakt');import vakt
from nya import NYA
H=vakt.hamta
def prova(b):
    a={};s=time.time()
    hela=b['typ'] in('shopify','woo')
    try: v=vakt.skanna(b,andra=a if hela else None,vila=1)
    except Exception as e: return {**b,'fel':str(e)[:220]}
    fore={k:x['pris'] for k,x in v.items()}
    if b['typ']=='html':
        try: vakt.redda_priser(v,{},H,time.time(),vila=.7,timmar=b.get('koll',24),lita=True)
        except Exception as e: b['prisfel']=str(e)[:100]
    # stickprov mot varans egen sida
    st=[]
    for k,x in [(k,x) for k,x in v.items() if x['lager']][:4]:
        try: st.append([x['namn'][:40],x['pris'],*vakt.varans_sida(dict(x),H)])
        except Exception as e: st.append([x['namn'][:40],x['pris'],str(e)[:60]])
        time.sleep(.6)
    return {**b,'antal':len(v),'lager':sum(x['lager'] is True for x in v.values()),'okant':sum(x['lager'] is None for x in v.values()),'utanbild':sum(1 for x in v.values() if x['lager'] and not x['bild']),'utanpris':sum(1 for x in v.values() if x['lager'] and not x['pris']),'andra':len(a),'andralager':sum(x['lager'] for x in a.values()),'sek':round(time.time()-s),'prov':[[x['namn'],fore[k],x['pris'],x['lager'],x['bild'][:80],x['url']] for k,x in v.items()],'stick':st}
with cf.ThreadPoolExecutor(30) as p: json.dump(list(p.map(prova,NYA)),open('ut/nya.json','w'),ensure_ascii=False)
