import urllib.request,urllib.error,json,time
ut=open("ut/rakna.txt","w");DB='https://packtown-26b4e-default-rtdb.europe-west1.firebasedatabase.app/besok/'
def a(metod,vag,kropp=None):
    try:
        r=urllib.request.urlopen(urllib.request.Request(DB+vag,None if kropp is None else json.dumps(kropp).encode(),{'Content-Type':'application/json'},method=metod),timeout=20);return r.status,r.read().decode()[:200]
    except urllib.error.HTTPError as e:return e.code,e.read().decode()[:90]
dag=int((time.time()+3600)//86400);P={'.sv':{'increment':1}}
def p(n,*x):print(n,*x,file=ut)
p('dag',dag)
p('riktigt besök',a('PATCH',f'{dag}.json',{'besok':P,'mobil':P,'sidor/start':P,'kalla/direkt':P}))
p('andra besöket',a('PATCH',f'{dag}.json',{'sidor/lager':P,'klick/testare':P,'besok':P,'kalla/tiktok':P}))
p('läst',a('GET',f'{dag}.json'))
for n,m,v,k in (('igår',"PATCH",f'{dag-1}.json',{'besok':P}),('plus 100','PATCH',f'{dag}.json',{'besok':{'.sv':{'increment':100}}}),('eget tal','PUT',f'{dag}/besok.json',999),('radera dag','DELETE',f'{dag}.json',None),('radera tal','DELETE',f'{dag}/besok.json',None),('radera allt','DELETE','../besok.json',None),('okänd källa','PATCH',f'{dag}.json',{'kalla/hej':P}),('okänt fält','PATCH',f'{dag}.json',{'hej':P}),('text','PUT',f'{dag}/sidor/start.json','hej'),('hela dagen','PUT',f'{dag}.json',{'besok':3})):
    p('FUSK',n,a(m,v,k))
p('läst efter',a('GET',f'{dag}.json'))
