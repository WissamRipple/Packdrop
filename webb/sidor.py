# Bygger packtown.se/lager/ och en sida för varje set. Inga priser skrivs i sidorna, de hämtas alltid färska när någon öppnar dem.
import json,re,html,collections,os,shutil,sys,unicodedata,datetime
import os;R=os.path.dirname(os.path.dirname(os.path.realpath(__file__)))+'/'  # projektets mapp, var den än ligger
from logga import ordbild
esc=html.escape;UT=sys.argv[1];v=json.load(open(sys.argv[2],encoding='utf-8'));o,oh=ordbild(860,200)
LOGGA=f'<svg viewBox="0 0 860 200" aria-hidden="true"><path d="{oh}" fill="#e3170a"/><path d="{o}"/></svg>'
RARE=open('rarefinds.html',encoding='utf-8').read()
sys.path.insert(0,R+'vakt');import spel as _spel;SPEL={'pokemon':'Pokémon',**_spel.NAMN}
sv=json.load(open(sys.argv[3],encoding='utf-8')) if len(sys.argv)>3 else []
from tillbehor import SORTER as TILL
SERIER={'Mega Evolution','Scarlet & Violet','Sword & Shield','Sun & Moon',''}
TYP={'booster':'booster','etb':'Elite Trainer Box','display':'booster box','ovrigt':'boxar och lekar'};SPR={'en':'engelska','ja':'japanska','zh':'kinesiska','ko':'koreanska'}
och=lambda l:l[0] if len(l)==1 else ', '.join(l[:-1])+' och '+l[-1]
slug=lambda s:re.sub(r'[^a-z0-9]+','-',unicodedata.normalize('NFD',s.replace('&','och')).encode('ascii','ignore').decode().lower()).strip('-')
c=collections.defaultdict(list)
for x in v: c[x['set']].append(x)
sett=sorted([s for s in c if s not in SERIER and len(c[s])>=8],key=lambda s:-len(c[s]));print(len(sett),'set');assert not {slug(s) for s in sett}&{slug(n) for n in SPEL.values()}
assert len({slug(s) for s in sett})==len(sett)
def lankar(utom=None,n=None): return ''.join(f'<a href="/lager/{slug(s)}/">{esc(s)}</a>' for s in (sett[:n] if n else sett) if s!=utom)
def spellankar(utom=None): return ''.join(f'<a href="/lager/{slug(n)}/">{esc(n)}</a>' for n in SPEL.values() if n!=utom)
def tillankar(utom=None): return ''.join(f'<a href="/tillbehor/{slug(n)}/">{esc(n)}</a>' for n in TILL.values() if n!=utom)
HUVUD=open('huvud.html',encoding='utf-8').read()
MAN='januari februari mars april maj juni juli augusti september oktober november december'.split();_d0=datetime.date.today();DAGEN=f'{_d0.day} {MAN[_d0.month-1]} {_d0.year}'
bnamn=lambda n:re.sub(' butik$','',n)
def finns(l,namn):
    g=collections.defaultdict(set);visa={}
    for x in l:
        k=x.get('nyckel') or x['namn'].lower();g[k].add(bnamn(x['butik']));visa.setdefault(k,x['namn']+(f', {SPR[x["sprak"]]}' if x.get('sprak') in SPR and SPR[x['sprak']][:5] not in x['namn'].lower() else ''))
    topp=sorted(g,key=lambda k:(-len(g[k]),visa[k]))[:18];but=sorted({bnamn(x['butik']) for x in l},key=str.lower)
    if len(but)<2:return ''
    ut,sett_=[],set()
    for k in topp:
        if visa[k].lower() in sett_:continue
        sett_.add(visa[k].lower());ut.append(f'<li><b>{esc(visa[k])}</b> {esc(och(sorted(g[k],key=str.lower)[:6]))}{" med flera" if len(g[k])>6 else ""}</li>')
    return f'<h2>Butiker som säljer {esc(namn)}</h2><p>{esc(och(but))}.</p><h2>Varor och vem som haft dem</h2><p>Sammanställt {DAGEN}. Högst upp på sidan ser du vad som går att köpa just nu.</p><ul class="finns">{"".join(ut)}</ul>'
# Mätaren behöver en kamera, så den visas bara på mobiler och plattor. På datorn står det hur man öppnar den i mobilen.
_q=json.load(open('qr-centrering.json'));_qn=len(_q)
DATOR=f'<section class="baradator"><div class="qr"><svg viewBox="-3 -3 {_qn+6} {_qn+6}" role="img" aria-label="QR-kod till mätaren"><path fill="#fff" d="M-3-3h{_qn+6}v{_qn+6}h-{_qn+6}z"/><path d="'+''.join(f'M{x} {y}h1v1h-1z' for y in range(_qn) for x in range(_qn) if _q[y][x])+'"/></svg></div><div><h2>Öppna mätaren i mobilen</h2><p>Du behöver en kamera för att mäta ett kort. Rikta mobilkameran mot koden, eller gå till packtown.se i mobilen och tryck på Hitta och sedan Mät kort.</p></div></section>'
def sida(path,titel,besk,h1,sett_,mer,spel='',korg=False,forbok=False,automat='',onska=False,till=False,nara='',mat=False,guide='',ld=''):
    start=not path;os.makedirs(f'{UT}/{path}',exist_ok=True);adr='https://packtown.se/'+(path+'/' if path else '')
    meta=HUVUD.replace('"inLanguage":"sv-SE"}','"inLanguage":"sv-SE","potentialAction":{"@type":"SearchAction","target":"https://packtown.se/?sok={ord}","query-input":"required name=ord"}}') if start else f'<meta property="og:type" content="website"><meta property="og:locale" content="sv_SE"><meta property="og:url" content="{adr}"><meta property="og:image" content="https://packtown.se/img/delning.jpg"><link rel="canonical" href="{adr}">'
    meta=re.sub(r'<meta property="og:(title|description)"[^>]*>\n?','',meta)
    open(f'{UT}/{path+"/" if path else ""}index.html','w',encoding='utf-8').write(f'''<!DOCTYPE html>
<html lang="sv"><head><meta charset="utf-8">
<title>{esc(titel)}</title>
<meta name="description" content="{esc(besk)}">
<meta name="viewport" content="width=device-width,initial-scale=1"><meta name="theme-color" content="#ffd500"><meta name="4482a12799d1fee" content="b14659c6f9f7049a540e5d55d80b4f14" />
<meta property="og:title" content="{esc(titel)}"><meta property="og:description" content="{esc(besk)}">
{meta}{ld}
<link rel="icon" type="image/png" href="/img/ikon.png"><link rel="apple-touch-icon" href="/img/ikon.png"><link rel="manifest" href="/manifest.json"><link rel="search" type="application/opensearchdescription+xml" title="Packtown" href="/sok.xml"><link rel="preconnect" href="https://raw.githubusercontent.com" crossorigin><link rel="preload" href="/anton.woff" as="font" type="font/woff" crossorigin>
{GAMLA+TELEFON if start else ''}<link rel="stylesheet" href="/lager/lager.css">
</head><body data-set="{esc(sett_)}" data-spel="{spel}"{' data-start' if start else ''}{' data-korg' if korg else ''}{' data-forbok' if forbok else ''}{' data-automat' if automat else ''}{' data-onska' if onska else ''}{' data-till' if till else ''}{' data-nara' if nara else ''}{' data-mat' if mat else ''}{' data-guide' if guide else ''}>
<header class="paket" id="paket"><div class="mitt"><nav aria-label="Meny"><a href="/" aria-label="Packtown, startsidan">{LOGGA}</a>{'' if start else '<a href="/" class="allt">Allt i lager</a>'}<a href="/forboka/"{' aria-current="page"' if forbok else ''}>Förboka</a><a href="/nara/"{' aria-current="page"' if nara else ''}>Nära mig</a><a href="/tillbehor/"{' aria-current="page"' if till else ''}>Tillbehör</a><a href="/automater/"{' aria-current="page"' if automat else ''}>Automater</a><a href="/korgen/"{' aria-current="page"' if korg else ''}>Korgen<b class="korgantal" hidden></b></a><a href="/appen/">Appen</a></nav>
<h1>{h1}</h1>
<form id="sokform" role="search" action="/"><svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="10.500" cy="10.500" r="7"/><path d="M16 16l5.500 5.500"/></svg><input id="sok" name="sok" type="search" enterkeyhint="search" placeholder="{'Sök i '+esc(sett_) if sett_ else ('Sök sleeves, toploaders, akrylbox' if not spel else 'Sök bland '+TILL[spel].lower()) if till else 'Sök bland '+SPEL[spel] if spel else 'Sök kort, set eller butik'}" aria-label="Sök bland kort i lager" autocomplete="off" autocapitalize="off" spellcheck="false" maxlength="80"></form></div></header>
<main class="mitt"><p id="lage">Hämtar lagret från butikerna.</p>
{'<section id="mina" class="hylla" hidden></section><section id="senast" class="hylla" hidden></section><section id="fynd" class="hylla" hidden></section>' if start else ''}
{'<section class="guide">'+guide+'</section>' if guide else ''}{'<section id="korg"></section>' if korg else ''}{'<section id="forbok"></section>' if forbok else ''}{'<section id="automater">'+automat+'</section>' if automat else ''}{'<section id="onska"></section>' if onska else ''}{'<section id="nara">'+nara+'</section>' if nara else ''}{'<section id="centrera" class="baramobil"></section>'+DATOR if mat else ''}<section id="allt">{'<a id="tilltraff" hidden></a><h2 id="alltrubrik">Allt i lager</h2>' if start else '<h2>Pokémonkort i lager just nu</h2>' if guide else ''}<p id="menade" aria-live="polite" hidden></p>
<div id="verktyg" hidden><div class="rad" id="spel"></div><div class="rad" id="valen"><select id="typ" aria-label="Typ av vara"></select><select id="sprak" aria-label="Språk"></select><select id="ordning" aria-label="Ordning"><option value="butiker">Populärast</option><option value="kr">Lägst pris</option><option value="dyr">Högst pris</option><option value="rabatt">Mest rabatt</option></select></div><p id="antal" aria-live="polite"></p></div>
<div id="lista" class="rutnat"></div><button id="fler" type="button" hidden></button>
<noscript><p class="tom">Sidan behöver JavaScript för att hämta lagret.</p></noscript></section></main>
<section class="larm"><div class="mitt"><div><h2>Få en notis när det fylls på</h2><p>Appen Packtown säger till så fort {'<b>'+esc(sett_)+'</b> ' if sett_ else esc(SPEL[spel])+' ' if spel in SPEL else 'kortet du jagar '}kommer in hos en svensk butik. Gratis, för Android.</p></div><a class="knapp" href="/testa/">Bli testare</a></div></section>
<section class="mitt fakta" style="padding-bottom:56px">{mer}</section>
{RARE}<footer><div class="mitt"><p><a href="/kopa-pokemonkort/">Var kan man köpa Pokémonkort?</a> <a href="/lager/pokemon/">Pokémonkort i lager</a> <a href="/nara/">Kortbutiker i Sverige</a></p><p>Uppgifterna läses från butikernas egna sidor och kan ha ändrats. Kolla alltid pris och lager hos butiken innan du beställer.</p><p>Packtown är fristående och inte kopplad till butikerna eller till någon som gör samlarkort, som The Pokémon Company, Bandai, Wizards of the Coast, Topps, Panini eller Upper Deck. <a href="/appen/#integritet">Integritetspolicy</a></p></div></footer>
<dialog id="blad" aria-labelledby="bladnamn"></dialog><div id="sagt" role="status" hidden></div>
{'' if start else FLIKAR}{BOSSE}<script src="/korg.js"></script>{'<script src="/forboka.js"></script>' if forbok else ''}{'<script src="/automater.js"></script>' if automat else ''}{'<script src="/nara.js"></script>' if nara else ''}{'<script src="/centrera.js"></script>' if mat else ''}{'<script src="/lista.js"></script>' if onska else ''}<script src="/tillbehor.js"></script><script src="/lager/lager.js"></script><script src="/maskot.js" defer></script>{'<script src="/dagar.js" defer></script>' if start else ''}<script src="/rakna.js" defer></script></body></html>
''')
# På telefonen visas samma skärm som i Android-appen, på samma adress. Resten av den här sidan läses då aldrig in. Går något snett visas den vanliga sidan.
TELEFON='''<script>if(matchMedia('(pointer:coarse) and (max-width:900px)').matches&&!/[?&]vanlig/.test(location.search)){
document.write('<style>html{background:#000}</style><plaintext style="display:none">');
fetch('/app/index.html').then(r=>r.ok?r.text():Promise.reject()).then(t=>{document.open();document.write(t);document.close()}).catch(()=>location.replace('/?vanlig'+location.search.replace('?','&')+location.hash))}</script>
'''
GAMLA='''<script>/* Allt om appen bor på /appen/. Gamla länkar som packtown.se/#testa ska fortsätta fungera. */
{const gammal=()=>{if(location.hash==='#testa')return location.replace('/testa/');if(/^#(fragor|integritet|spana|butiker|film|sa-funkar-den|rarefinds)$/.test(location.hash))location.replace('/appen/'+location.hash)};gammal();addEventListener('hashchange',gammal)}</script>
'''
BOSSE='''<script>{let i=0;const sedan=t=>{const m=Math.max(1,Math.round((Date.now()-t)/6e4));return m<60?m+' min':Math.round(m/60)+' tim'};
window.BOSSE={ytor:'#sokform,h1,h2:not(.korgen h2,.fbok h2,.amat h2,#onska h2),.larm,.vanner,footer',repliker:['Tjena! Bosse heter jag. Kul att du kollar Packtown.',
 ()=>{const l=(window.LARM?.larm||[]).filter(x=>x.butik!=='Packtown'&&!x.forbok&&x.varor?.length&&Date.now()-x.tid<864e5),x=l[i++%l.length];return x?`${x.varor[0].namn} fylldes på för ${sedan(x.tid)} sedan. ${x.butik}.`:null},
 'Tryck på hjärtat på det du vill ha, så ligger det överst nästa gång.','Ser du kort i en butik? Tipsa i appen, så hinner fler dit.','Ja, jag är öppnad. Nej, du får inte se vad jag drog.']}}</script>
'''
shutil.rmtree(f'{UT}/lager',ignore_errors=True)
# Undersidorna får samma rad med flikar längst ner på telefonen som appen har.
_d=eval(open(R+'skarm/delar.py',encoding='utf-8').read())
_flik={'drops':'/','forboka':'/#forboka','nara':'/#nara','automater':'/#automater','lager':'/#hitta','jakt':'/#jakt'}
FLIKAR='<nav class="flikar" aria-label="Flikar">'+''.join(f'<a href="{_flik[f]}">{i}{t}</a>' for f,i,t in re.findall(r'<button data-f="(\w+)"[^>]*>(<svg.*?</svg>)([^<]+)</button>',_d['html']) if f in _flik)+'</nav>';assert FLIKAR.count('<a ')==6
ANTAL=len([x for x in json.load(open(R+'vakt/butiker.json',encoding='utf-8')) if x['typ'] not in ('webhallenhus','lekiahus','sfhus')])
sida('','Packtown: Pokémonkort och andra samlarkort i lager just nu',f'Se bilder och priser på allt som finns i lager hos {ANTAL} svenska butiker. Pokémon, One Piece, Magic, hockeykort, fotbollskort och fler. Se vad som precis fyllts på och vem som är billigast.','<span>Kolla Packtown</span> först','',
 f'<h2>Välj kortspel</h2><div class="rad">{spellankar()}</div><h2>Skydda korten</h2><div class="rad">{tillankar()}</div><div class="baramobil"><h2>Ska du gradera ett kort?</h2><p>Fota kortet och <a href="/centrering/">mät centreringen</a> innan du skickar in det. Då ser du om ramen klarar gränsen för PSA 10.</p></div><h2>Välj ett Pokémonset</h2><div class="rad">{lankar()}</div><h2>Var kan man köpa Pokémonkort?</h2><p>Här är <a href="/kopa-pokemonkort/">alla svenska butiker som säljer Pokémonkort</a>, på nätet och i din ort.</p><h2>Så funkar Packtown</h2><p>Packtown läser {ANTAL} svenska butiker flera gånger i timmen, dygnet runt. Du ser bara det som går att köpa just nu, med butikernas egna bilder och priser. Tryck på en vara för att se vilka som har den, vem som är billigast med frakten inräknad och hur fort den brukar ta slut.</p><p>Några länkar till butiker är annonslänkar, och då står det så. Handlar du via en sådan kan butiken ge Packtown en liten del. Du betalar samma pris, och det påverkar aldrig vilken butik som visas först.</p><p>Tryck på hjärtat på det du vill ha, så kan du skicka det som en <a href="/lista/">önskelista</a> till familj och vänner.</p><p id="hemskarm" hidden><button type="button" class="knapp gul">Lägg Packtown på hemskärmen</button></p>')
sida('lista','Önskelista med samlarkort | Packtown','Gör en önskelista med Pokémon, One Piece, Magic och andra samlarkort och skicka den till familj och vänner. De ser var allt finns i Sverige och vilken butik som är billigast.','Önskelista','',
 f'<h2>Så funkar önskelistan</h2><p>Tryck på hjärtat på det du önskar dig och dela länken. Den som får den ser vilka svenska butiker som har varje sak just nu, vad det kostar och vem som är billigast. Priserna är alltid färska när listan öppnas.</p><p>Listan ligger i själva länken. Den sparas inte hos Packtown och du behöver inget konto.</p><h2>Hitta något att önska dig</h2><div class="rad">{spellankar()}</div>',onska=True)
sida('forboka','Förhandsboka Pokémon, Magic, One Piece och andra kort | Packtown','Alla förhandsbokningar av samlarkort hos svenska butiker på ett ställe. Se vad som går att boka nu, vad det kostar, vilken butik som har det och när det släpps.','Förboka','',
 f'<h2>Så hittar Packtown förbokningarna</h2><p>Packtown läser förbokningshyllorna hos butikerna flera gånger i timmen och samlar det som går att boka, för Pokémon, Magic, One Piece och alla andra kortspel. Kort som inte släppts än hamnar här även när butiken skriver att de finns i lager.</p><p>Under Kommer snart står det som är på gång men inte går att boka just nu, eller som är fullbokat.</p><p>Tryck på Lägg i kalendern vid ett släpp, så påminner mobilen dig samma dag som det kommer.</p><h2>Finns i lager nu</h2><div class="rad">{spellankar()}</div>',forbok=True)
# Adresserna står i själva sidan, så att den som googlar hittar dem och så att de syns direkt. Sedan tar automater.js över.
_a=json.load(open(R+'vakt/automater.json',encoding='utf-8'))['platser'];_s=[p for p in _a if 'snart' not in p];_n=sum(p.get('antal',1) for p in _s);_o=len({p['ort'] for p in _s})
_l=collections.Counter(p['lan'] for p in _s)
AUTOMATER='<div class="astat">'+''.join(f'<h2>{esc(k)}</h2><ul>'+''.join(f'<li><b>{esc(p["namn"])}</b> {esc(p["adress"])}, {esc(p["postnr"])} {esc(p["ort"])}</li>' for p in sorted(_s,key=lambda p:(p['ort'],p['namn'])) if p['lan']==k)+'</ul>' for k,_ in _l.most_common())+'</div>'
sida('automater','Pokémonautomater i Sverige: karta och adresser | Packtown',f'{_n} automater med Pokémonkort och andra samlarkort i {_o} svenska orter. Se adress, karta och vägbeskrivning, och hitta den som är närmast dig.','Kortautomater','',
 f'<h2>Så håller Packtown koll på automaterna</h2><p>Varje adress är hämtad från den som äger automaten eller från stället där den står. Automater som vi inte kan bekräfta tar vi inte med. Några ägare visar vad som ligger i automaten just nu, och då läser Packtown det två gånger i timmen.</p><p>Din plats används bara i din egen webbläsare för att räkna ut avståndet. Den sparas inte och skickas inte till oss.</p><h2>Finns i lager i butikerna</h2><div class="rad">{spellankar()}</div>',automat=AUTOMATER)
# Kortbutiker nära dig: adresserna står i sidan, nara.js räknar avstånden.
_pl=json.loads(re.search(r'const PLATSER=(\[\[.*?\]\]);',_d['platser'],re.S).group(1));_ol=json.loads(re.search(r'const ORTLAGE=(\{.*?\});',_d['platser'],re.S).group(1))
_po=collections.defaultdict(list)
for x in _pl:_po[re.sub(r'^.*\d{3} ?\d{2} ','',x[2]).strip()].append(x)
NARAHTML='<div class="nstat">'+''.join(f'<h2>{esc(o)}</h2><ul>'+''.join(f'<li><b>{esc(re.sub(" butik$","",x[0]))}</b> {esc(x[2])}</li>' for x in sorted(_po[o]))+'</ul>' for o in sorted(_po,key=lambda o:(-len(_po[o]),o)))+'</div>'
ORTLANK=''.join(f'<a href="/kopa-pokemonkort/{slug(o)}/">{esc(o)}</a>' for o in sorted(_po,key=lambda o:(-len(_po[o]),o)) if len(_po[o])>=3 and o in _ol)+'<a href="/kopa-pokemonkort/">Alla sätt att köpa</a>'
sida('nara','Butiker med Pokémonkort nära dig | Packtown',f'Hitta närmaste butik som säljer Pokémonkort och andra samlarkort. {len(_pl)} butiker i {len(_po)} svenska orter, med adress, vägbeskrivning och vad som står i hyllan hos Webhallen, Åhléns, SF Bokhandeln och Lekia.','Kortbutiker nära dig','',
 f'<h2>Så vet Packtown vad som finns i hyllan</h2><p>Åhléns, Lekia, SF Bokhandeln och Webhallen visar lagret för varje butik, och det läser Packtown flera gånger i timmen. Kortbutikernas hyllor syns inte på nätet, så kolla med dem innan du åker.</p><p>Din plats används bara i din egen webbläsare för att räkna ut avståndet. Den sparas inte och skickas inte till oss. Kartdata © OpenStreetMap-bidragsgivare.</p><h2>Finns i lager på nätet</h2><div class="rad">{spellankar()}</div><h2>Köpa Pokémonkort i din ort</h2><div class="rad">{ORTLANK}</div>',nara=NARAHTML)
sida('centrering','Mät centreringen på ditt kort: klarar det PSA 10? | Packtown','Gratis centreringsmätare i mobilen. Lägg kortet i ramen och se direkt hur centrerat det är, till exempel 55/45, innan du betalar för gradering hos PSA eller CGC.','Centreringsmätare','',
 f'<h2>Vad betyder 55/45?</h2><p>Mätaren är gratis och du behöver inget konto. Siffrorna visar hur ramen delas mellan två sidor. 50/50 är helt jämnt. Vid 55/45 är den ena kanten lite bredare än den andra. Den sämsta av de två riktningarna räknas.</p><h2>Gränserna för de höga betygen</h2><p>PSA 10 och CGC Gem Mint 10 tillåter ungefär 55/45 på framsidan och 75/25 på baksidan. För PSA 9 räcker ungefär 60/40 fram och 90/10 bak. Företagen kan ändra sina gränser, så kolla deras egna sidor innan du skickar in.</p><h2>Det här kan mätaren inte se</h2><p>Hörn, kanter och yta avgör också betyget, och små repor syns sällan på en bild. Mätaren lovar därför aldrig ett betyg. Kort utan ram går inte att mäta.</p><p>Bilden räknas på i din egen webbläsare och skickas inte till Packtown. Packtown är fristående från PSA och CGC.</p><h2>Skydda kortet</h2><div class="rad">{tillankar()}</div>',mat=True)
_km=lambda a,b:(((a[0]-b[0])*111.2)**2+((a[1]-b[1])*111.2*__import__('math').cos(a[0]*.01745))**2)**.5
ORTER=[o for o in sorted(_po,key=lambda o:(-len(_po[o]),o)) if len(_po[o])>=3 and o in _ol]
ortlankar=lambda utom=None,l=None:''.join(f'<a href="/kopa-pokemonkort/{slug(o)}/">{esc(o)}</a>' for o in (l or ORTER) if o!=utom)
def smulor(*l):return '<script type="application/ld+json">'+json.dumps({'@context':'https://schema.org','@type':'BreadcrumbList','itemListElement':[{'@type':'ListItem','position':i+1,'name':n,'item':'https://packtown.se/'+p} for i,(n,p) in enumerate(l)]},ensure_ascii=False)+'</script>'
_kedja=collections.Counter(bnamn(x[0]) for x in _pl);_hem={}
for x in json.load(open(R+'vakt/butiker.json',encoding='utf-8')):_hem.setdefault(bnamn(x['namn']),re.sub(r'^(https?://[^/]+).*$',r'\1/',x.get('hem') or x['url']))
_natet=sorted({bnamn(x['butik']) for x in v},key=str.lower)
GUIDE=f'''<p class="svar">Du kan köpa Pokémonkort i leksaksbutiker, hos {esc(och([k for k,n in _kedja.most_common(6) if n>=5]))}, i kortbutiker och på nätet. Packtown följer {len(_natet)} svenska butiker som säljer Pokémonkort och visar vad de har i lager just nu och vem som är billigast.</p>
<h2>I en butik nära dig</h2><p>Vi har samlat {len(_pl)} butiker i {len(_po)} orter. Välj din ort, eller se <a href="/nara/">vilken butik som är närmast dig</a>.</p><div class="rad">{ortlankar()}</div>
<h2>På nätet</h2><p>De här svenska butikerna har haft Pokémonkort i lager den senaste tiden.</p><ul class="butiker">'''+''.join(f'<li><a href="{esc(_hem.get(n,"/"))}">{esc(n)}</a></li>' for n in _natet)+f'''</ul>
<h2>I en automat</h2><p>Det finns också automater som säljer Pokémonkort. Här är <a href="/automater/">karta och adresser till dem</a>.</p>'''
sida('kopa-pokemonkort','Var kan man köpa Pokémonkort? Butiker i Sverige | Packtown',f'Här kan du köpa Pokémonkort i Sverige: {len(_natet)} butiker på nätet och {len(_pl)} fysiska butiker i {len(_po)} orter. Se vad som finns i lager just nu och vem som är billigast.','Var kan man köpa Pokémonkort?','',
 f'''<h2>Vilken sorts paket ska jag välja?</h2><p><b>Booster</b> är ett litet paket med slumpade kort. Engelska brukar ha 10 kort och japanska 5. Det är det billigaste sättet att börja.</p><p><b>Elite Trainer Box</b> är en låda med flera boosterpaket, plastfickor till korten och tärningar. Den passar bra som present.</p><p><b>Booster box</b> är en hel låda med boosterpaket, oftast 36 engelska eller 30 japanska. Det blir ofta billigast per paket.</p><p><b>Färdig kortlek</b> är rätt om någon vill spela, för där går korten att använda direkt.</p>
<h2>Vilken butik är billigast?</h2><p>Det skiftar från vara till vara och ändras ofta. Samma låda kan kosta dubbelt så mycket i en butik som i en annan. <a href="/lager/pokemon/">Jämför priset på Pokémonkort</a> innan du köper, och lägg flera varor i <a href="/korgen/">korgen</a> för att få med frakten.</p>
<h2>Hur undviker jag falska kort?</h2><p>Köp oöppnade paket från en butik du kan kontakta. Var försiktig om priset är mycket lägre än hos alla andra, om texten på paketet är felstavad eller om trycket är suddigt.</p>
<h2>Kortet är slut överallt, vad gör jag?</h2><p>Nya lådor säljer ofta slut fort. Med den kostnadsfria <a href="/testa/">appen Packtown</a> får du en notis när det fylls på. Du kan också se vad som går att <a href="/forboka/">förhandsboka</a>.</p>
<h2>Välj ett Pokémonset</h2><div class="rad">{lankar(None,24)}<a href="/lager/pokemon/">Alla Pokémonkort</a></div>''','pokemon',guide=GUIDE,ld=smulor(('Packtown',''),('Var kan man köpa Pokémonkort?','kopa-pokemonkort/')))
_hylla={'Webhallen','Åhléns','Lekia','SF Bokhandeln'}
for o in ORTER:
    l=sorted(_po[o]);kedj=sorted({bnamn(x[0]) for x in l},key=str.lower);auto=[p for p in _s if p['ort']==o];nara_=sorted((_km(_ol[o],_ol[q]),q) for q in _po if q!=o and q in _ol);nara_=[q for k,q in nara_ if k<45][:5];syns=[k for k in kedj if k in _hylla]
    G=f'''<p class="svar">Packtown känner till {len(l)} butiker i {esc(o)} som säljer Pokémonkort: {esc(och(kedj))}. Här är adresserna.</p><ul class="adresser">'''+''.join(f'<li><b>{esc(bnamn(x[0]))}</b> {esc(x[2])} <a href="https://www.google.com/maps/search/?api=1&amp;query={esc(__import__("urllib.parse").parse.quote(bnamn(x[0])+", "+x[2]))}" rel="nofollow">Visa vägen</a></li>' for x in l)+'</ul>'
    if syns:G+=f'<h2>Se vad som står i hyllan</h2><p>{esc(och(syns))} visar lagret för varje butik. Det läser Packtown flera gånger i timmen, så <a href="/nara/">kolla vad som finns i {esc(o)} just nu</a> innan du åker.</p>'
    if auto:G+=f'<h2>Automater i {esc(o)}</h2><ul class="adresser">'+''.join(f'<li><b>{esc(p["namn"])}</b> {esc(p["adress"])}, {esc(p["postnr"])} {esc(p["ort"])}</li>' for p in auto)+'</ul>'
    if nara_:G+=f'<h2>Fler butiker i närheten</h2><p>'+', '.join(f'<b>{esc(q)}</b>: {esc(och(sorted({bnamn(x[0]) for x in _po[q]},key=str.lower)))}' for q in nara_)+'.</p>'
    sida('kopa-pokemonkort/'+slug(o),f'Köpa Pokémonkort i {o}: {len(l)} butiker med adress | Packtown',f'Här kan du köpa Pokémonkort i {o}: {och(kedj)}. Adresser, vägbeskrivning och vad som finns i lager just nu.',f'Köpa Pokémonkort i {esc(o)}','',
     f'<h2>Beställ hem i stället</h2><p>Är det slut i hyllan har ofta någon av de {len(_natet)} svenska nätbutikerna kvar det. <a href="/kopa-pokemonkort/">Se var man kan köpa Pokémonkort</a>.</p><h2>Andra orter</h2><div class="rad">{ortlankar(o)}</div>','pokemon',guide=G,ld=smulor(('Packtown',''),('Var kan man köpa Pokémonkort?','kopa-pokemonkort/'),(o,f'kopa-pokemonkort/{slug(o)}/')))
print(len(ORTER),'orter')
_n=open('nara.js',encoding='utf-8').read();assert '/*PLATSER*/[]' in _n and '/*ORTER*/{}' in _n
# Bara orter som har en butik inom fyra mil går att välja.
_av=lambda a,b:((a[0]-b[3])*111.2)**2+((a[1]-b[4])*111.2*__import__('math').cos(a[0]*.01745))**2
open(f'{UT}/nara.js','w',encoding='utf-8').write(_n.replace('/*PLATSER*/[]',json.dumps(_pl,ensure_ascii=False,separators=(',',':'))).replace('/*ORTER*/{}',json.dumps({k:v for k,v in _ol.items() if min(_av(v,x) for x in _pl)<1600},ensure_ascii=False,separators=(',',':'))))
sida('korgen','Korgen: hela köpet billigast med frakt | Packtown',f'Lägg korten i korgen, så räknar Packtown ut vilka av {ANTAL} svenska butiker som blir billigast för hela köpet, med frakten inräknad.','Korgen','',
 f'<h2>Så räknar korgen</h2><p>Packtown jämför hur köpet kan delas upp mellan butikerna och lägger på frakten som butikerna skriver på sina egna sidor, även när den blir fri över en viss summa. Frakten kollas en gång om dagen. Visar en butik den först i kassan står det så, i stället för en gissning.</p><p>Du handlar och betalar hos butikerna. Det du lägger i korgen sparas bara i din egen webbläsare.</p>',korg=True)
_t=json.load(open(sys.argv[4] if len(sys.argv)>4 else '/tmp/d/tillbehor.json',encoding='utf-8'));_tb=len(_t['butiker'])
sida('tillbehor','Sleeves, toploaders, pärmar och akrylboxar: jämför pris | Packtown',f'Se allt som skyddar dina samlarkort hos {_tb} svenska butiker: akrylboxar, sleeves, toploaders, pärmar, deckboxar och spelmattor. Bilder, priser och vem som är billigast.','Tillbehör','',
 f'<h2>Så jämförs tillbehören</h2><p>Packtown läser tillbehören hos {_tb} svenska butiker ungefär en gång i timmen och visar bara det som går att köpa. Säljer flera butiker exakt samma vara, som Ultra Pros toploaders i 25-pack, står de på en rad med den billigaste först.</p><p>Lägg tillbehören i korgen tillsammans med korten, så räknar den ut vilka butiker som blir billigast för allt, med frakten inräknad.</p><p>Några länkar till butiker är annonslänkar, och då står det så. Handlar du via en sådan kan butiken ge Packtown en liten del. Du betalar samma pris.</p><h2>Välj sort</h2><div class="rad">{tillankar()}</div><h2>Finns i lager bland korten</h2><div class="rad">{spellankar()}</div>',till=True)
OMTILL={'akryl':('Akrylboxar för Pokémon, One Piece och andra kort','En akrylbox skyddar en oöppnad låda mot stötar, damm och solljus. Kolla vilken modell den passar innan du beställer: engelska och japanska booster boxar har olika mått, och nyare booster bundles är högre än de gamla.','akrylskydd för Elite Trainer Box, booster box, booster bundle och UPC'),
 'sleeves':('Sleeves till Pokémonkort och andra samlarkort','Penny sleeves är tunna och räcker för att lägga kortet i en toploader. Ska du spela med korten passar tåligare sleeves i storleken standard, 63 × 88 mm. Japanska kort som Yu-Gi-Oh! är mindre och behöver sleeves i japansk storlek.','penny sleeves, Dragon Shield, Katana och fler'),
 'toploader':('Toploaders och hårda kortskydd','En vanlig toploader på 35 pt passar de flesta Pokémonkort. Lägg alltid kortet i en penny sleeve först. Tjockare kort behöver ett skydd med högre pt.','toploaders, One-Touch och semi-rigids'),
 'parm':('Pärmar till samlarkort','En pärm med 9 fickor per sida är vanligast. Har du korten i toploaders behöver du en pärm som är gjord för toploaders.','pärmar med 4, 9 och 12 fickor, toploader-pärmar och plastfickor'),
 'deckbox':('Deckboxar till kortlekar','Siffran på boxen, som 80+ eller 100+, säger hur många kort med dubbla sleeves som brukar få plats. Till Commander behöver du minst 100.','deckboxar från Ultimate Guard, Gamegenic, Ultra Pro och Dragon Shield'),
 'matta':('Spelmattor till kortspel','De flesta spelmattor är ungefär 61 × 35 cm och passar en spelare.','spelmattor för Pokémon, Magic, One Piece och Riftbound'),
 'forvaring':('Förvaring för samlarkort och graderade kort','Här finns kortlådor i papp och plast, skydd och väskor för graderade kort, och påsar som håller ihop set.','kortlådor, slabskydd och team bags')}
for g,n in TILL.items():
    h,om,vad=OMTILL[g]
    sida('tillbehor/'+slug(n),f'{h}: jämför pris | Packtown',f'Jämför {vad} hos svenska butiker. Se bilder, priser och vem som är billigast just nu.',esc(n),'',
     f'<h2>Bra att veta</h2><p>{esc(om)}</p><p>Priserna är butikernas egna och utan frakt. Lägg det du vill ha i korgen, så räknas frakten in.</p><h2>Fler tillbehör</h2><div class="rad">{tillankar(n)}<a href="/tillbehor/">Alla tillbehör</a></div>',g,till=True)
# ---- Appens skärm i webbläsaren ----
_i=open(R+'app/src/main/assets/index.html',encoding='utf-8').read();_lj=open('lager/lager.js',encoding='utf-8').read()
def _byt(a,b,n=1):
    global _i
    assert _i.count(a)>=1 if n is None else _i.count(a)==n,(a[:80],_i.count(a));_i=_i.replace(a,b)
_byt('url(anton.woff)','url(/anton.woff)',None);_byt('url(roboto.woff)','url(/roboto.woff)',None) if 'url(roboto.woff)' in _i else None
for f in('korg.js','forboka.js','automater.js','lista.js','tillbehor.js','centrera.js','dagar.js'):_byt(f'<script src="{f}">',f'<script src="/{f}">')
_byt("s.src='maskot.js'","s.src='/maskot.js'")
_byt('<title>Packtown</title>\n<meta name="viewport" content="width=device-width,initial-scale=1">','<title>Packtown: Pokémonkort och andra samlarkort i lager just nu</title>\n<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover"><meta name="description" content="'+esc(f'Se bilder och priser på allt som finns i lager hos {ANTAL} svenska butiker. Pokémon, One Piece, Magic, hockeykort, fotbollskort och fler. Se vad som precis fyllts på och vem som är billigast.')+'">'
 '<meta name="theme-color" content="#000000"><meta name="apple-mobile-web-app-capable" content="yes"><meta name="mobile-web-app-capable" content="yes"><meta name="apple-mobile-web-app-title" content="Packtown"><meta name="apple-mobile-web-app-status-bar-style" content="black">'+HUVUD.strip()+
 '<link rel="icon" type="image/png" href="/img/ikon.png"><link rel="apple-touch-icon" href="/img/ikon-192.png"><link rel="manifest" href="/manifest.json"><link rel="preconnect" href="https://raw.githubusercontent.com" crossorigin>')
_byt('</style></head>','''.webb .fot,.webb #tyst,.webb #jaktbara,.webb #tipsval,.webb #typhjalp{display:none}
.radtva select{font-size:16px}nav{padding-bottom:env(safe-area-inset-bottom)}.webb #valbild{display:none!important}.webb #spelval{flex-wrap:nowrap;overflow-x:auto;scrollbar-width:none}.webb #spelval button{flex:none}#hem{padding-bottom:calc(96px + env(safe-area-inset-bottom))}
#somapp{display:flex;align-items:center;gap:12px;margin:16px 20px 0;padding:12px 6px 12px 12px;border-radius:16px;background:var(--yta)}#somapp[hidden]{display:none}#somapp img{width:46px;height:46px;border-radius:11px;flex:none}#somapp div{flex:1}#somapp b{display:block;line-height:1.25}#somapp span{display:block;color:var(--dov);font-size:15px;line-height:1.35;margin-top:2px}
#somapp .ja{flex:none;min-height:44px;padding:0 16px;border-radius:12px;background:var(--gul);color:#000;font-weight:700}#somapp .nej{flex:none;width:44px;height:44px;font-size:26px;line-height:1;color:var(--dov)}
#valbak{display:block;margin:0 0 8px;min-height:44px;padding:0 16px;border-radius:12px;background:#000;color:#fff;font-weight:700}
#webbfot{padding:44px 20px 20px;color:var(--dov);font-size:15px;line-height:1.5}#webbfot h2{padding:0;margin:30px 0 10px;color:#fff}#webbfot h2:first-child{margin-top:0}#webbfot p{margin:0 0 10px}#webbfot a{color:#fff}#webbfot .rad{display:flex;flex-wrap:wrap;gap:9px}#webbfot .rad a{display:inline-flex;align-items:center;min-height:44px;padding:0 14px;border:2px solid var(--linje);border-radius:12px;text-decoration:none;font-weight:600}
.fkalval{display:flex;flex-wrap:wrap;gap:0 10px}
</style></head>''')
_byt('<body>','<body class="webb">')
_byt('så plingar det när en butik där fyller på.','så visar vi vad som finns nära dig.')
_byt('<main id="val" hidden>\n  <div class="gulyta"><div class="mitt">','<main id="val" hidden>\n  <div class="gulyta"><div class="mitt"><button id="valbak">Tillbaka</button>')
_byt('<div id="f-drops">','<div id="f-drops"><div id="somapp" hidden><img src="/img/ikon-192.png" alt="" width="46" height="46"><div><b></b><span></span></div><button class="ja" hidden></button><button class="nej" aria-label="Göm">×</button></div>')
_fotset=''.join(f'<a href="/lager/{slug(x)}/" data-set="{esc(x)}">{esc(x)}</a>' for x in sett[:24])
_byt('<div id="fler"></div></section></div>',f'''<div id="fler"></div></section>
<section id="webbfot"><h2>Välj ett Pokémonset</h2><div class="rad">{_fotset}</div><h2>Välj kortspel</h2><div class="rad">{spellankar()}</div>
<h2>Så funkar Packtown</h2><p>Packtown läser {ANTAL} svenska butiker flera gånger i timmen, dygnet runt. Du ser bara det som går att köpa just nu, med butikernas egna bilder och priser.</p><p>Några länkar till butiker är annonslänkar, och då står det så. Handlar du via en sådan kan butiken ge Packtown en liten del. Du betalar samma pris, och det påverkar aldrig vilken butik som visas först.</p>
<p><a href="/kopa-pokemonkort/">Var kan man köpa Pokémonkort?</a> <a href="/lista/">Önskelista</a>, <a href="/nara/">kortbutiker i Sverige</a>, <a href="/#centrering">centreringsmätare</a>, <a href="/appen/">om appen</a> och <a href="/appen/#integritet">integritetspolicy</a>.</p><p>Packtown är fristående och inte kopplad till butikerna eller till någon som gör samlarkort, som The Pokémon Company, Bandai, Wizards of the Coast, Topps, Panini eller Upper Deck.</p></section></div>''')
_ann=re.search(r"const ANNONS=.*\nconst annons=.*",_lj).group(0);_t=open('telefon.js',encoding='utf-8').read()
for a,b in(('//ANNONS',_ann),('@ALLASPEL@',','.join(SPEL)),('@MEJL@',re.search(r"'MEJL':'([^']+)'",open('bygg.py',encoding='utf-8').read()).group(1))):assert a in _t,a;_t=_t.replace(a,b)
_byt('<script>{\n','<script>\n'+_t+'</script><script>{\n')
_byt('</body></html>','<script src="/rakna.js" defer></script></body></html>')
os.makedirs(f'{UT}/app',exist_ok=True);open(f'{UT}/app/index.html','w',encoding='utf-8').write(_i)
os.makedirs(f'{UT}/lager',exist_ok=True)
open(f'{UT}/lager/index.html','w',encoding='utf-8').write('<!DOCTYPE html><html lang="sv"><head><meta charset="utf-8"><title>Packtown</title><link rel="canonical" href="https://packtown.se/"><script>location.replace("/"+location.search)</script><meta http-equiv="refresh" content="0;url=/"></head><body><p><a href="/">Till Packtown</a></p></body></html>\n')
json.dump({'name':'Packtown','short_name':'Packtown','description':'Samlarkort i lager i svenska butiker','start_url':'/?fran=hemskarm','scope':'/','display':'standalone','background_color':'#ffd500','theme_color':'#ffd500','lang':'sv','icons':[{'src':'/img/ikon-192.png','sizes':'192x192','type':'image/png'},{'src':'/img/ikon-512.png','sizes':'512x512','type':'image/png'},{'src':'/img/ikon-mask.png','sizes':'512x512','type':'image/png','purpose':'maskable'}]},open(f'{UT}/manifest.json','w',encoding='utf-8'),ensure_ascii=False)
SPORTSIDA={'hockey':('Hockeykort','hockeykort från Upper Deck, SportZoo och O-Pee-Chee','NHL, SHL och PWHL','Young Guns-korten sitter i Upper Deck Series 1, Series 2 och Extended. Hobby box har fler chanser till specialkort än retail och blaster, och kostar därför mer.'),
 'fotboll':('Fotbollskort','fotbollskort från Topps, Panini och Futera','Champions League, Premier League, VM och svenska lag','Match Attax och Adrenalyn XL är gjorda för att samla och spela med och kostar minst. Topps Chrome, Merlin och Prizm är samlarserier med numrerade kort och autografer.'),
 'sport':('Andra sportkort','kort för basket, NFL, Formel 1, baseball, tennis, golf, WWE och UFC','basket, amerikansk fotboll, Formel 1 och fler sporter','Football på en amerikansk box betyder oftast NFL, inte fotboll. Kolla årtalet: 2026 är NFL, 2025/26 är vanlig fotboll.')}
for g,n in SPEL.items():
    if g in SPORTSIDA:
        k,vad,ligor,tips=SPORTSIDA[g]
        sida('lager/'+slug(n),(f'{k} i lager: jämför pris i svenska butiker | Packtown' if g!='sport' else 'Basketkort, NFL, F1 och andra sportkort i lager | Packtown'),f'Se vilka svenska butiker som har {vad} i lager just nu och vem som är billigast. Hobby box, blaster, paket och tins.',f'{k} i lager','',
         f'<h2>Om {esc(k.lower())} i svenska butiker</h2><p>Här samlas oöppnade boxar, paket och tins för {esc(ligor)}. Butikerna kollas flera gånger i timmen, dygnet runt, och sidan visar bara det som går att köpa när du öppnar den. Samma box hos flera butiker visas på en rad, billigast först.</p><p>{esc(tips)}</p><p>Priserna är butikernas egna och utan frakt.</p>{finns([x for x in sv if x.get("spel")==g],k.lower())}<h2>Fler samlarkort</h2><div class="rad">{spellankar(n)}<a href="/">Allt i lager</a></div>',g);continue
    if g=='ovriga':  # ingen säger "Fler kortspel i lager", här står spelens namn
        sida('lager/'+slug(n),'Altered, Sorcery, Hololive och fler kortspel i lager | Packtown','Se vilka svenska butiker som har Altered, Sorcery, Hololive, Shadowverse, Cardfight Vanguard, KeyForge och andra mindre kortspel i lager just nu.','Fler kortspel i lager','',
         f'<h2>Kortspelen på den här sidan</h2><p>Altered, Sorcery, Hololive, Shadowverse, Cardfight Vanguard, UniVersus, Battle Spirits, MetaZoo, KeyForge, Kayou och andra som få butiker har. Priserna är butikernas egna och utan frakt.</p><h2>De stora kortspelen</h2><div class="rad">{spellankar(n)}<a href="/">Allt i lager</a></div>',g);continue
    jamfor='Samma vara hos flera butiker visas på en rad, billigast först.' if g=='pokemon' else 'Japanska och engelska lådor kostar olika mycket. Därför jämförs priset bara när butiken skrivit ut språket.' if g=='onepiece' else 'Samma vara hos flera butiker visas på en rad, billigast först. Är det osäkert om två varor är samma står de var för sig.'
    k=n+'kort' if g=='pokemon' else n
    sida('lager/'+slug(n),f'{k} i lager: jämför pris i svenska butiker | Packtown',f'Se vilka svenska butiker som har {k} i lager just nu och vem som är billigast. Booster, booster box, Elite Trainer Box och lekar, med butikernas egna priser.' if g=='pokemon' else f'Se vilka svenska butiker som har {n} i lager just nu. Booster, booster box och lekar, med butikernas egna priser.',f'{k} i lager','',
     f'<h2>Om {esc(n)} i svenska butiker</h2><p>Butikerna kollas flera gånger i timmen, dygnet runt, och sidan visar bara det som går att köpa när du öppnar den. {jamfor}</p><p>Priserna är butikernas egna och utan frakt.</p>{finns(v if g=="pokemon" else [x for x in sv if x.get("spel")==g],k)}<h2>Fler kortspel</h2><div class="rad">{spellankar(n)}<a href="/">Allt i lager</a></div>',g)
for s in sett:
    t=[TYP[k] for k,_ in collections.Counter(x['typ'] for x in c[s]).most_common() if k in TYP];sp=[SPR[k] for k,_ in collections.Counter(x['sprak'] for x in c[s]).most_common() if k in SPR]
    sida('lager/'+slug(s),f'Pokémon {s} i lager: jämför pris | Packtown',f'Se vilka svenska butiker som har Pokémon {s} i lager just nu och vem som är billigast. Uppdateras flera gånger i timmen.',esc(f'{s} i lager'),s,
     f'<h2>Om {esc(s)} i svenska butiker</h2><p>Packtown följer {esc(s)} som {esc(och(t))}{", på "+och(sp) if sp else ""}. Butikerna kollas flera gånger i timmen, dygnet runt, och sidan visar bara det som går att köpa när du öppnar den.</p><p>Priserna är butikernas egna och utan frakt, så räkna med frakten innan du väljer den billigaste.</p>{finns(c[s],s)}<h2>Fler set</h2><div class="rad">{lankar(s,18)}<a href="/">Allt i lager</a></div>')
for f in('lager.js','lager.css'): shutil.copy('lager/'+f,f'{UT}/lager/'+f)
_m=re.search(r"'MEJL':'([^']+)'",open('bygg.py',encoding='utf-8').read()).group(1);_l=open(f'{UT}/lager/lager.js',encoding='utf-8').read().replace('@MEJL@',_m);open(f'{UT}/lager/lager.js','w',encoding='utf-8').write(_l)
for f in('maskot.js','rakna.js','korg.js','forboka.js','automater.js','lista.js','tillbehor.js','centrera.js','dagar.js'): shutil.copy(f,f'{UT}/{f}')
open(f'{UT}/lager/lager.css','a').write(open('rarefinds.css').read())
# Butikernas adresser till räknaren, så att klicken kan räknas per butik.
_bh={}
for b in json.load(open('../vakt/butiker.json',encoding='utf-8'))+json.load(open('../vakt/spelbutiker.json',encoding='utf-8')):
    for u in(b.get('hem'),b.get('url')):
        h=re.sub(r'^www\.','',re.sub(r'^https?://([^/]+).*$',r'\1',u or ''))
        if '.' in h and b.get('namn') and not re.search(r'[^a-z0-9.-]',h):_bh.setdefault(h,re.sub(' butik$','',b['namn']))
_rk=open(f'{UT}/rakna.js',encoding='utf-8').read();assert '/*BUTIKER*/{}' in _rk
open(f'{UT}/rakna.js','w',encoding='utf-8').write(_rk.replace('/*BUTIKER*/{}',json.dumps({h:1 for h in _bh},separators=(',',':'))))
_sf=open('siffror/index.html',encoding='utf-8').read();os.makedirs(f'{UT}/siffror',exist_ok=True)
SIFFROR=_sf.replace('/*BUTIKER*/{}',json.dumps({h.replace('.','_'):n for h,n in _bh.items()},ensure_ascii=False,separators=(',',':')))
open(f'{UT}/siffror/index.html','w',encoding='utf-8').write(SIFFROR)
idag=datetime.date.today().isoformat()
open(f'{UT}/sitemap.xml','w').write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'+''.join(f'<url><loc>https://packtown.se/{p}</loc><lastmod>{idag}</lastmod></url>\n' for p in ['','appen/','forboka/','nara/','automater/','testa/','korgen/','lista/','tillbehor/','centrering/','kopa-pokemonkort/']+[f'kopa-pokemonkort/{slug(o)}/' for o in ORTER]+[f'tillbehor/{slug(n)}/' for n in TILL.values()]+[f'lager/{slug(n)}/' for n in SPEL.values()]+[f'lager/{slug(s)}/' for s in sett])+'</urlset>\n')
open(f'{UT}/robots.txt','w').write('User-agent: *\nAllow: /\nSitemap: https://packtown.se/sitemap.xml\n')
json.dump([[s,slug(s)] for s in sett],open('sett.json','w'),ensure_ascii=False)
