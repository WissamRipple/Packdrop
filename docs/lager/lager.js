// Lagret just nu, direkt från samma uppgifter som appen använder. Samma regler för vad som är samma vara som i appen.
{
const DATA='https://raw.githubusercontent.com/WissamRipple/Packdrop/data/';
const TYPER=[['','Alla varor'],['booster','Booster'],['etb','Elite Trainer Box'],['display','Booster box'],['ovrigt','Boxar och lekar']],SPRAK={en:'Engelska',ja:'Japanska',zh:'Kinesiska',ko:'Koreanska'};
const FORM={upc:'Ultra-Premium Collection',pack:'Booster',etb:'Elite Trainer Box',pcetb:'Pokémon Center Elite Trainer Box',bundle:'Booster Bundle',box:'Booster Box',case:'Booster Box Case',halva:'Half Booster Box',trepack:'3-pack',check:'Checklane',slim:'Slim Booster',sleeved:'Sleeved Booster'};
const SERIER=['Mega Evolution','Scarlet & Violet','Sword & Shield','Sun & Moon'],TEXT={etb:'ETB',display:'Booster box',booster:'Booster',ovrigt:'Box'};
const $=i=>document.getElementById(i),el=(t,x,f,k)=>{const e=document.createElement(t);if(x!=null&&x!=='')e.textContent=x;if(k)e.className=k;f&&f.append(e);return e};
const enkel=t=>t.normalize('NFD').replace(/[\p{M}'’‘´`]/gu,'').toLowerCase(),kronor=k=>String(Math.round(k)).replace(/\B(?=(\d{3})+$)/g,'\u00a0')+'\u00a0kr';
// Butikerna skriver ut hela namnet, vi andra säger UPC och ETB. Samma lista finns i Jakt.java och på hemsidan.
const ALIAS=[[/\bnba\b|basketball/,'basket nba'],[/\bnfl\b|topps.* football/,'nfl amerikansk'],[/formula ?(1|one)|\bf1\b/,'f1 formel 1 formula 1'],[/ultra[ -]?premium/,'upc'],[/\bupc\b/,'ultra premium ultra-premium collection'],[/elite trainer/,'etb'],[/\betb\b/,'elite trainer box'],[/super[ -]?premium/,'spc'],[/booster (box|display)/,'booster box display'],[/30th celebration/,'30th anniversary 30 ar jubileum'],[/^celebrations|25th anniversary/,'25th anniversary celebrations'],
  [/(?=.*30th)(?=.*(ultra|upc)).*espeon/,'day'],[/(?=.*30th)(?=.*(ultra|upc)).*umbreon/,'night'],[/(?=.*30th)(?=.*(ultra|upc)).*\bday\b/,'espeon'],[/(?=.*30th)(?=.*(ultra|upc)).*\bnight\b/,'umbreon']];
const SPORTORD={hockey:' sportkort ishockey nhl shl',fotboll:' sportkort soccer',sport:' sportkort'};
const medAlias=n=>ALIAS.reduce((s,[m,ord])=>m.test(n)?s+' '+ord:s,n);
const st=(n,a,b)=>n+' '+(n===1?a:b),saker=u=>/^https:\/\//.test(u||'')?u:null,SET=document.body.dataset.set||'',START='start'in document.body.dataset,KORGSIDA='korg'in document.body.dataset,FORBOKSIDA='forbok'in document.body.dataset,AUTOMATSIDA='automat'in document.body.dataset,LISTSIDA='onska'in document.body.dataset,TILLSIDA='till'in document.body.dataset,NARASIDA='nara'in document.body.dataset;
const nyckelnamn=n=>{const[s,,f,...r]=n.split('|');return`${s} ${FORM[f]||''}${r.length?' '+r.join(' '):''}`.trim()};
const SPEL={"pokemon": "Pokémon", "magic": "Magic", "onepiece": "One Piece", "weiss": "Weiss Schwarz", "lorcana": "Lorcana", "yugioh": "Yu-Gi-Oh!", "riftbound": "Riftbound", "starwars": "Star Wars Unlimited", "dragonball": "Dragon Ball", "digimon": "Digimon", "gundam": "Gundam", "finalfantasy": "Final Fantasy", "fab": "Flesh and Blood", "unionarena": "Union Arena", "palworld": "Palworld", "naruto": "Naruto", "cyberpunk": "Cyberpunk", "ovriga": "Fler kortspel", "hockey": "Hockeykort", "fotboll": "Fotbollskort", "sport": "Andra sportkort"},ETT=document.body.dataset.spel||(SET?'pokemon':'');
const SORT=window.TILLBEHOR?.SORTER||{},vadnamn=g=>SPEL[g]||SORT[g]||'';
const STEG=48;
let P=[],T=[],TILL=null,LARM=null,typ='',spel=ETT,sprak='',visat=STEG,FEL='',viaUrl=new Map(),viaId=new Map(),forra=0;
// Webhallens nätlager och Webhallens hyllor är två rader i listan men en och samma butik. Samma sak för SF Bokhandeln.
const kedja=b=>b.replace(/ butik$/,''),hyllan=v=>{const h=(v.hus?Object.keys(v.hus).map(h=>h.replace(/ \([^)]*\)$/,'')):v.stader||[]);return'I hyllan: '+h.slice(0,8).join(', ')+(h.length>8?` och ${h.length-8} till`:'')};
// ---- Annonslänkar till butiker som ger oss en del av köpet. Bara här på hemsidan, aldrig i appen, och alltid märkta. De ändrar inte ordningen: billigast ligger först. ----
const ANNONS={'pokeboxsverige.com':988665,'hobbyheroes.se':988779,'leksaksaffaren.com':987009};
const annons=u=>{try{const n=ANNONS[new URL(u).hostname.replace(/^www\./,'')];return n?`https://addrevenue.io/t?a=${n}&c=3473877&u=${encodeURIComponent(u)}`:''}catch{return''}};
const tillButik=(a,u)=>{const x=annons(u);a.href=x||u;a.target='_blank';a.rel='noopener'+(x?' sponsored':'');
 // Stoppar besökarens annonsblockerare länken går den raka vägen till butiken i stället för till en tom sida.
 if(x)a.addEventListener('pointerdown',()=>{fetch('https://addrevenue.io/favicon.ico',{mode:'no-cors',credentials:'omit',cache:'no-store'}).catch(()=>{a.href=u;a.rel='noopener'})});return!!x};
const minne=(k,v)=>{try{if(v===undefined)return JSON.parse(localStorage.getItem(k));localStorage.setItem(k,JSON.stringify(v))}catch{return null}};
const id=t=>{let a=3735928559,b=1103547991;for(let i=0;i<t.length;i++){const c=t.charCodeAt(i);a=Math.imul(a^c,2654435761);b=Math.imul(b^c,1597334677)}return(4294967296*(2097151&b)+(a>>>0)).toString(36)};
const sedan=t=>{const m=Math.max(1,Math.round((Date.now()-t)/6e4));return m<60?m+' min':m<2880?Math.round(m/60)+' tim':Math.round(m/1440)+' dagar'};

// Med kvar=true läggs tillbehören till utan att korten glöms.
const rakna=(varor,kvar)=>{const g=new Map(),ut=[];if(!kvar)viaUrl=new Map();
 for(const v of varor){if(!v.kr||!saker(v.url)||SET&&v.set!==SET)continue;let p=v.jfr?g.get(v.nyckel):viaUrl.get(v.url);if(!p){p={alla:[],spel:v.spel||'pokemon',typ:v.typ,set:v.set||'',sprak:v.sprak||'',nyckel:v.nyckel||''};ut.push(p);if(v.jfr)g.set(v.nyckel,p)}p.alla.push(v);viaUrl.set(v.url,p)}
 if(!kvar)viaId=new Map();
 // Det som går att beställa hem kommer först. Hyllorna i butik står för sig, för dit måste man ta sig.
 for(const p of ut){p.alla.sort((a,b)=>(a.nat===false)-(b.nat===false)||a.kr-b.kr);const hem=p.alla.filter(v=>v.nat!==false),k=(hem.length?hem:p.alla).map(v=>v.kr),m=k.length>>1;p.bara=!hem.length;p.kr=k[0];p.max=k.at(-1);p.mitt=k.length%2?k[m]:(k[m-1]+k[m])/2;p.butiker=new Set(p.alla.map(v=>kedja(v.butik))).size;
  p.namn=p.nyckel&&p.alla.length>1&&p.nyckel.split('|').length<4?nyckelnamn(p.nyckel):p.alla[0].titel||p.alla[0].namn;p.fler=p.alla.length===1&&p.alla[0].fler||0;p.vad=enkel(vadnamn(p.spel)+(SPORTORD[p.spel]||'')+' '+p.set+' '+p.set.replace('-','')+' '+p.namn+' '+p.alla.map(v=>medAlias(enkel(v.namn))).join(' '));p.sok=p.vad+' '+enkel(p.alla.map(v=>v.butik).join(' '));p.rent=' '+p.sok.replace(/[^a-z0-9]+/g,' ')+' ';
  p.bilder=[...new Set(p.alla.map(v=>v.bild).filter(saker))].sort((a,b)=>/shopify/.test(b)-/shopify/.test(a)).slice(0,4);p.rabatt=p.butiker>=4&&p.mitt-p.kr>=30&&p.kr<=p.mitt*.88?1-p.kr/p.mitt:0;p.id=id(p.alla[0].jfr?p.nyckel:p.alla[0].url);viaId.set(p.id,p)}
 return ut};

// Bara butikernas riktiga produktbilder. Laddar inte en bild provas nästa butiks bild på samma vara.
const bild=(p,far)=>{const kvar=[...p.bilder],prova=()=>{const u=kvar.shift();far.textContent='';far.classList.remove('klar');if(!u){far.textContent=p.set&&!SERIER.includes(p.set)?p.set:TEXT[p.typ]||'';return}
  const i=new Image();i.alt='';i.loading='lazy';i.decoding='async';i.referrerPolicy='no-referrer';i.onload=()=>i.naturalWidth>40?far.classList.add('klar'):prova();i.onerror=prova;i.src=/cdn\.shopify\.com/.test(u)?u+(u.includes('?')?'&':'?')+'width=400':u;far.append(i)};prova()};

// ---- Hjärtan: det man sparat ligger i den egna webbläsaren och visas överst nästa gång. ----
const HJARTA='<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 20.500S3 15 3 8.800A4.800 4.800 0 0 1 12 6.600 4.800 4.800 0 0 1 21 8.800C21 15 12 20.500 12 20.500z"/></svg>';
const mina=()=>minne('mina')||[],sparad=p=>mina().some(m=>m.id===p.id);
const hjarta=(p,far,text)=>{const b=el('button','',far,'hjarta');b.type='button';const visa=()=>{const pa=sparad(p);b.setAttribute('aria-pressed',pa);b.setAttribute('aria-label',(pa?'Ta bort ':'Spara ')+p.namn);b.innerHTML=HJARTA+(text?`<span>${pa?'Sparad':'Spara'}</span>`:'')};visa();
 b.onclick=e=>{e.stopPropagation();const l=mina(),pa=l.some(m=>m.id===p.id);minne('mina',pa?l.filter(m=>m.id!==p.id):[{id:p.id,namn:p.namn,bilder:p.bilder,kr:p.kr,set:p.set,typ:p.typ,spel:p.spel},...l].slice(0,60));
  for(const h of document.querySelectorAll(`.hjarta[data-id="${p.id}"]`))h.visa();if(!pa)saga('Sparat. Du hittar den överst nästa gång.');if(START)ritaMina()};b.dataset.id=p.id;b.visa=visa;return b};
// Prislarmet sparas på hjärtat. Tar man bort priset är varan fortfarande sparad.
const sattTak=(p,tak)=>{const l=mina(),x=l.find(m=>m.id===p.id),ny={id:p.id,namn:p.namn,bilder:p.bilder,kr:p.kr,set:p.set,typ:p.typ,spel:p.spel,...x,tak};minne('mina',(x?l.map(m=>m.id===p.id?ny:m):[ny,...l]).slice(0,60));
 for(const h of document.querySelectorAll(`.hjarta[data-id="${p.id}"]`))h.visa();saga(tak?`Prislarm på ${kronor(tak)}. Varan ligger bland dina hjärtan.`:'Prislarmet är borta. Varan är fortfarande sparad.');if(START)ritaMina()};
let tyst=0;const saga=(text,gor)=>{const n=$('sagt');n.textContent='';const b=el(gor?'button':'span',text,n);if(gor)b.onclick=()=>{n.hidden=true;gor()};n.hidden=false;clearTimeout(tyst);tyst=setTimeout(()=>n.hidden=true,gor?9000:3500)};

// En vara: stor bild, namn, pris och hur många butiker som har den.
const kort=(p,far,{lapp,rod,under,slut}={})=>{const a=el('article','',far,'kort'+(slut?' slut':'')),b=el('button','',a,'oppna');b.type='button';const y=el('span','',b,'bild');bild(p,y);
 const dom=!lapp&&!slut&&PRIS.dom(p);if(dom&&dom.typ!=='vanligt')el('span',dom.typ==='toppen'?'−'+dom.proc+' %':'Bra pris',b,'lapp '+(dom.typ==='toppen'?'rod':'bra'));else if(lapp)el('span',lapp,b,'lapp'+(rod?' rod':''));el('b',p.namn,b);if(p.kr)el('span',kronor(p.kr),b,'pris');el('small',under||[ETT||/^(pokemon|ovriga)$/.test(p.spel)||SORT[p.spel]&&spel?'':vadnamn(p.spel),p.fler?p.fler+' varianter':'',p.butiker>1?p.butiker+' butiker':kedja(p.alla[0].butik),p.bara?'bara i butik':'',p.sprak&&p.sprak!=='en'?SPRAK[p.sprak].toLowerCase():''].filter(Boolean).join(', '),b);b.onclick=()=>visa(p.visa||p);hjarta(p.visa||p,a);return a};

// ---- Korgen: hela köpet, billigast med frakten inräknad. Uträkningen finns i korg.js. ----
const korgknapp=(p,far)=>{const i=KORG.har(p.id),b=el(i?'a':'button',i?'Ligger i korgen. Visa den':'Lägg i korgen',far,'ikorg'+(i?' pa':''));if(i){b.href='/korgen/';return}b.type='button';b.onclick=()=>{KORG.lagg(p);const f=far.closest('dialog');b.replaceWith(korgknapp(p,far)||far.lastChild);if(KORGSIDA)f?.open&&stang()}};
const korgantal=()=>{const n=KORG.antal();for(const e of document.querySelectorAll('.korgantal')){e.textContent=n;e.hidden=!n}};KORG.lyssna(korgantal);korgantal();addEventListener('storage',e=>{if(e.key==='korg'){korgantal();KORG.rita()}});
const FRAKT='https://raw.githubusercontent.com/WissamRipple/Packdrop/frakt/frakt.json';
const korgen=()=>KORG.starta({rot:()=>$('korg'),hitta:x=>viaId.get(x),erbjudanden:p=>p.alla.filter(v=>v.nat!==false&&v.kr).map(v=>({butik:kedja(v.butik),kr:v.kr,url:v.url,namn:v.namn,vid:v.vid})),bild:(x,far)=>bild({...x,bilder:x.bilder||[]},far),
 lank:(a,u)=>{a.classList.contains('kknapp')?tillButik(a,u):(a.href=u,a.target='_blank',a.rel='noopener')},annons,visa:p=>visa(p),saga,klar:()=>!!P.length,frakt:async()=>{const r=await fetch(FRAKT);if(!r.ok)throw r.status;return r.json()},bladdra:()=>location.href='/',upp:()=>scrollTo(0,0),bred:matchMedia('(min-width:900px)').matches,
 kollat:()=>LARM?sedan(LARM.kollat):'',dela:async t=>{try{if(navigator.share)await navigator.share({text:t});else{await navigator.clipboard.writeText(t);saga('Korgen är kopierad.')}}catch{}},fel:t=>location.href='mailto:egmtindustries@gmail.com?subject='+encodeURIComponent('Fel pris i korgen')+'&body='+encodeURIComponent(t)});

// ---- Varan: alla butiker som har den, billigast först ----
const blad=$('blad');let OPPEN=null;setTimeout(()=>HEM.ladda(),2500);
const fyll=p=>{blad.textContent='';const t=el('div','',blad,'topp'),y=el('div','',t,'bild');bild(p,y);const o=el('div','',t);el('h2',p.namn,o).id='bladnamn';el('p',[p.spel==='ovriga'?'':vadnamn(p.spel),SPRAK[p.sprak],p.fler?p.fler+' varianter':'',p.butiker>1?p.butiker+' butiker':''].filter(Boolean).join(', '),o);
 const x=el('button','×',t,'stang');x.type='button';x.setAttribute('aria-label','Stäng');x.onclick=stang;const v=p.alla?.[0];
 if(v){const k=el('div','',blad,'kopa'),d=el('div','',k);el('b',kronor(p.kr),d,'pris');el('small',(p.bara?'I hyllan hos ':p.butiker>1?'Billigast hos ':'Hos ')+kedja(v.butik),d);if(HEM.text(v))el('small',HEM.text(v),d);const m=el('div','',k,'ktill'),a=el('a','Till butiken',m,'knapp gul');if(tillButik(a,v.url))el('small','Annonslänk',m);KOD.ruta(v.butik,blad);PRIS.ruta(p,blad);HEM.ruta(p,blad,(a,u)=>tillButik(a,u));if(!SORT[p.spel]&&p.kr)PRISLARM.ruta({pris:p.kr,tak:mina().find(m=>m.id===p.id)?.tak||0,satt:n=>{sattTak(p,n);visa(p,1)},bort:()=>{sattTak(p,0);visa(p,1)},text:'Här ser du det nästa gång du öppnar Packtown. Appen för Android säger till direkt.'},blad)}
 else{const k=el('div','',blad,'kopa');const d=el('div','',k);el('b','Slut just nu',d,'pris');el('small','Appen plingar när den fylls på. Gratis, för Android.',d);const a=el('a','Bli testare',k,'knapp gul');a.href='/testa/'}
 const r=el('div','',blad,'val');if(v&&!p.bara)korgknapp(p,r);hjarta(p,r,true);const dela=el('button','Skicka till en vän',r);dela.type='button';dela.onclick=async()=>{const u='https://packtown.se/?vara='+p.id,t=`${p.namn}${p.kr?' från '+kronor(p.kr):''}. Kolla Packtown!`;try{if(navigator.share)await navigator.share({title:p.namn,text:t,url:u});else{await navigator.clipboard.writeText(t+' '+u);saga('Länken är kopierad.')}}catch{}};
 const s=window.TILLBEHOR?.skydd(p);if(s){const a=el('a','',blad,'skydd');a.href='/tillbehor/'+(s.sok?'akrylboxar/?sok='+encodeURIComponent(s.sok):'');el('span',s.text,a)}
 if(v){const u=el('ul','',blad,'hos');for(const v of p.alla){const l=el('li','',u),a=el('a','',l),d=el('span','',a),x=tillButik(a,v.url);d.append(kedja(v.butik));if(x)el('i','Annonslänk',d,'amark');if(KOD.lapp(v.butik))el('i',KOD.lapp(v.butik),d,'amark');el('small',v.nat===false?hyllan(v):v.namn,d);HEM.rad(v,el('em',kronor(v.kr),a))}
  el('p','Frakten är den butiken skriver på sin sida. Står det plus frakt vet vi inte vad den kostar. Priserna kan ha ändrats, så kolla alltid hos butiken.'+(p.alla.some(v=>annons(v.url))?' Handlar du via en annonslänk kan butiken ge Packtown en liten del. Du betalar samma pris, och det påverkar inte ordningen här.':''),blad,'fin')}};
// På önskelistans sida ligger hela listan efter # i adressen, så den delen måste följa med.
const EFTER=()=>LISTSIDA?location.hash:'';
const visa=(p,tyst)=>{HEM.ladda(()=>{if(blad.open&&OPPEN===p){const y=blad.scrollTop;fyll(p);blad.scrollTop=y}});OPPEN=p;fyll(p);if(!blad.open)blad.showModal();blad.scrollTop=0;if(!tyst){const q=new URLSearchParams(location.search);q.set('vara',p.id);history.pushState({blad:1},'',location.pathname+'?'+q+EFTER())}};
const stang=()=>{if(history.state?.blad)return history.back();blad.close();const q=new URLSearchParams(location.search);q.delete('vara');history.replaceState(null,'',location.pathname+(q+''?'?'+q:'')+EFTER())};
blad.addEventListener('cancel',e=>{e.preventDefault();stang()});blad.addEventListener('click',e=>{if(e.target===blad)stang()});

// Stavar man fel byts ordet mot det närmaste som finns i lagret: en bokstavs skillnad, två i långa ord.
let ORDBOK=null;const RENT=/[^a-z0-9]+/;
const langd=(a,b,max)=>{if(Math.abs(a.length-b.length)>max)return 9;let f=Array.from({length:b.length+1},(_,i)=>i),ff=null;for(let i=1;i<=a.length;i++){const r=[i];for(let j=1;j<=b.length;j++){r[j]=Math.min(f[j]+1,r[j-1]+1,f[j-1]+(a[i-1]!==b[j-1]));if(ff&&a[i-1]===b[j-2]&&a[i-2]===b[j-1])r[j]=Math.min(r[j],ff[j-2]+1)}ff=f;f=r}return f[b.length]};
const ratta=o=>{if(o.length<4||/\d/.test(o))return o;if(!ORDBOK){ORDBOK=new Map();for(const p of P)for(const w of new Set(p.sok.split(RENT)))if(w.length>3&&!/\d/.test(w))ORDBOK.set(w,(ORDBOK.get(w)||0)+p.butiker)}
 let b=o,bast=99;const max=o.length>7?2:1,prova=(w,n,d)=>{if(d<=max){const v=d-Math.min(n,400)/1000+(w[0]===o[0]?0:.5);if(v<bast){bast=v;b=w}}};for(const[w,n]of ORDBOK)prova(w,n,langd(o,w,max));
  // Inget ord ligger nära: då är ordet kanske inte färdigskrivet. Jämför med början av längre ord.
  if(bast===99&&o.length>4)for(const[w,n]of ORDBOK)if(w.length>o.length+1)prova(w,n,langd(o,w.slice(0,o.length+1),max));return b};
const sokord=()=>enkel($('sok').value).trim().split(/\s+/).filter(Boolean);
// Hela ord väger tyngre än bitar av ord, sedan det som flest butiker har.
// Varan går före butiken: den som söker magic ska få Magic, inte allt som säljs hos Magic Mick. Butikens namn räknas när ingen vara passar.
const traffar=(l,ord)=>{const a=l.filter(p=>ord.every(o=>p.vad.includes(o)));return a.length?a:l.filter(p=>ord.every(o=>p.sok.includes(o)))};
const poang=(p,ord)=>ord.reduce((s,o)=>s+(p.rent.includes(' '+o+' ')?2:p.rent.includes(' '+o)?1:0),0);

// Blandar så att man får se olika set och olika kortspel i stället för samma booster tio gånger.
const blanda=l=>{const kvar=l.filter(p=>p.bilder.length),sist=l.filter(p=>!p.bilder.length),pok=kvar.filter(p=>p.spel==='pokemon'),andra=kvar.filter(p=>p.spel!=='pokemon'),ut=[],nyligen=[];
 const ta=k=>{let i=k.slice(0,90).findIndex(p=>!nyligen.some(q=>q.set===p.set&&(p.set||q.namn===p.namn))&&(k!==pok||p.typ!==nyligen.at(-1)?.typ));if(i<0)i=0;const[p]=k.splice(i,1);nyligen.push(p);if(nyligen.length>7)nyligen.shift();ut.push(p)};
 let spelnu='';const spelko=()=>{const g=[...new Set(andra.map(p=>p.spel))];if(!g.length)return;spelnu=g[(g.indexOf(spelnu)+1)%g.length];const i=andra.findIndex(p=>p.spel===spelnu);const[p]=andra.splice(i,1);nyligen.push(p);if(nyligen.length>7)nyligen.shift();ut.push(p)};
 while(ut.length<240&&(pok.length||andra.length))ut.length%4===2&&andra.length?spelko():pok.length?ta(pok):spelko();
 return[...ut,...[...pok,...andra].sort((a,b)=>b.butiker-a.butiker),...sist]};

let lista=[];
const rita=bara=>{let ord=sokord(),bytt='';if(bara===true&&!ord.length)return;document.body.classList.toggle('soker',ord.length>0);matt();
 if(!P.length){if(FEL){$('lista').textContent='';el('p',FEL,$('lista'),'tom')}return}
 let bas=traffar(P,ord);
 if(!bas.length&&ord.length){const nya=ord.map(o=>P.some(p=>p.sok.includes(o))?o:ratta(o));if(nya.join()!==ord.join()){const t=traffar(P,nya);if(t.length){bas=t;ord=nya;bytt=nya.join(' ')}}}
 const m=$('menade');m.hidden=!bytt;m.textContent='';if(bytt){m.append('Visar träffar för ');el('b',bytt,m)}
 // Bara de val som finns bland varorna visas.
 const finns=(k,har)=>{const s=new Set(har.map(p=>p[k]));for(const o of $(k==='typ'?'typ':'sprak').options)o.hidden=o.disabled=!!o.value&&!s.has(o.value)};finns('typ',bas.filter(p=>!spel||p.spel===spel));finns('sprak',bas.filter(p=>!spel||p.spel===spel));
 const spelen=new Set(bas.map(p=>p.spel));if(!ETT&&spel&&ord.length&&!spelen.has(spel))spel='';for(const b of document.querySelectorAll('#spel button')){b.hidden=!!b.value&&!spelen.has(b.value);b.setAttribute('aria-pressed',b.value===spel)}if($('spel'))$('spel').hidden=!!ETT||spelen.size<2;
 const l=bas.filter(p=>(!spel||p.spel===spel)&&(!typ||p.typ===typ)&&(!sprak||p.sprak===sprak)),o=$('ordning').value,bra=new Map(ord.length?l.map(p=>[p,poang(p,ord)]):[]);
 l.sort(o==='kr'?(a,b)=>a.kr-b.kr:o==='dyr'?(a,b)=>b.kr-a.kr:o==='rabatt'?(a,b)=>b.rabatt-a.rabatt||b.butiker-a.butiker:(a,b)=>(bra.get(b)||0)-(bra.get(a)||0)||b.butiker-a.butiker||a.kr-b.kr);
 lista=o==='butiker'&&!ord.length&&!spel&&!typ&&!SET?blanda(l):l;$('typ').value=typ;$('sprak').value=sprak;
 // Söker man på toploader på startsidan ska man hitta fram, även om det inte är ett kort.
 const till=START&&ord.length?traffar(T,ord).length:0,tr=$('tilltraff');if(tr){tr.hidden=!till;tr.textContent='';if(till){tr.href='/tillbehor/?sok='+encodeURIComponent(ord.join(' '));el('b',`${kronor(till).slice(0,-3)} tillbehör`,tr);tr.append(` matchar ${ord.join(' ')}. Visa dem`)}}
 $('antal').textContent=kronor(l.length).slice(0,-3)+(TILLSIDA?' tillbehör i lager':l.length===1?' vara i lager':' varor i lager');const f=$('lista');f.textContent='';ritaRest(0);
 if(!l.length&&till){const t=el('div','',f,'tom');el('b','Inga kort matchar, men tillbehören gör det.',t);const a=el('a',`Visa ${st(till,'tillbehör','tillbehör')}`,t,'knapp gul');a.href=tr.href;tr.hidden=true}
 else if(!l.length){const t=el('div','',f,'tom');el('b',TILLSIDA?'Inga tillbehör matchar.':P.length?'Finns inte i lager just nu.':`${SET||SPEL[ETT]} finns inte i lager just nu.`,t);if(TILLSIDA){el('p','Prova ett annat ord, till exempel sleeves, etb eller 9-pocket.',t);const a=el('a','Visa alla tillbehör',t,'knapp gul');a.href='/tillbehor/';return}el('p','Appen Packtown plingar när det fylls på. Den är gratis, för Android.',t);const a=el('a','Bli testare',t,'knapp gul');a.href='/testa/'}};
const ritaRest=fran=>{for(const p of lista.slice(fran,visat))kort(p,$('lista'),p.rabatt?{lapp:'−'+Math.round(p.rabatt*100)+' %',rod:true}:{});$('fler').hidden=lista.length<=visat;$('fler').textContent=`Visa fler (${kronor(lista.length-visat).slice(0,-3)} till)`};
const fler=()=>{const f=visat;visat+=STEG;ritaRest(f)};

// ---- Startsidans hyllor ----
// Med mus går det inte att dra raderna i sidled, så de får pilar. De syns bara åt det håll där det finns mer.
const pilar=r=>{if(!r||r.parentNode?.className==='pilram')return r;const w=el('div','',null,'pilram');r.replaceWith(w);w.append(r);
 const b=[-1,1].map(h=>{const k=el('button','',w,'pil '+(h<0?'van':'hog'));k.type='button';k.setAttribute('aria-label',h<0?'Bläddra bakåt':'Bläddra framåt');k.innerHTML='<svg viewBox="0 0 24 24" aria-hidden="true"><path d="'+(h<0?'M15 4 7 12l8 8':'m9 4 8 8-8 8')+'"/></svg>';k.onclick=()=>r.scrollBy({left:h*Math.max(200,r.clientWidth*.8),behavior:matchMedia('(prefers-reduced-motion:reduce)').matches?'auto':'smooth'});return k});
 const kolla=()=>{b[0].hidden=r.scrollLeft<8;b[1].hidden=r.scrollLeft+r.clientWidth>r.scrollWidth-8};r.addEventListener('scroll',kolla,{passive:true});new ResizeObserver(kolla).observe(r);new MutationObserver(kolla).observe(r,{childList:true});kolla();return r};
for(const n of['spel','valen'])if($(n))pilar($(n));
const hylla=(namn,rubrik,under)=>{const h=$(namn);h.textContent='';const d=el('div','',h,'rubrik');el('h2',rubrik,d);if(under)el('p',under,d);h.hidden=false;return pilar(el('div','',h,'svep'))};
const ritaMina=()=>{const m=mina().filter(x=>!SORT[x.spel]||T.length),h=$('mina');if(!m.length){h.hidden=true;return}const r=hylla('mina','Dina hjärtan'),dl=el('a','Dela som önskelista',h.querySelector('.rubrik'),'delalank');dl.href='/lista/';for(const x of m){const p=viaId.get(x.id);if(p)kort(p,r,x.tak&&p.kr<=x.tak?{lapp:'Under ditt pris',rod:true,under:`Du valde högst ${kronor(x.tak)}`}:x.tak?{under:`Larm på ${kronor(x.tak)}`}:x.kr&&p.kr<x.kr?{lapp:'−'+kronor(x.kr-p.kr),rod:true,under:`Billigare än när du sparade`}:{});else kort({...x,kr:0,alla:[]},r,{lapp:'Slut just nu',under:'Vi håller utkik',slut:true})}};
const pafyllt=()=>{const sett=new Set(),ut=[];for(const x of LARM.larm){if(x.butik==='Packtown'||x.forbok)continue;for(const v of x.varor){if(sett.has(v.url))continue;sett.add(v.url);const p=viaUrl.get(v.url),b=LARM.butiker.find(b=>b.namn===x.butik);
   // Slut säger vi bara när butiken svarat efter påfyllningen och varan inte längre finns med.
   ut.push({x,v,p,slut:!p&&b?.ok&&Date.now()-x.tid>12e5})}}return ut.filter(q=>q.p||q.slut).sort((a,b)=>a.slut-b.slut||b.x.tid-a.x.tid)};
const ritaHyllor=()=>{ritaMina();const l=pafyllt(),nya=l.filter(q=>q.x.tid>forra&&forra).length;
 if(l.length){const r=hylla('senast','Senast påfyllt',nya?st(nya,'påfyllning','påfyllningar')+' sedan du var här sist':'');for(const q of l.slice(0,18))kort(q.p?{...q.p,namn:q.v.namn,kr:q.p.alla.find(w=>w.url===q.v.url)?.kr||q.p.kr,visa:q.p}:{id:id(q.v.jfr?q.v.nyckel:q.v.url),namn:q.v.namn,bilder:[q.v.bild].filter(saker),set:q.v.set||'',typ:q.v.typ,spel:q.v.spel||'pokemon',alla:[],kr:0},r,{lapp:q.slut?'Slut igen':q.x.tid>forra&&forra?'Nytt för dig':'',rod:!q.slut,under:q.slut?`${q.x.butik} fyllde på för ${sedan(q.x.tid)} sedan`:`${q.x.butik}, för ${sedan(q.x.tid)} sedan`,slut:q.slut})}else $('senast').hidden=true;
 const f=P.filter(p=>p.rabatt&&p.bilder.length).sort((a,b)=>b.rabatt-a.rabatt);if(f.length>2){const dag=new Date().toLocaleDateString('sv-SE'),topp=f.slice(0,14).sort((a,b)=>id(dag+a.id)<id(dag+b.id)?-1:1)[0],r=hylla('fynd','Billigare än vanligt','Jämfört med vad de andra butikerna tar just nu');kort(topp,r,{lapp:'Dagens fynd −'+Math.round(topp.rabatt*100)+' %',rod:true,under:'Oftast runt '+kronor(topp.mitt)}).classList.add('dagens');for(const p of f.filter(p=>p!==topp).slice(0,17))kort(p,r,{lapp:'−'+Math.round(p.rabatt*100)+' %',rod:true,under:'Oftast runt '+kronor(p.mitt)})}else $('fynd').hidden=true};
// Bara korten räknas här. Tillbehören har sin egen siffra på sin egen sida.
// Har ingen läst butikerna på två dygn visas inget lager. Gamla priser är värre än inga.
const vilar=()=>Date.now()-LARM.kollat>1728e5;
const ritaLage=()=>{if(vilar()){const l=$('lage');l.classList.add('gammal');l.textContent=`Packtown har inte kunnat läsa butikerna sedan ${new Date(LARM.kollat).toLocaleDateString('sv-SE',{day:'numeric',month:'long'})}. Därför visas inget lager just nu. Det kommer tillbaka av sig självt.`;return}const n=new Set(P.flatMap(p=>p.alla.map(v=>v.url))).size,g=Date.now()-LARM.kollat>(TILLSIDA?216e5:108e5),l=$('lage');l.textContent='';l.classList.toggle('gammal',g);el('b',kronor(n).slice(0,-3)+(TILLSIDA?' tillbehör':n===1?' vara':' varor'),l);l.append(TILLSIDA?` hos ${new Set([...viaUrl.values()].flatMap(p=>p.alla.map(v=>v.butik))).size} svenska butiker`:SET||ETT?' i lager i svenska butiker':` hos ${new Set(LARM.butiker.map(b=>kedja(b.namn))).size} svenska butiker`);l.append(', kollat för '+sedan(LARM.kollat)+' sedan'+(g?'. Kolla hos butiken.':'.'))};

// ---- Hämta, och hämta igen när butikerna fyllt på medan sidan är öppen ----
const hamta=async f=>{for(let n=0;;n++)try{const r=await fetch(DATA+f);if(!r.ok)throw r.status;return await r.json()}catch(e){if(n>2)throw e;await new Promise(k=>setTimeout(k,1500*(n+1)))}};
const lasTill=async()=>{TILL=await(async()=>{for(let n=0;;n++)try{const r=await fetch(TILLBEHOR.FIL);if(!r.ok)throw r.status;return await r.json()}catch(e){if(n>1)throw e;await new Promise(k=>setTimeout(k,1500))}})();T=rakna(TILLBEHOR.las(TILL).filter(v=>!TILLSIDA||!ETT||v.spel===ETT),!TILLSIDA)};
const las=async()=>{if(TILLSIDA){await lasTill();P=T;ORDBOK=null;LARM={kollat:TILL.kollat,larm:[],butiker:[]};return}
 const[varor,larm,andra,spellarm]=await Promise.all([ETT&&ETT!=='pokemon'?[]:hamta('varor.json'),hamta('larm.json'),ETT==='pokemon'?[]:hamta('spelvaror.json'),START?hamta('spellarm.json').catch(()=>({larm:[]})):{larm:[]}]);
 larm.larm=[...larm.larm,...(spellarm.larm||[]).filter(x=>!larm.larm.some(y=>y.id===x.id))].sort((a,b)=>b.tid-a.tid);LARM=window.LARM=larm;KOD.las(larm.butiker);ORDBOK=null;if(vilar())larm.larm=[];P=rakna(vilar()?[]:[...varor,...andra.filter(v=>!ETT||v.spel===ETT)]);
 // Korgen och önskelistan kan innehålla tillbehör. På startsidan hämtas de först när korten är framme.
 if(KORGSIDA||LISTSIDA||T.length)await lasTill().catch(()=>{})};
const farskt=async()=>{if(TILLSIDA){if(Date.now()-LARM.kollat>45e5&&!blad.open)try{await las();ritaLage();rita()}catch{}return}try{const nytt=await hamta('larm.json');if(nytt.kollat===LARM.kollat)return;const fore=new Set(LARM.larm.map(x=>x.id));await las();ritaLage();if(KORGSIDA)KORG.rita();if(LISTSIDA&&LISTA.las(location.hash)&&!blad.open)ritaOnska();if(!START)return;const n=pafyllt().find(q=>q.p&&!fore.has(q.x.id));ritaHyllor();if(n){saga(`${n.x.butik} fyllde precis på ${n.v.namn}`,()=>visa(n.p));if(document.hidden)document.title='(1) '+TITEL}}catch{}};
const TITEL=document.title;document.addEventListener('visibilitychange',()=>{if(!document.hidden)document.title=TITEL});

// Går sidan att lägga på hemskärmen visas en knapp för det.
addEventListener('beforeinstallprompt',e=>{const h=$('hemskarm');if(!h)return;e.preventDefault();h.hidden=false;h.firstElementChild.onclick=async()=>{await e.prompt();h.hidden=true}});

// Huvudet följer med uppåt tills bara sökrutan är kvar.
const matt=()=>{const h=$('paket');h.style.setProperty('--upp',-Math.max(0,$('sokform').offsetTop-14)+'px')};
const start=async()=>{const q=new URLSearchParams(location.search);if(q.get('sok'))$('sok').value=q.get('sok').slice(0,80);
 const nu=Date.now(),b=minne('besok')||{};forra=b.nu&&nu-b.nu>18e5?b.nu:b.forra||0;minne('besok',{nu,forra});
 let vanta,hade=!!sokord().length;const adress=()=>{const o=$('sok').value.trim(),u=location.pathname+(o?'?sok='+encodeURIComponent(o):'');if(location.pathname+location.search===u)return;history[o&&!hade?'pushState':'replaceState'](null,'',u+EFTER());hade=!!o};
 const sokt=()=>{visat=STEG;rita();if(sokord().length)scrollTo(0,0);adress()};
 $('sok').addEventListener('input',()=>{clearTimeout(vanta);vanta=setTimeout(sokt,90)});
 $('sokform').addEventListener('submit',e=>{e.preventDefault();clearTimeout(vanta);sokt();if(matchMedia('(pointer:coarse)').matches)$('sok').blur()});
 addEventListener('popstate',()=>{const q=new URLSearchParams(location.search),p=viaId.get(q.get('vara'));if(p)return visa(p,true);if(blad.open)blad.close();const s=q.get('sok')||'';if($('sok').value.trim()!==s.trim()){$('sok').value=s;hade=!!sokord().length;visat=STEG;rita()}});
 const om=()=>{visat=STEG;rita()};$('typ').onchange=e=>{typ=e.target.value;om()};$('sprak').onchange=e=>{sprak=e.target.value;om()};$('ordning').onchange=om;$('fler').onclick=fler;
 matt();addEventListener('resize',matt);document.fonts?.ready.then(matt);
 // De första sidorna fylls på av sig själva när man bläddrar. Sedan får man trycka, så att man når botten.
 new IntersectionObserver(e=>{if(e[0].isIntersecting&&!$('fler').hidden&&visat<STEG*4)fler()},{rootMargin:'900px'}).observe($('fler'));
 if(LISTSIDA)ritaOnska();
 for(let i=0;i<8;i++){const a=el('div','',$('lista'),'kort vantar');el('span','',a,'bild')}
 try{await las();ritaLage();for(const[v,n]of TYPER)$('typ').add(new Option(n,v));for(const[v,n]of[['','Alla språk'],...Object.entries(SPRAK)])$('sprak').add(new Option(n,v));
  if(!ETT)for(const[v,n]of[['',TILLSIDA?'Allt':'Alla spel'],...Object.entries(TILLSIDA?SORT:SPEL)]){const b=el('button',n,$('spel'));b.type='button';b.value=v;b.onclick=()=>{spel=v;om()}}
  $('verktyg').hidden=false;if(TILLSIDA)$('typ').hidden=$('sprak').hidden=true;if(START)ritaHyllor();rita();if(START)lasTill().then(()=>{ritaMina();rita(true);const p=!blad.open&&viaId.get(new URLSearchParams(location.search).get('vara'));if(p)visa(p,true)}).catch(()=>{});if(KORGSIDA)KORG.rita();if(LISTSIDA)ritaOnska();const p=viaId.get(q.get('vara'));if(p)visa(p,true);else if(q.get('vara')){saga('Den varan är slut just nu. Här är det som finns.');history.replaceState(null,'',location.pathname+EFTER())}setInterval(farskt,18e4)}
 catch(e){FEL='Lagret gick inte att hämta just nu. Prova att ladda om sidan om en stund.';$('lage').textContent='';rita();if(LISTSIDA)ritaOnska()}};
// ---- Önskelistan. Utan lista i länken visas ens egna hjärtan, klara att dela. ----
const samma=(a,b)=>enkel(a).replace(/[^a-z0-9]+/g,' ').trim()===enkel(b).replace(/[^a-z0-9]+/g,' ').trim();
const letaUpp=x=>x.t==='n'?viaId.get(id(x.v))||P.filter(p=>p.nyckel===x.v).sort((a,b)=>a.bara-b.bara||a.kr-b.kr)[0]:x.id&&viaId.get(x.id)||x.v&&P.filter(p=>p.alla.some(v=>samma(v.namn,x.v))).sort((a,b)=>a.bara-b.bara||a.kr-b.kr)[0]||null;
const kopiera=async t=>{try{await navigator.clipboard.writeText(t);return true}catch{const a=el('textarea','',document.body);a.value=t;a.style.cssText='position:fixed;opacity:0';a.select();let ok=false;try{ok=document.execCommand('copy')}catch{}a.remove();return ok}};
const dela=async d=>{if(navigator.share)try{return await navigator.share({title:d.rubrik,text:d.text,url:d.url})}catch(e){if(e?.name==='AbortError')return}saga(await kopiera(d.text+' '+d.url)?'Länken är kopierad. Klistra in den i ett meddelande.':'Länken gick inte att kopiera i den här webbläsaren.')};
const saknad=x=>{const n=x.t==='n',d=n?x.v.split('|'):[];return{id:n?id(x.v):x.id||id(x.v||'x'),namn:n?nyckelnamn(x.v):x.v||'En vara',bilder:[],set:d[0]||'',typ:'',spel:'pokemon',alla:[],kr:0}};
const ritaOnska=()=>{const r=$('onska'),h=document.querySelector('h1'),l=LISTA.las(location.hash);r.textContent='';h.textContent=l?LISTA.rubrik(l.namn):'Önskelista';document.title=(l?LISTA.rubrik(l.namn):'Önskelista med samlarkort')+' | Packtown';matt();
 if(!P.length&&!FEL){el('p','Hämtar lagret från butikerna.',r,'ltext');return}
 if(!l){const m=mina();if(!m.length){const t=el('div','',r,'tom');el('b','Din önskelista är tom.',t);el('p','Tryck på hjärtat på det du önskar dig. Sedan kan du skicka listan till familj och vänner, så ser de var allt finns och vad som är billigast.',t);const a=el('a','Välj bland korten',t,'knapp gul');a.href='/';return}
  el('p','Skicka dina hjärtan till familj och vänner. De ser var allt finns och vilken butik som är billigast.',r,'ltext');
  LISTA.ruta(r,{dela,kopiera:async d=>saga(await kopiera(d.url)?'Länken är kopierad.':'Länken gick inte att kopiera i den här webbläsaren.'),saker:m.map(x=>{const p=viaId.get(x.id);return{namn:x.namn,under:p?`${kronor(p.kr)} hos ${kedja(p.alla[0].butik)}`:'Slut just nu',bild:f=>bild(p||{...x,bilder:x.bilder||[]},f),sak:p?.alla[0].jfr&&!SORT[p.spel]?{t:'n',v:p.nyckel}:{t:'v',id:x.id,v:p?p.namn:x.namn}}})});return}
 if(!l.saker.length){const t=el('div','',r,'tom');el('b','Den här listan gick inte att läsa.',t);el('p','Länken kan ha klippts av på vägen. Be om en ny.',t);const a=el('a','Se allt som finns i lager',t,'knapp gul');a.href='/';return}
 if(!P.length){el('p',FEL,r,'tom');return}
 const saker=l.saker.filter(x=>x.t!=='s').map(x=>({x,p:letaUpp(x)})),finns=saker.filter(s=>s.p),hem=finns.filter(s=>!s.p.bara),sok=l.saker.filter(x=>x.t==='s').map(x=>{const o=enkel(x.v).split(/\s+/).filter(Boolean),t=traffar(P,o).slice().sort((a,b)=>b.butiker-a.butiker);return{x,t}});
 const topp=el('p','',r,'ltext');if(saker.length){el('b',finns.length===saker.length?saker.length===1?'Finns att köpa just nu.':saker.length===2?'Båda sakerna finns att köpa just nu.':`Alla ${saker.length} saker finns att köpa just nu.`:finns.length?`${finns.length} av ${saker.length} saker finns att köpa just nu.`:'Inget på listan finns i lager just nu.',topp);if(hem.length>1)topp.append(` Tar du billigaste butiken för varje sak kostar ${hem.length===saker.length?(saker.length===2?'de':'allt'):`de ${hem.length} som går att beställa`} ${kronor(hem.reduce((s,x)=>s+x.p.kr,0))}, utan frakt.`);if(sok.length)topp.append(' Listan har också '+(sok.length===1?'ett set eller sökord':'set och sökord')+' att välja ur.')}
 else topp.append('Tryck på ett set för att se vad som finns i lager.');
 if(hem.length){const k=el('div','',r,'lkop'),b=el('button',hem.length>1?`Lägg ${hem.length===saker.length?'allt':'de '+hem.length+' som finns'} i korgen`:'Lägg i korgen',k,'knapp gul');b.type='button';b.onclick=()=>{for(const s of hem)if(!KORG.har(s.p.id))KORG.lagg(s.p);location.href='/korgen/'};el('p','Korgen räknar ut vilka butiker som blir billigast tillsammans, med frakten inräknad.',k)}
 const g=el('div','',r,'rutnat');for(const{x,p}of saker.sort((a,b)=>!a.p-!b.p))if(p)kort(p,g,{under:(p.bara?'I hyllan hos ':p.butiker>1?'Billigast hos ':'Hos ')+kedja(p.alla[0].butik)});else kort(saknad(x),g,{lapp:'Slut just nu',under:'Titta in igen om några dagar',slut:true});
 for(const{x,t}of sok){const a=el('a','',g,'kort lset'),b=el('span','',a,'oppna');a.href='/?sok='+encodeURIComponent(x.v);bild(t.find(p=>p.bilder.length)||{bilder:[],set:x.v},el('span','',b,'bild'));el('b',x.v,b);if(t.length)el('span','från '+kronor(Math.min(...t.map(p=>p.kr))),b,'pris');el('small',t.length?'Något av '+st(t.length,'vara','varor')+' i lager':'Inget i lager just nu',b)}
 const n=el('div','',r,'legen');el('h2','Gör en egen önskelista',n);el('p','Tryck på hjärtat på det du vill ha och skicka länken. Det är gratis och du behöver inget konto.',n);const a=el('a','Välj bland korten',n,'knapp gul');a.href='/'};
addEventListener('hashchange',()=>{if(LISTSIDA){ritaOnska();scrollTo(0,0)}});

const forboka=()=>FORBOK.starta({rot:()=>$('forbok'),hamta:()=>hamta('forbok.json'),spel:SPEL,annons,lank:(a,u)=>{a.classList.contains('fkort')?tillButik(a,u):(a.href=u,a.target='_blank',a.rel='noopener')},
 kalender,bild:(v,far)=>bild({bilder:[v.bild].filter(saker),set:v.set,typ:v.typ},far)});
// iPhone öppnar en kalenderfil direkt. Filerna ligger färdiga på sidan, för iPhone litar inte alltid på en som görs i webbläsaren. Alla andra får välja kalender, och det gör iPhone också om filen inte hunnit göras.
const IPHONE=/iPhone|iPad|iPod/.test(navigator.userAgent)||/Macintosh/.test(navigator.userAgent)&&navigator.maxTouchPoints>1;let slappfiler=null;
if(FORBOKSIDA&&IPHONE)fetch('/slapp/index.json').then(r=>r.ok?r.json():[]).then(l=>slappfiler=new Set(l)).catch(()=>{});
const kalender=(s,k)=>{if(IPHONE&&slappfiler?.has(s.fil)){location.href='/slapp/'+s.fil;return}
 const v=el('div','');v.className='fkalval';const g=el('a','Google Kalender',v),a=el('a','Annan kalender',v);g.href=FORBOK.google(s);g.target='_blank';g.rel='noopener';a.href=URL.createObjectURL(new Blob([FORBOK.ics(s)],{type:'text/calendar'}));a.download=s.fil;a.onclick=()=>saga('Öppna filen som laddas ner, så läggs släppet in i din kalender.');k.replaceWith(v);g.focus({preventScroll:true})};
// Automaterna. Platsen frågas det efter först när man trycker på Närmast mig, och den lämnar aldrig webbläsaren.
let harar=null,letar=false,platsfel='';
const automater=()=>AUTOMAT.starta({rot:()=>$('automater'),hamta:async()=>{const r=await fetch('https://raw.githubusercontent.com/WissamRipple/Packdrop/automater/automater.json');if(!r.ok)throw r.status;return r.json()},lank:(a,u)=>{a.href=u;a.target='_blank';a.rel='noopener'},
 plats:()=>({ll:harar&&harar.ll,exakt:!!harar,cirka:!!harar&&harar.m>1500,namn:'dig',letar,fel:platsfel}),
 fraga:()=>{if(!navigator.geolocation){platsfel='Webbläsaren kan inte visa din plats. Välj område här under i stället.';return AUTOMAT.rita()}letar=true;platsfel='';AUTOMAT.rita();navigator.geolocation.getCurrentPosition(p=>{letar=false;harar={ll:[p.coords.latitude,p.coords.longitude],m:p.coords.accuracy};AUTOMAT.rita()},e=>{letar=false;platsfel=e.code===1?'Webbläsaren fick inte dela din plats. Välj område här under i stället.':'Det gick inte att hitta din plats just nu. Välj område här under, eller prova igen.';AUTOMAT.rita()},{timeout:12000,maximumAge:3e5})},
 tipsa:()=>location.href='mailto:egmtindustries@gmail.com?subject='+encodeURIComponent('Tips om en kortautomat')+'&body='+encodeURIComponent('Var står automaten? (butik, gata och ort)\n\n\nVad heter den eller vem äger den, om du vet?\n\n')});
if(AUTOMATSIDA){automater();setInterval(()=>document.hidden||AUTOMAT.ladda(),6e5)}
// Kortbutiker nära dig. Hyllorna fylls i när lagret hämtats.
if(window.CENTRERA&&$('centrera')&&matchMedia('(pointer:coarse)').matches)CENTRERA.starta({rot:()=>$('centrera'),upp:()=>$('centrera').scrollIntoView()});
if(NARASIDA)NARA.starta({rot:()=>$('nara'),varor:()=>viaUrl.size?P.flatMap(p=>p.alla.filter(v=>v.hus)):[],bild:(v,far)=>bild({bilder:[v.bild].filter(saker),set:v.set,typ:v.typ},far),visa:v=>visa(viaUrl.get(v.url)),lank:(a,u)=>{a.href=u;a.target='_blank';a.rel='noopener'}});
if(FORBOKSIDA){forboka();setInterval(()=>document.hidden||FORBOK.ladda(),3e5)}
if(KORGSIDA)korgen();start();
}
