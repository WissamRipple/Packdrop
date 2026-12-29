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
def sida(path,titel,besk,h1,sett_,mer,spel='',korg=False,forbok=False,automat='',onska=False,till=False):
    start=not path;os.makedirs(f'{UT}/{path}',exist_ok=True);adr='https://packtown.se/'+(path+'/' if path else '')
    meta=HUVUD.replace('"inLanguage":"sv-SE"}','"inLanguage":"sv-SE","potentialAction":{"@type":"SearchAction","target":"https://packtown.se/?sok={ord}","query-input":"required name=ord"}}') if start else f'<meta property="og:type" content="website"><meta property="og:locale" content="sv_SE"><meta property="og:url" content="{adr}"><meta property="og:image" content="https://packtown.se/img/delning.jpg"><link rel="canonical" href="{adr}">'
    meta=re.sub(r'<meta property="og:(title|description)"[^>]*>\n?','',meta)
    open(f'{UT}/{path+"/" if path else ""}index.html','w',encoding='utf-8').write(f'''<!DOCTYPE html>
<html lang="sv"><head><meta charset="utf-8">
<title>{esc(titel)}</title>
<meta name="description" content="{esc(besk)}">
<meta name="viewport" content="width=device-width,initial-scale=1"><meta name="theme-color" content="#ffd500"><meta name="4482a12799d1fee" content="b14659c6f9f7049a540e5d55d80b4f14" />
<meta property="og:title" content="{esc(titel)}"><meta property="og:description" content="{esc(besk)}">
{meta}
<link rel="icon" type="image/png" href="/img/ikon.png"><link rel="apple-touch-icon" href="/img/ikon.png"><link rel="manifest" href="/manifest.json"><link rel="search" type="application/opensearchdescription+xml" title="Packtown" href="/sok.xml"><link rel="preconnect" href="https://raw.githubusercontent.com" crossorigin><link rel="preload" href="/anton.woff" as="font" type="font/woff" crossorigin>
{GAMLA if start else ''}<link rel="stylesheet" href="/lager/lager.css">
</head><body data-set="{esc(sett_)}" data-spel="{spel}"{' data-start' if start else ''}{' data-korg' if korg else ''}{' data-forbok' if forbok else ''}{' data-automat' if automat else ''}{' data-onska' if onska else ''}{' data-till' if till else ''}>
<header class="paket" id="paket"><div class="mitt"><nav aria-label="Meny"><a href="/" aria-label="Packtown, startsidan">{LOGGA}</a>{'' if start else '<a href="/" class="allt">Allt i lager</a>'}<a href="/forboka/"{' aria-current="page"' if forbok else ''}>Förboka</a><a href="/tillbehor/"{' aria-current="page"' if till else ''}>Tillbehör</a><a href="/automater/"{' aria-current="page"' if automat else ''}>Automater</a><a href="/korgen/"{' aria-current="page"' if korg else ''}>Korgen<b class="korgantal" hidden></b></a><a href="/appen/">Appen</a></nav>
<h1>{h1}</h1>
<form id="sokform" role="search" action="/"><svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="10.500" cy="10.500" r="7"/><path d="M16 16l5.500 5.500"/></svg><input id="sok" name="sok" type="search" enterkeyhint="search" placeholder="{'Sök i '+esc(sett_) if sett_ else ('Sök sleeves, toploaders, akrylbox' if not spel else 'Sök bland '+TILL[spel].lower()) if till else 'Sök bland '+SPEL[spel] if spel else 'Sök kort, set eller butik'}" aria-label="Sök bland kort i lager" autocomplete="off" autocapitalize="off" spellcheck="false" maxlength="80"></form></div></header>
<main class="mitt"><p id="lage">Hämtar lagret från butikerna.</p>
{'<section id="mina" class="hylla" hidden></section><section id="senast" class="hylla" hidden></section><section id="fynd" class="hylla" hidden></section>' if start else ''}
{'<section id="korg"></section>' if korg else ''}{'<section id="forbok"></section>' if forbok else ''}{'<section id="automater">'+automat+'</section>' if automat else ''}{'<section id="onska"></section>' if onska else ''}<section id="allt">{'<a id="tilltraff" hidden></a><h2 id="alltrubrik">Allt i lager</h2>' if start else ''}<p id="menade" aria-live="polite" hidden></p>
<div id="verktyg" hidden><div class="rad" id="spel"></div><div class="rad" id="valen"><select id="typ" aria-label="Typ av vara"></select><select id="sprak" aria-label="Språk"></select><select id="ordning" aria-label="Ordning"><option value="butiker">Populärast</option><option value="kr">Lägst pris</option><option value="dyr">Högst pris</option><option value="rabatt">Mest rabatt</option></select></div><p id="antal" aria-live="polite"></p></div>
<div id="lista" class="rutnat"></div><button id="fler" type="button" hidden></button>
<noscript><p class="tom">Sidan behöver JavaScript för att hämta lagret.</p></noscript></section></main>
<section class="larm"><div class="mitt"><div><h2>Få en notis när det fylls på</h2><p>Appen Packtown säger till så fort {'<b>'+esc(sett_)+'</b> ' if sett_ else esc(SPEL[spel])+' ' if spel in SPEL else 'kortet du jagar '}kommer in hos en svensk butik. Gratis, för Android.</p></div><a class="knapp" href="/testa/">Bli testare</a></div></section>
<section class="mitt fakta" style="padding-bottom:56px">{mer}</section>
{RARE}<footer><div class="mitt"><p>Uppgifterna läses från butikernas egna sidor och kan ha ändrats. Kolla alltid pris och lager hos butiken innan du beställer.</p><p>Packtown är fristående och inte kopplad till butikerna eller till någon som gör samlarkort, som The Pokémon Company, Bandai, Bushiroad eller Wizards of the Coast. <a href="/appen/#integritet">Integritetspolicy</a></p></div></footer>
<dialog id="blad" aria-labelledby="bladnamn"></dialog><div id="sagt" role="status" hidden></div>
{BOSSE}<script src="/korg.js"></script>{'<script src="/forboka.js"></script>' if forbok else ''}{'<script src="/automater.js"></script>' if automat else ''}{'<script src="/lista.js"></script>' if onska else ''}<script src="/tillbehor.js"></script><script src="/lager/lager.js"></script><script src="/maskot.js" defer></script><script src="/rakna.js" defer></script></body></html>
''')
GAMLA='''<script>/* Allt om appen bor på /appen/. Gamla länkar som packtown.se/#testa ska fortsätta fungera. */
{const gammal=()=>{if(location.hash==='#testa')return location.replace('/testa/');if(/^#(nara|fragor|integritet|spana|butiker|film|sa-funkar-den|rarefinds)$/.test(location.hash))location.replace('/appen/'+location.hash)};gammal();addEventListener('hashchange',gammal)}</script>
'''
BOSSE='''<script>{let i=0;const sedan=t=>{const m=Math.max(1,Math.round((Date.now()-t)/6e4));return m<60?m+' min':Math.round(m/60)+' tim'};
window.BOSSE={ytor:'#sokform,h1,h2:not(.korgen h2,.fbok h2,.amat h2,#onska h2),.larm,.vanner,footer',repliker:['Tjena! Bosse heter jag. Kul att du kollar Packtown.',
 ()=>{const l=(window.LARM?.larm||[]).filter(x=>x.butik!=='Packtown'&&!x.forbok&&x.varor?.length&&Date.now()-x.tid<864e5),x=l[i++%l.length];return x?`${x.varor[0].namn} fylldes på för ${sedan(x.tid)} sedan. ${x.butik}.`:null},
 'Tryck på hjärtat på det du vill ha, så ligger det överst nästa gång.','Ser du kort i en butik? Tipsa i appen, så hinner fler dit.','Ja, jag är öppnad. Nej, du får inte se vad jag drog.']}}</script>
'''
shutil.rmtree(f'{UT}/lager',ignore_errors=True)
ANTAL=len([x for x in json.load(open(R+'vakt/butiker.json',encoding='utf-8')) if x['typ'] not in ('webhallenhus','lekiahus','sfhus')])
sida('','Packtown: samlarkort i lager just nu i svenska butiker',f'Se bilder och priser på allt som finns i lager hos {ANTAL} svenska butiker. Pokémon, One Piece, Magic, Lorcana och fler. Se vad som precis fyllts på och vem som är billigast.','<span>Kolla Packtown</span> först','',
 f'<h2>Välj kortspel</h2><div class="rad">{spellankar()}</div><h2>Skydda korten</h2><div class="rad">{tillankar()}</div><h2>Välj ett Pokémonset</h2><div class="rad">{lankar()}</div><h2>Så funkar Packtown</h2><p>Packtown läser {ANTAL} svenska butiker flera gånger i timmen, dygnet runt. Du ser bara det som går att köpa just nu, med butikernas egna bilder och priser. Tryck på en vara för att se vilka som har den och vem som är billigast.</p><p>Några länkar till butiker är annonslänkar, och då står det så. Handlar du via en sådan kan butiken ge Packtown en liten del. Du betalar samma pris, och det påverkar aldrig vilken butik som visas först.</p><p>Tryck på hjärtat på det du vill ha, så kan du skicka det som en <a href="/lista/">önskelista</a> till familj och vänner.</p><p id="hemskarm" hidden><button type="button" class="knapp gul">Lägg Packtown på hemskärmen</button></p>')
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
os.makedirs(f'{UT}/lager',exist_ok=True)
open(f'{UT}/lager/index.html','w',encoding='utf-8').write('<!DOCTYPE html><html lang="sv"><head><meta charset="utf-8"><title>Packtown</title><link rel="canonical" href="https://packtown.se/"><script>location.replace("/"+location.search)</script><meta http-equiv="refresh" content="0;url=/"></head><body><p><a href="/">Till Packtown</a></p></body></html>\n')
json.dump({'name':'Packtown','short_name':'Packtown','description':'Samlarkort i lager i svenska butiker','start_url':'/?fran=hemskarm','scope':'/','display':'standalone','background_color':'#ffd500','theme_color':'#ffd500','lang':'sv','icons':[{'src':'/img/ikon-192.png','sizes':'192x192','type':'image/png'},{'src':'/img/ikon-512.png','sizes':'512x512','type':'image/png'},{'src':'/img/ikon-mask.png','sizes':'512x512','type':'image/png','purpose':'maskable'}]},open(f'{UT}/manifest.json','w',encoding='utf-8'),ensure_ascii=False)
for g,n in SPEL.items():
    if g=='ovriga':  # ingen säger "Fler kortspel i lager", här står spelens namn
        sida('lager/'+slug(n),'Altered, Sorcery, Hololive och fler kortspel i lager | Packtown','Se vilka svenska butiker som har Altered, Sorcery, Hololive, Shadowverse, Cardfight Vanguard, KeyForge och andra mindre kortspel i lager just nu.','Fler kortspel i lager','',
         f'<h2>Kortspelen på den här sidan</h2><p>Altered, Sorcery, Hololive, Shadowverse, Cardfight Vanguard, UniVersus, Battle Spirits, MetaZoo, KeyForge, Kayou och andra som få butiker har. Priserna är butikernas egna och utan frakt.</p><h2>De stora kortspelen</h2><div class="rad">{spellankar(n)}<a href="/">Allt i lager</a></div>',g);continue
    jamfor='Samma vara hos flera butiker visas på en rad, billigast först.' if g=='pokemon' else 'Japanska och engelska lådor kostar olika mycket. Därför jämförs priset bara när butiken skrivit ut språket.' if g=='onepiece' else 'Butikerna skriver namnen på olika sätt, så varje butiks vara står på en egen rad.'
    sida('lager/'+slug(n),f'{n} i lager just nu i svenska butiker | Packtown',f'Se vilka svenska butiker som har {n} i lager just nu. Booster, booster box och lekar, med butikernas egna priser.',f'{n} i lager','',
     f'<h2>Om {esc(n)} i svenska butiker</h2><p>Butikerna kollas flera gånger i timmen, dygnet runt, och sidan visar bara det som går att köpa när du öppnar den. {jamfor}</p><p>Priserna är butikernas egna och utan frakt.</p><h2>Fler kortspel</h2><div class="rad">{spellankar(n)}<a href="/">Allt i lager</a></div>',g)
for s in sett:
    t=[TYP[k] for k,_ in collections.Counter(x['typ'] for x in c[s]).most_common() if k in TYP];sp=[SPR[k] for k,_ in collections.Counter(x['sprak'] for x in c[s]).most_common() if k in SPR]
    sida('lager/'+slug(s),f'{s} i lager: jämför pris i svenska butiker | Packtown',f'Se vilka svenska butiker som har Pokémon {s} i lager just nu och vem som är billigast. Uppdateras flera gånger i timmen.',esc(f'{s} i lager'),s,
     f'<h2>Om {esc(s)} i svenska butiker</h2><p>Packtown följer {esc(s)} som {esc(och(t))}{", på "+och(sp) if sp else ""}. Butikerna kollas flera gånger i timmen, dygnet runt, och sidan visar bara det som går att köpa när du öppnar den.</p><p>Priserna är butikernas egna och utan frakt, så räkna med frakten innan du väljer den billigaste.</p><h2>Fler set</h2><div class="rad">{lankar(s,18)}<a href="/">Allt i lager</a></div>')
for f in('lager.js','lager.css'): shutil.copy('lager/'+f,f'{UT}/lager/'+f)
_m=re.search(r"'MEJL':'([^']+)'",open('bygg.py',encoding='utf-8').read()).group(1);_l=open(f'{UT}/lager/lager.js',encoding='utf-8').read().replace('@MEJL@',_m);open(f'{UT}/lager/lager.js','w',encoding='utf-8').write(_l)
for f in('maskot.js','rakna.js','korg.js','forboka.js','automater.js','lista.js','tillbehor.js'): shutil.copy(f,f'{UT}/{f}')
open(f'{UT}/lager/lager.css','a').write(open('rarefinds.css').read())
idag=datetime.date.today().isoformat()
open(f'{UT}/sitemap.xml','w').write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'+''.join(f'<url><loc>https://packtown.se/{p}</loc><lastmod>{idag}</lastmod></url>\n' for p in ['','appen/','forboka/','automater/','testa/','korgen/','lista/','tillbehor/']+[f'tillbehor/{slug(n)}/' for n in TILL.values()]+[f'lager/{slug(n)}/' for n in SPEL.values()]+[f'lager/{slug(s)}/' for s in sett])+'</urlset>\n')
open(f'{UT}/robots.txt','w').write('User-agent: *\nAllow: /\nSitemap: https://packtown.se/sitemap.xml\n')
json.dump([[s,slug(s)] for s in sett],open('sett.json','w'),ensure_ascii=False)
