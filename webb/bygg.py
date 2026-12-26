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
# Den långa sidan om appen ligger på /appen/, så dess egna adresser skrivs från roten.
import os
s=re.sub(r'(src|href|poster|action)="(?=(?:img|lager|uppdatera)/|maskot\.js|rakna\.js)',r'\1="/',s);s=re.sub(r'url\((anton|roboto)\.woff\)',r'url(/\1.woff)',s)
s=s.replace('<title>Packtown: samlarkort i lager i svenska butiker</title>','<title>Appen Packtown: det plingar när samlarkort fylls på</title>').replace('href="https://packtown.se/">\n','href="https://packtown.se/appen/">\n').replace('og:url" content="https://packtown.se/"','og:url" content="https://packtown.se/appen/"')
s=re.sub(r'<script type="application/ld\+json">.*?</script>\n?','',s,flags=re.S)
os.makedirs('ut/appen',exist_ok=True);open('ut/appen/index.html','w',encoding='utf-8').write(s)
t=open('start.html',encoding='utf-8').read()
h=huv.replace('"inLanguage":"sv-SE"}','"inLanguage":"sv-SE","potentialAction":{"@type":"SearchAction","target":"https://packtown.se/?sok={ord}","query-input":"required name=ord"}}').replace('content="Det plingar när samlarkort fylls på i svenska butiker. Pokémon, One Piece, Magic och fler. Gratis för Android."','content="Sök kort och packs i svenska butiker. Se vem som har det i lager och vem som är billigast."').replace('og:title" content="Packtown"','og:title" content="Packtown: sök samlarkort i svenska butiker"')
for k,v in {'ANTAL':str(len(b)),'ORDSVART':m('#000'),'STARTHUVUD':h}.items(): t=t.replace('@'+k+'@',v)
assert not re.search(r'@[A-ZÅÄÖ]+@',t);open('ut/index.html','w',encoding='utf-8').write(t)
open('ut/sok.xml','w',encoding='utf-8').write('<?xml version="1.0" encoding="UTF-8"?>\n<OpenSearchDescription xmlns="http://a9.com/-/spec/opensearch/1.1/"><ShortName>Packtown</ShortName><Description>Sök samlarkort i svenska butiker</Description><InputEncoding>UTF-8</InputEncoding><Image width="32" height="32" type="image/png">https://packtown.se/img/ikon.png</Image><Url type="text/html" template="https://packtown.se/?sok={searchTerms}"/></OpenSearchDescription>\n')
print(len(b),len(pl),len(ort),len(s),len(t))
