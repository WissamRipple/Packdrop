# Bygger packtown.se/lager/ och en sida för varje set. Inga priser skrivs i sidorna, de hämtas alltid färska när någon öppnar dem.
import json,re,html,collections,os,shutil,sys,unicodedata,datetime
sys.path.insert(0,'/home/claude/logga');from logga import ordbild
esc=html.escape;UT=sys.argv[1];v=json.load(open(sys.argv[2],encoding='utf-8'));o,oh=ordbild(860,200)
LOGGA=f'<svg viewBox="0 0 860 200" aria-hidden="true"><path d="{oh}" fill="#e3170a"/><path d="{o}"/></svg>'
RARE=open('rarefinds.html',encoding='utf-8').read()
sys.path.insert(0,'/home/claude/packdrop/vakt');import spel as _spel;SPEL={'pokemon':'Pokémon',**_spel.NAMN}
sv=json.load(open(sys.argv[3],encoding='utf-8')) if len(sys.argv)>3 else []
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
def sida(path,titel,besk,h1,under,sett_,mer,spel=''):
    os.makedirs(f'{UT}/{path}',exist_ok=True)
    open(f'{UT}/{path}/index.html','w',encoding='utf-8').write(f'''<!DOCTYPE html>
<html lang="sv"><head><meta charset="utf-8">
<title>{esc(titel)}</title>
<meta name="description" content="{esc(besk)}">
<meta name="viewport" content="width=device-width,initial-scale=1"><meta name="theme-color" content="#ffd500">
<link rel="canonical" href="https://packtown.se/{path}/">
<meta property="og:title" content="{esc(titel)}"><meta property="og:description" content="{esc(besk)}"><meta property="og:type" content="website"><meta property="og:locale" content="sv_SE"><meta property="og:url" content="https://packtown.se/{path}/"><meta property="og:image" content="https://packtown.se/img/delning.jpg">
<link rel="icon" type="image/png" href="/img/ikon.png"><link rel="apple-touch-icon" href="/img/ikon.png"><link rel="preconnect" href="https://raw.githubusercontent.com" crossorigin><link rel="stylesheet" href="/lager/lager.css">
</head><body data-set="{esc(sett_)}" data-spel="{spel}">
<header class="paket"><div class="mitt"><nav aria-label="Meny"><a href="/" aria-label="Packtown, startsidan">{LOGGA}</a><a href="/">Sök</a><a href="/appen/">Appen</a></nav>
<h1>{esc(h1)}</h1><p>{esc(under)}</p>
<input id="sok" type="search" placeholder="{'Sök i '+esc(sett_) if sett_ else 'Sök bland '+SPEL[spel] if spel else 'Sök set, produkt eller butik'}" aria-label="Sök bland kort i lager" autocomplete="off" spellcheck="false"></div></header>
<main class="mitt"><p id="lage" aria-live="polite">Hämtar lagret från butikerna.</p>
<div id="verktyg" hidden><div class="rad" id="spel"></div><div class="rad" id="typer"></div><div class="rad" id="sprak"></div>
<div class="topp"><span id="antal" aria-live="polite"></span><select id="ordning" aria-label="Ordning"><option value="butiker">Flest butiker</option><option value="kr">Lägst pris</option><option value="dyr">Högst pris</option></select></div></div>
<div id="lista"></div><button id="fler" type="button" hidden></button>
<noscript><p class="tom">Sidan behöver JavaScript för att hämta lagret.</p></noscript></main>
<section class="larm"><div class="mitt"><div><h2>Få en notis när det fylls på</h2><p>Appen Packtown säger till så fort {'<b>'+esc(sett_)+'</b> ' if sett_ else esc(SPEL[spel])+' ' if spel else 'kortet du jagar '}kommer in hos en svensk butik. Gratis, för Android.</p></div><a class="knapp" href="/appen/#testa">Bli testare</a></div></section>
<section class="mitt fakta" style="padding-bottom:56px">{mer}</section>
{RARE}<footer><div class="mitt"><p>Uppgifterna läses från butikernas egna sidor och kan ha ändrats. Kolla alltid pris och lager hos butiken innan du beställer.</p><p>Packtown är fristående och inte kopplad till butikerna eller till någon som gör samlarkort, som The Pokémon Company, Bandai, Bushiroad eller Wizards of the Coast. <a href="/appen/#integritet">Integritetspolicy</a></p></div></footer>
<script src="/lager/lager.js"></script><script src="/maskot.js" defer></script><script src="/rakna.js" defer></script></body></html>
''')
shutil.rmtree(f'{UT}/lager',ignore_errors=True)
sida('lager','Samlarkort i lager just nu i svenska butiker | Packtown','Se vilka samlarkort som finns i lager just nu och jämför pris mellan över 60 svenska butiker. Pokémon, One Piece, Weiss Schwarz, Magic, Lorcana och fler.','Samlarkort i lager just nu','Sök bland allt som går att köpa hos över 60 svenska butiker. Tryck på en vara för att se vem som är billigast.','',f'<h2>Välj kortspel</h2><div class="rad">{spellankar()}</div><h2>Välj ett Pokémonset</h2><div class="rad">{lankar()}</div>')
for g,n in SPEL.items():
    jamfor='Samma vara hos flera butiker visas på en rad, billigast först.' if g=='pokemon' else 'Japanska och engelska lådor kostar olika mycket. Därför jämförs priset bara när butiken skrivit ut språket.' if g=='onepiece' else 'Butikerna skriver namnen på olika sätt, så varje butiks vara står på en egen rad.'
    sida('lager/'+slug(n),f'{n} i lager just nu i svenska butiker | Packtown',f'Se vilka svenska butiker som har {n} i lager just nu. Booster, booster box och lekar, med butikernas egna priser.',f'{n} i lager',f'Allt oöppnat från {n} som svenska butiker har i lager just nu.','',
     f'<h2>Om {esc(n)} i svenska butiker</h2><p>Butikerna kollas flera gånger i timmen, dygnet runt, och sidan visar bara det som går att köpa när du öppnar den. {jamfor}</p><p>Priserna är butikernas egna och utan frakt.</p><h2>Fler kortspel</h2><div class="rad">{spellankar(n)}<a href="/lager/">Allt i lager</a></div>',g)
for s in sett:
    t=[TYP[k] for k,_ in collections.Counter(x['typ'] for x in c[s]).most_common() if k in TYP];sp=[SPR[k] for k,_ in collections.Counter(x['sprak'] for x in c[s]).most_common() if k in SPR]
    sida('lager/'+slug(s),f'{s} i lager: jämför pris i svenska butiker | Packtown',f'Se vilka svenska butiker som har Pokémon {s} i lager just nu och vem som är billigast. Uppdateras flera gånger i timmen.',f'{s} i lager',f'Vilka svenska butiker har Pokémon {s} just nu, och vem är billigast?',s,
     f'<h2>Om {esc(s)} i svenska butiker</h2><p>Packtown följer {esc(s)} som {esc(och(t))}{", på "+och(sp) if sp else ""}. Butikerna kollas flera gånger i timmen, dygnet runt, och sidan visar bara det som går att köpa när du öppnar den.</p><p>Priserna är butikernas egna och utan frakt, så räkna med frakten innan du väljer den billigaste.</p><h2>Fler set</h2><div class="rad">{lankar(s,18)}<a href="/lager/">Allt i lager</a></div>')
for f in('lager.js','lager.css'): shutil.copy('lager/'+f,f'{UT}/lager/'+f)
for f in('maskot.js','rakna.js'): shutil.copy(f,f'{UT}/{f}')
open(f'{UT}/lager/lager.css','a').write(open('rarefinds.css').read())
idag=datetime.date.today().isoformat()
open(f'{UT}/sitemap.xml','w').write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'+''.join(f'<url><loc>https://packtown.se/{p}</loc><lastmod>{idag}</lastmod></url>\n' for p in ['','lager/','appen/']+[f'lager/{slug(n)}/' for n in SPEL.values()]+[f'lager/{slug(s)}/' for s in sett])+'</urlset>\n')
open(f'{UT}/robots.txt','w').write('User-agent: *\nAllow: /\nSitemap: https://packtown.se/sitemap.xml\n')
json.dump([[s,slug(s)] for s in sett],open('sett.json','w'),ensure_ascii=False)
