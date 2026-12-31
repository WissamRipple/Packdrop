import os,json,time
os.makedirs('ut',exist_ok=True)
import vakt,sortera
b={"id":"nerdnest","namn":"Nerd Nest","typ":"nerdnest","plats":"Webblagret","stader":[],"nat":True,"hem":"https://nerdnest.se/sealed","url":"https://nerdnest.se/sealed","sidor":1,"annons":""}
t=time.time();rad=[]
sett=[]
orig=vakt.varor_nerdnest
def f(*a):
    x=orig(*a);sett.extend((v['namn'],v['pris'],v['lager']) for v in x.values());return x
vakt.varor_nerdnest=f
try:
    k=vakt.skanna(b,vila=0);json.dump({'tid':time.time()-t,'kort':list(k.values()),'alla':sett},open('ut/nn.json','w'),ensure_ascii=False)
except Exception as e:open('ut/nn.json','w').write(json.dumps({'fel':type(e).__name__+' '+str(e)[:200].split('Token')[0]}))
