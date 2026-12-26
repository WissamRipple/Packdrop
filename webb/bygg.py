import json,re,html,subprocess,urllib.parse
R='/home/claude/packdrop/'
d=eval(open('/home/claude/wow/delar.py',encoding='utf-8').read())
P=re.search(r'const PLATSER=(\[.*?\]);\n',d['platser']).group(1);O=re.search(r'const ORTLAGE=(\{.*?\});',d['platser']).group(1)
pl=json.loads(P);ort=json.loads(O);b=json.load(open(R+'vakt/butiker.json',encoding='utf-8'));b=b if isinstance(b,list) else b['butiker']
import sys;sys.path.insert(0,R+'vakt');import spel as _spel;SPEL={'pokemon':'Pokémon',**_spel.NAMN};SLUG=lambda n:re.sub('[^a-z0-9]+','-',n.lower().replace('é','e')).strip('-')
import sys;sys.path.insert(0,'/home/claude/logga');from logga import ordbild
_o,_h=ordbild(860,200)
def m(f): return f'<svg viewBox="0 0 860 200" aria-hidden="true"><path d="{_h}" fill="#e3170a"/><path d="{_o}" fill="{f}"/></svg>'
alf='abcdefghijklmnopqrstuvwxyzåäö'
sort=sorted(b,key=lambda x:[alf.find(c) if c in alf else -1 for c in x['namn'].lower()])
esc=html.escape
but=''.join(f'<li><a href="{esc(x.get("hem") or x["url"])}">{esc(x["namn"])}</a></li>' for x in sort)
q=json.load(open('/home/claude/reklam/qr.json'));n=len(q)
qr=f'<svg viewBox="0 0 {n} {n}" shape-rendering="crispEdges" role="img" aria-label="QR-kod till testgruppen"><path d="'+''.join(f'M{x} {y}h1v1h-1z' for y in range(n) for x in range(n) if q[y][x])+'"/></svg>'
def inl(t):
    t=esc(t,quote=False);t=re.sub(r'\*\*(.+?)\*\*',r'<b>\1</b>',t);return re.sub(r'\[(.+?)\]\((.+?)\)',r'<a href="\2">\1</a>',t)
pol='';lista=False
for l in open(R+'play/integritetspolicy.md',encoding='utf-8').read().splitlines()[1:]:
    if l.startswith('- '):
        pol+=('' if lista else '<ul>')+f'<li>{inl(l[2:])}</li>';lista=True;continue
    if lista: pol+='</ul>';lista=False
    if l.startswith('## '): pol+=f'<h3>{inl(l[3:])}</h3>'
    elif l.strip(): pol+=f'<p>{inl(l)}</p>'
s=open('mall.html',encoding='utf-8').read()
import sys
huv=open('huvud.html',encoding='utf-8').read() if len(sys.argv)>1 else ''
for k,v in {'ANTAL':str(len(b)),'ORTER':str(len(ort)),'HUS':str(sum(p[0]=='Åhléns' for p in pl)),'KORT':str(sum(p[0]!='Åhléns' for p in pl)),'BUTIKER':but,'QR':qr,'SETT':''.join(f'<a href="lager/{g}/">{esc(n)}</a>' for n,g in json.load(open('sett.json'))[:14]),'POLICY':pol,'SPEL':''.join(f'<a href="lager/{SLUG(n)}/">{esc(n)}</a>' for n in SPEL.values()),'SPELNAMN':', '.join(list(SPEL.values())[:-1])+' och '+list(SPEL.values())[-1],'SPELJS':json.dumps(SPEL,ensure_ascii=False),'ORDGUL':m('#ffd500'),'ORDSVART':m('#000'),'MEJL':'egmtindustries@gmail.com','PLATSER':P.replace('],[','],\n['),'ORTLAGE':O,'HUVUD':huv}.items(): s=s.replace(f'@{k}@',v)
assert not re.search(r'@[A-ZÅÄÖ]+@',s),re.findall(r'@[A-ZÅÄÖ]+@',s)
open('ut/index.html','w',encoding='utf-8').write(s);print(len(b),len(pl),len(ort),len(s))
