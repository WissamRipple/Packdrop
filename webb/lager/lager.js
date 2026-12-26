// Lagret just nu, direkt från samma uppgifter som appen använder. Samma regler för vad som är samma vara som i appen.
{
const DATA='https://raw.githubusercontent.com/WissamRipple/Packdrop/data/';
const TYPER=[['','Allt'],['booster','Booster'],['etb','Elite Trainer Box'],['display','Booster box'],['ovrigt','Boxar och lekar']],SPRAK={en:'Engelska',ja:'Japanska',zh:'Kinesiska',ko:'Koreanska'};
const FORM={upc:'Ultra-Premium Collection',pack:'Booster',etb:'Elite Trainer Box',pcetb:'Pokémon Center Elite Trainer Box',bundle:'Booster Bundle',box:'Booster Box',case:'Booster Box Case',halva:'Half Booster Box',trepack:'3-pack',check:'Checklane',slim:'Slim Booster',sleeved:'Sleeved Booster'};
const SERIER=['Mega Evolution','Scarlet & Violet','Sword & Shield','Sun & Moon'],TEXT={etb:'ETB',display:'Booster box',booster:'Booster',ovrigt:'Box'};
const $=i=>document.getElementById(i),el=(t,x,f,k)=>{const e=document.createElement(t);if(x!=null&&x!=='')e.textContent=x;if(k)e.className=k;f&&f.append(e);return e};
const enkel=t=>t.normalize('NFD').replace(/\p{M}/gu,'').toLowerCase(),kronor=k=>String(Math.round(k)).replace(/\B(?=(\d{3})+$)/g,'\u00a0')+'\u00a0kr';
// Butikerna skriver ut hela namnet, vi andra säger UPC och ETB. Samma lista finns i Jakt.java och på hemsidan.
const ALIAS=[[/ultra[ -]?premium/,'upc'],[/\bupc\b/,'ultra premium ultra-premium collection'],[/elite trainer/,'etb'],[/\betb\b/,'elite trainer box'],[/super[ -]?premium/,'spc'],[/booster (box|display)/,'booster box display'],[/30th celebration/,'30th anniversary 30 ar jubileum'],[/^celebrations|25th anniversary/,'25th anniversary celebrations'],
  [/(?=.*30th)(?=.*(ultra|upc)).*espeon/,'day'],[/(?=.*30th)(?=.*(ultra|upc)).*umbreon/,'night'],[/(?=.*30th)(?=.*(ultra|upc)).*\bday\b/,'espeon'],[/(?=.*30th)(?=.*(ultra|upc)).*\bnight\b/,'umbreon']];
const medAlias=n=>ALIAS.reduce((s,[m,ord])=>m.test(n)?s+' '+ord:s,n);
const st=(n,a,b)=>n+' '+(n===1?a:b),saker=u=>/^https:\/\//.test(u||'')?u:null,SET=document.body.dataset.set||'';
const nyckelnamn=n=>{const[s,,f,...r]=n.split('|');return`${s} ${FORM[f]||''}${r.length?' '+r.join(' '):''}`.trim()};
const SPEL={"pokemon": "Pokémon", "magic": "Magic", "onepiece": "One Piece", "weiss": "Weiss Schwarz", "lorcana": "Lorcana", "yugioh": "Yu-Gi-Oh!", "riftbound": "Riftbound", "starwars": "Star Wars Unlimited", "dragonball": "Dragon Ball", "digimon": "Digimon", "gundam": "Gundam", "finalfantasy": "Final Fantasy", "fab": "Flesh and Blood", "unionarena": "Union Arena"},ETT=document.body.dataset.spel||(SET?'pokemon':'');
let P=[],typ='',spel=ETT,sprak='',visat=40;

const rakna=varor=>{const g=new Map(),ut=[];
 for(const v of varor){if(!v.kr||!saker(v.url)||SET&&v.set!==SET)continue;let p=v.jfr&&g.get(v.nyckel);if(!p){p={alla:[],spel:v.spel||'pokemon',typ:v.typ,set:v.set||'',sprak:v.sprak||'',nyckel:v.nyckel||''};ut.push(p);if(v.jfr)g.set(v.nyckel,p)}p.alla.push(v)}
 for(const p of ut){p.alla.sort((a,b)=>a.kr-b.kr);const k=p.alla.map(v=>v.kr),m=k.length>>1;p.kr=k[0];p.max=k.at(-1);p.mitt=k.length%2?k[m]:(k[m-1]+k[m])/2;p.butiker=new Set(p.alla.map(v=>v.butik)).size;
  p.namn=p.alla.length>1&&p.nyckel.split('|').length<4?nyckelnamn(p.nyckel):p.alla[0].namn;p.sok=enkel(SPEL[p.spel]+' '+p.set+' '+p.set.replace('-','')+' '+p.namn+' '+p.alla.map(v=>medAlias(enkel(v.namn))+' '+v.butik).join(' '))}
 return ut};

const bild=(p,far)=>{const kvar=[...new Set(p.alla.map(v=>v.bild).filter(saker))].sort((a,b)=>/shopify/.test(b)-/shopify/.test(a)).slice(0,4);
 const prova=()=>{const u=kvar.shift();far.textContent='';far.classList.remove('klar');if(!u){far.textContent=p.set&&!SERIER.includes(p.set)?p.set:TEXT[p.typ]||'';return}
  const i=new Image();i.alt='';i.loading='lazy';i.decoding='async';i.referrerPolicy='no-referrer';i.onload=()=>i.naturalWidth>40?far.classList.add('klar'):prova();i.onerror=prova;i.src=/cdn\.shopify\.com/.test(u)?u+(u.includes('?')?'&':'?')+'width=200':u;far.append(i)};prova()};

const rad=(p,far)=>{const d=el('details',null,far),s=el('summary',null,d);bild(p,el('div',null,s,'bild'));const m=el('div',null,s);el('b',p.namn,m);
 el('small',[ETT?'':SPEL[p.spel],p.butiker>1?p.butiker+' butiker':p.alla[0].butik,(SPRAK[p.sprak]||'').toLowerCase()].filter(Boolean).join(', '),m);
 if(p.butiker>=4&&p.mitt-p.kr>=30&&p.kr<=p.mitt*.88)el('span',Math.round(100-100*p.kr/p.mitt)+' % under mittpriset',m,'fynd');
 const h=el('div',kronor(p.kr),s,'pris');if(p.max>p.kr)el('small','till '+kronor(p.max),h);
 d.addEventListener('toggle',()=>{if(!d.open||d.dataset.klar)return;d.dataset.klar=1;const u=el('ul',null,el('div',null,d,'hos'));
  for(const v of p.alla){const l=el('li',null,u),a=el('a',null,l);el('span',v.butik+(v.annons?' (annonslänk)':''),a);a.href=v.url;a.rel='noopener'+(v.annons?' sponsored':'');
   el('small',v.nat===false?'I varuhus: '+(v.hus?Object.keys(v.hus):v.stader||[]).join(', '):v.namn,a);el('em',kronor(v.kr),l)}})};

const rita=()=>{const ord=enkel($('sok').value).trim().split(/\s+/).filter(Boolean),bas=P.filter(p=>ord.every(o=>p.sok.includes(o)));
 const l=bas.filter(p=>(!spel||p.spel===spel)&&(!typ||p.typ===typ)&&(!sprak||p.sprak===sprak)),o=$('ordning').value;
 l.sort(o==='kr'?(a,b)=>a.kr-b.kr:o==='dyr'?(a,b)=>b.kr-a.kr:(a,b)=>b.butiker-a.butiker||a.kr-b.kr);
 const f=$('lista');f.textContent='';$('antal').textContent=st(l.length,'vara','varor')+' i lager';
 l.slice(0,visat).forEach(p=>rad(p,f));$('fler').hidden=l.length<=visat;$('fler').textContent=`Visa fler (${l.length-visat} till)`;
 if(!l.length)el('p',P.length?'Inget i lager som passar just nu. Prova ett annat ord eller ta bort ett filter.':`${SET||SPEL[ETT]||'Inget'} finns inte i lager hos butikerna just nu. Appen säger till när det fylls på.`,f,'tom');
 for(const b of document.querySelectorAll('#spel button'))b.setAttribute('aria-pressed',b.value===spel);for(const b of document.querySelectorAll('#typer button'))b.setAttribute('aria-pressed',b.value===typ);for(const b of document.querySelectorAll('#sprak button'))b.setAttribute('aria-pressed',b.value===sprak)};

const knappar=(far,lista,vald)=>{for(const[v,n]of lista){const b=el('button',n,far);b.type='button';b.value=v;b.onclick=()=>{vald(v);visat=40;rita()}}};
const start=async()=>{const q=new URLSearchParams(location.search);if(q.get('sok'))$('sok').value=q.get('sok').slice(0,80);
 try{const hamta=async f=>{for(let n=0;;n++)try{const r=await fetch(DATA+f);if(!r.ok)throw r.status;return await r.json()}catch(e){if(n>2)throw e;await new Promise(k=>setTimeout(k,1500*(n+1)))}};
  const[varor,larm,andra]=await Promise.all([ETT&&ETT!=='pokemon'?[]:hamta('varor.json'),hamta('larm.json'),ETT==='pokemon'?[]:hamta('spelvaror.json')]);
  P=rakna([...varor,...andra.filter(v=>!ETT||v.spel===ETT)]);const min=Math.max(1,Math.round((Date.now()-larm.kollat)/6e4)),lage=$('lage');lage.textContent='';el('b',larm.butiker.length+' butiker',lage);lage.append(' kollades '+(min<60?min+' min':Math.round(min/60)+' tim')+' sedan. Priserna är utan frakt.');
  if(min>180)el('div','Uppgifterna är gamla just nu. Kolla hos butiken.',lage);
  const t=new Set(P.map(p=>p.typ)),s=new Set(P.map(p=>p.sprak));if(!ETT){const g=new Set(P.map(p=>p.spel));knappar($('spel'),[['','Alla spel'],...Object.entries(SPEL).filter(([v])=>g.has(v))],v=>spel=v)}
  knappar($('typer'),TYPER.filter(([v])=>!v||t.has(v)),v=>typ=v);
  const sp=Object.entries(SPRAK).filter(([v])=>s.has(v));if(sp.length>1)knappar($('sprak'),[['','Alla språk'],...sp],v=>sprak=v);
  $('verktyg').hidden=false;let vanta;$('sok').addEventListener('input',()=>{clearTimeout(vanta);vanta=setTimeout(()=>{visat=40;rita();const o=$('sok').value.trim();history.replaceState(null,'',location.pathname+(o?'?sok='+encodeURIComponent(o):''))},180)});
  $('ordning').onchange=rita;$('fler').onclick=()=>{visat+=40;rita()};rita()}
 catch(e){$('lage').textContent='Lagret gick inte att hämta just nu. Prova att ladda om sidan om en stund.'}};
start();
}
