import hashlib,json,time,urllib.error,urllib.request
P=json.load(open('app/push.json'));K=P['nyckel'];ROT=f"projects/{P['projekt']}/databases/(default)/documents"
ut=[]
def f(u,d=None,t=None,m=None):
    h={'Content-Type':'application/json'}
    if t:h['Authorization']='Bearer '+t
    try:
        r=urllib.request.urlopen(urllib.request.Request(u,None if d is None else json.dumps(d).encode(),h,method=m),timeout=30);return r.status,json.loads(r.read() or b'{}')
    except urllib.error.HTTPError as e:return e.code,e.read().decode()[:300]
FS='https://firestore.googleapis.com/v1/'
def ny():
    s,r=f(f'https://identitytoolkit.googleapis.com/v1/accounts:signUp?key={K}',{'returnSecureToken':True})
    if s!=200: ut.append(f'signUp {s} {r}');return None,None,None
    return r['localId'],r['idToken'],r['refreshToken']
S=lambda x:{'stringValue':x}
def nyckel(uid,b,g):return f"{b}_{g}_{hashlib.sha256((uid+b).encode()).hexdigest()[:20]}"
def tips(uid,b='n6t5x',g='pokemon',lage='finns',varor=('booster',),extra=None,start=None,antal=1,id=None,jb=None,rad=True,flera=()):
    w=[]
    for bb,gg in((b,g),*flera):
        fl={'butik':S(bb),'spel':S(gg),'lage':S(lage),'varor':{'arrayValue':{'values':[S(v) for v in varor]}}}
        if extra:fl|=extra
        w.append({'update':{'name':f'{ROT}/tips/{id or nyckel(uid,bb,gg)}','fields':fl},'updateTransforms':[{'fieldPath':'tid','setToServerValue':'REQUEST_TIME'}]})
    if rad:
        jf={'butik':S(jb or b),'antal':{'integerValue':str(antal)}};tr=[{'fieldPath':'tid','setToServerValue':'REQUEST_TIME'}]
        if start:jf['start']={'timestampValue':start}
        else:tr.append({'fieldPath':'start','setToServerValue':'REQUEST_TIME'})
        w.append({'update':{'name':f'{ROT}/jagare/{uid}','fields':jf},'updateTransforms':tr})
    return {'writes':w}
C=FS+ROT+':commit'
def koll(namn,vantat,s,r):ut.append(('OK  ' if (s==200)==vantat else 'FEL ')+namn+f' {s} '+('' if (s==200)==vantat else str(r)[:300]))
u,t,rt=ny()
if u:
    ut.append('uid '+str(len(u)))
    koll('fusk: fritext',False,*f(C,tips(u,extra={'text':S('hej')}),t))
    koll('fusk: eget lage',False,*f(C,tips(u,lage='massor'),t))
    koll('fusk: okant spel',False,*f(C,tips(u,g='mitt'),t))
    koll('fusk: fel namn',False,*f(C,tips(u,id='n6t5x_pokemon_abc'),t))
    koll('fusk: utan egen rad',False,*f(C,tips(u,rad=False),t))
    koll('fusk: tva butiker i ett',False,*f(C,tips(u,flera=(('n77','pokemon'),)),t))
    koll('fusk: utan inloggning',False,*f(C,tips(u)))
    koll('fusk: antal 0',False,*f(C,tips(u,antal=0),t))
    koll('riktigt tips, tva spel',True,*f(C,tips(u,flera=(('n6t5x','onepiece'),)),t))
    s,r=f(FS+ROT+'/jagare/'+u,t=t);koll('lasa egen rad',True,s,r);start=r['fields']['start']['timestampValue'] if s==200 else None
    koll('fusk: direkt igen',False,*f(C,tips(u,start=start,antal=2),t))
    u2,t2,_=ny()
    koll('fusk: annans rad',False,*f(FS+ROT+'/jagare/'+u,t=t2))
    koll('fusk: ta bort annans tips',False,*f(FS+ROT+'/tips/'+nyckel(u,'n6t5x','pokemon'),t=t2,m='DELETE'))
    koll('andra jagaren bekraftar',True,*f(C,tips(u2,lage='lite'),t2))
    q=lambda lim,w=None,c='tips':{'structuredQuery':{'from':[{'collectionId':c}],**({'where':w} if w else {}),'orderBy':[{'field':{'fieldPath':'tid'},'direction':'DESCENDING'}],'limit':lim}}
    s,r=f(FS+ROT+':runQuery?key='+K,q(300));koll('lista utan inloggning',True,s,r);ut.append('  antal '+str(len([x for x in r if 'document' in x])) if s==200 else '');ut.append(json.dumps(r[0])[:700] if s==200 else '')
    koll('fusk: lista allt',False,*f(FS+ROT+':runQuery?key='+K,q(1000)))
    koll('fusk: lista jagare',False,*f(FS+ROT+':runQuery?key='+K,q(100,c='jagare')))
    g=time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime(time.time()-40.1*86400))
    koll('gamla jagare for stadning',True,*f(FS+ROT+':runQuery?key='+K,q(100,{'fieldFilter':{'field':{'fieldPath':'tid'},'op':'LESS_THAN','value':{'timestampValue':g}}},'jagare')))
    time.sleep(12)
    koll('nytt tips efter 12 s',True,*f(C,tips(u,start=start,antal=2,lage='slut',varor=()),t))
    koll('ta bort eget',True,*f(FS+ROT+'/tips/'+nyckel(u,'n6t5x','pokemon'),t=t,m='DELETE'))
    koll('ta bort eget 2',True,*f(FS+ROT+'/tips/'+nyckel(u,'n6t5x','onepiece'),t=t,m='DELETE'))
    koll('ta bort eget 3',True,*f(FS+ROT+'/tips/'+nyckel(u2,'n6t5x','pokemon'),t=t2,m='DELETE'))
    d=urllib.request.Request(f'https://securetoken.googleapis.com/v1/token?key={K}',f'grant_type=refresh_token&refresh_token={rt}'.encode())
    r=json.loads(urllib.request.urlopen(d,timeout=30).read());ut.append('OK  fornya '+','.join(r))
open('ut/fb.txt','w').write('\n'.join(ut))
