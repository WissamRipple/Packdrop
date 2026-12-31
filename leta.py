import urllib.request,re,os
os.makedirs('ut',exist_ok=True)
UA={'User-Agent':'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130.0 Safari/537.36','Accept-Language':'sv-SE,sv;q=0.9'}
def g(u):
    try:
        r=urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=30);return r.status,r.read().decode('utf-8','replace')
    except urllib.error.HTTPError as e:return e.code,''
    except Exception as e:return 0,str(e)[:80]
B='https://nerdnest.se'
s,h=g(B+'/')
f=open('ut/svar.txt','w')
for m in re.findall(r'/assets/[^"\']+\.js',h):
    s,t=g(B+m);print(m,s,len(t),file=f);open('ut/'+m.split('/')[-1],'w').write(t)
    for n in sorted(set(re.findall(r'assets/[\w.-]+\.js',t)))[:80]:
        if re.search('ealed|roduct',n):
            s,u=g(B+'/'+n);print(' ',n,s,len(u),file=f);open('ut/'+n.split('/')[-1],'w').write(u)
for n,p in(('sealed','/sealed'),('prod','/product/astral-radiance-booster-pokemon'),('kop','/kopvillkor')):
    s,t=g(B+p);print(p,s,len(t),file=f);open('ut/nn_'+n+'.html','w').write(t)
f.close()
