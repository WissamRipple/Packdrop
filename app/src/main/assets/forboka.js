// Förboka: vad som går att förhandsboka just nu, och vad som kommer snart. Samma fil används på hemsidan och i appen.
// Sidan som använder den lämnar med sig hur den hämtar listan, ritar bilder och öppnar länkar: FORBOK.starta({rot, hamta, bild, lank, spel}).
window.FORBOK=(()=>{
const MAN='jan feb mars apr maj juni juli aug sep okt nov dec'.split(' '),MANAD='januari februari mars april maj juni juli augusti september oktober november december'.split(' ');
const st=(n,a,b)=>n+' '+(n===1?a:b),el=(t,x,f,k)=>{const e=document.createElement(t);if(x!=null&&x!=='')e.textContent=x;if(k)e.className=k;f&&f.append(e);return e};
const idag=()=>new Date().toLocaleDateString('sv-SE'),om=d=>Math.round((Date.parse(d)-Date.parse(idag()))/864e5),dag=d=>{const[a,m,x]=d.split('-').map(Number);return`${x} ${MANAD[m-1]}${a>new Date().getFullYear()+1||a!==new Date().getFullYear()&&om(d)>330?' '+a:''}`};
const nar=n=>n<1?'idag':n===1?'imorgon':n<15?`om ${n} dagar`:n<61?`om ${Math.round(n/7)} veckor`:`om ${Math.round(n/30.4)} månader`;
const sedan=t=>{const m=Math.max(1,Math.round((Date.now()-t)/6e4));return m<60?m+' min':m<2880?Math.round(m/60)+' tim':Math.round(m/1440)+' dagar'};
let H=null,D=null,fel=false,hamtar=false,boka=1,spel='',butik='';const oppna=new Set();

const CSS=`.fbok{--yta:#1b1a17;--linje:#3a3832;--dov:#bdb8aa;--gul:#ffd500;--rod:#e3170a}
.fbok h1,.fbok h2{font-family:Anton,"Arial Narrow",sans-serif;font-weight:400;line-height:1.12;margin:0;padding:0}.fbok p{margin:0}.fbok section{padding:0;margin:0}
.fbok button,.fbok select{font-family:inherit;font-size:16px;cursor:pointer;-webkit-tap-highlight-color:transparent}
.fbok :focus-visible{outline:3px solid var(--gul);outline-offset:3px}
.fval{display:grid;grid-template-columns:1fr 1fr;gap:8px}.fval button{min-height:60px;padding:6px 10px;display:block;text-align:center;border:2px solid var(--linje);border-radius:14px;background:#000;color:#fff;font-weight:700;line-height:1.25}
.fval small{display:block;font-weight:500;font-size:14px;color:var(--dov)}.fval [aria-pressed=true]{background:var(--gul);border-color:var(--gul);color:#000}.fval [aria-pressed=true] small{color:#000}
.fspel{display:flex;flex-wrap:nowrap;gap:9px;overflow-x:auto;scrollbar-width:none;margin:14px calc(var(--kant,0px)*-1) 0;padding:0 var(--kant,0px)}.fspel::-webkit-scrollbar{display:none}
.fspel button{flex:none;min-height:44px;padding:0 15px;border:2px solid var(--linje);border-radius:12px;background:none;color:#fff;font-weight:600}.fspel [aria-pressed=true]{background:var(--gul);border-color:var(--gul);color:#000}
.frad{display:flex;flex-wrap:wrap;align-items:center;justify-content:space-between;gap:10px 16px;margin-top:14px;color:var(--dov);font-size:15px}.frad select{min-height:44px;max-width:100%;padding:0 12px;border:2px solid var(--linje);border-radius:12px;background:#000;color:#fff;font-weight:600}
.fset{margin-top:38px!important}.fhuvud{display:flex;align-items:center;gap:16px}
.fdag{flex:none;width:66px;height:78px;display:grid;align-content:center;justify-items:center;background:var(--gul);color:#000;font-family:Anton,"Arial Narrow",sans-serif;line-height:1;
 --t:conic-gradient(from 135deg at 50% 0,#000 90deg,transparent 0) 0 0/11px 6px repeat-x;-webkit-mask:var(--t),linear-gradient(#000 0 0) 0 6px/100% calc(100% - 12px) no-repeat,conic-gradient(from -45deg at 50% 100%,#000 90deg,transparent 0) 0 100%/11px 6px repeat-x;mask:conic-gradient(from -45deg at 50% 100%,#000 90deg,transparent 0) 0 0/11px 6px repeat-x,linear-gradient(#000 0 0) 0 6px/100% calc(100% - 12px) no-repeat,conic-gradient(from 135deg at 50% 0,#000 90deg,transparent 0) 0 100%/11px 6px repeat-x}
.fdag b{font-weight:400;font-size:32px}.fdag i{font-style:normal;font-size:16px;margin-top:4px}.fdag.oviss{background:var(--linje);color:#fff}.fdag.oviss b{font-size:24px}
.fhuvud h2{font-size:27px;overflow-wrap:anywhere}.fhuvud p{color:var(--dov);font-size:15px;margin-top:5px}
.fbok .fkal,.fbok .fkalval a{display:inline-flex;align-items:center;min-height:44px;margin-top:9px;padding:0 14px;border:2px solid var(--gul);border-radius:12px;background:none;color:var(--gul);font-weight:700;font-size:15px;text-decoration:none}.fkalval{display:flex;flex-wrap:wrap;gap:0 9px}
.fnat{display:grid;grid-template-columns:repeat(auto-fill,minmax(150px,1fr));gap:24px 14px;margin-top:18px}
.fkort{display:flex;flex-direction:column;position:relative;min-width:0;color:#fff;text-decoration:none}.fbild{display:grid;place-items:center;aspect-ratio:1;border-radius:16px;overflow:hidden;position:relative;background:var(--yta);color:var(--dov);text-align:center;padding:12px;font-size:14px}
.fbild.klar{background:#fff}.fbild img{position:absolute;inset:0;width:100%;height:100%;padding:12px;object-fit:contain;box-sizing:border-box}
.fkort b{font-weight:500;font-size:15px;line-height:1.28;margin-top:10px;display:-webkit-box;-webkit-line-clamp:3;-webkit-box-orient:vertical;overflow:hidden}
.fpris{font-family:Anton,"Arial Narrow",sans-serif;font-size:24px;line-height:1.2;margin-top:5px;white-space:nowrap}.fkort small{color:var(--dov);font-size:14px;line-height:1.35;margin-top:1px}
.flapp{position:absolute;left:8px;top:8px;z-index:1;background:var(--rod);color:#fff;font-size:13px;font-weight:700;line-height:1.4;padding:3px 9px;border-radius:7px}
.fknapp{margin-top:auto;padding-top:10px}.fknapp span{display:grid;place-items:center;min-height:44px;border-radius:12px;background:var(--gul);color:#000;font-weight:700;font-size:16px}.fkort.snart .fknapp span{background:none;border:2px solid var(--linje);color:#fff}
.fbok .funder{color:var(--dov);font-size:15px;margin-top:5px}.flank{list-style:none;margin:14px 0 0;padding:0}.flank a{display:block;padding:14px 0;border-top:1px solid var(--linje);color:#fff;text-decoration:none}.flank li:last-child a{border-bottom:1px solid var(--linje)}.flank b{display:block;font-size:17px;text-decoration:underline;text-underline-offset:3px;text-decoration-color:var(--gul)}.flank small{color:var(--dov);font-size:14px;line-height:1.4}
.fler{display:block;width:100%;min-height:50px;margin-top:20px;border:2px solid var(--linje);border-radius:14px;background:none;color:#fff;font-weight:700}
.ftom{margin-top:30px;padding:26px 22px;border-radius:18px;background:var(--yta);line-height:1.5}.ftom b{display:block;font-size:19px;margin-bottom:6px}.ftom button{margin-top:16px;min-height:48px;padding:0 20px;border:0;border-radius:12px;background:var(--gul);color:#000;font-weight:700}
.ffin{color:var(--dov);font-size:14px;line-height:1.5;margin-top:36px!important}
@media(min-width:900px){.fval{max-width:560px}.fnat{grid-template-columns:repeat(auto-fill,minmax(185px,1fr));gap:32px 20px}.fspel{flex-wrap:wrap}.fhuvud h2{font-size:34px}.fset{margin-top:52px!important}}
@media(hover:hover){.fkort:hover b{text-decoration:underline}.fspel button:hover,.fler:hover,.fval button:hover{border-color:var(--gul)}}`;

// Varor med samma set hör ihop. Det som är ensamt om sitt datum samlas månad för månad, annars blir det en rubrik för varje kort.
const ORDN=['display','etb','ovrigt','booster'];
const grupper=l=>{const g=new Map(),till=(k,x,v)=>{let y=g.get(k);if(!y)g.set(k,y={k,...x,v:[]});y.v.push(v)};
  const n=new Map();for(const v of l){const k=v.spel+'|'+(v.set||'|'+v.datum);n.set(k,(n.get(k)||0)+1)}
  for(const v of l){const k=v.spel+'|'+(v.set||'|'+v.datum);if(!v.datum)till('utan',{utan:1,datum:''},v);else if(n.get(k)>(v.set?1:3)&&!v.text)till(k,{set:v.set,spel:v.spel},v);else till('m'+v.datum.slice(0,7),{manad:1,datum:v.datum.slice(0,8)+'31'},v)}
  for(const x of g.values()){if(!x.manad&&!x.utan){const n=new Map();for(const v of x.v)n.set(v.datum,(n.get(v.datum)||0)+1);x.datum=[...n].sort((a,b)=>b[1]-a[1]||(a[0]<b[0]?-1:1))[0][0]}
    x.v.sort(x.manad?(a,b)=>a.datum<b.datum?-1:a.datum>b.datum?1:ORDN.indexOf(a.typ)-ORDN.indexOf(b.typ):(a,b)=>ORDN.indexOf(a.typ)-ORDN.indexOf(b.typ)||(a.kr||1e9)-(b.kr||1e9)||a.namn.localeCompare(b.namn,'sv'))}
  return[...g.values()].sort((a,b)=>(a.datum||'9')<(b.datum||'9')?-1:(a.datum||'9')>(b.datum||'9')?1:b.v.length-a.v.length)};

// "Hellbreak TCG" säger mer än "Fler kortspel". Det som alla namn i gruppen börjar med blir rubrik.
const borjan=l=>{const o=l.map(v=>v.namn.split(/\s+/));let n=0;while(n<8&&o.every(x=>x.length>n+1&&x[n]===o[0][n]))n++;const t=o[0].slice(0,n).join(' ').replace(/[\s:,(│|–-]+$/,'');return t.length>5?t:''};
const alla=()=>(D?.varor||[]).filter(v=>/^https:\/\//.test(v.url||'')&&(!v.datum||v.datum>=idag()));
// Alla släpp med datum, som sidan kan visa dem. Används när kalenderfilerna till iPhone görs färdiga (vakt/kalender.mjs).
const slappen=(d,SPEL)=>{D=d;const ut=new Map(),lagg=(namn,spel,datum)=>{if(om(datum)<1)return;const s=slapp(namn,spel,datum,spel==='ovriga'?'':SPEL[spel]);ut.set(s.fil,s)};
  for(const v of alla())if(v.set&&v.datum&&!v.text)lagg(v.set,v.spel,v.datum);for(const b of[0,1])for(const g of grupper(alla().filter(v=>v.boka===b)))if(!g.manad&&!g.utan)lagg(g.set||borjan(g.v)||(g.spel==='ovriga'?'Fler kortspel':SPEL[g.spel]),g.spel,g.datum);return[...ut.values()]};
const urval=()=>alla().filter(v=>v.boka===boka);
const kort=(v,g,far)=>{const a=el('a','',far,'fkort'+(v.boka?'':' snart')),y=el('span','',a,'fbild');H.lank(a,v.url);H.bild(v,y);
  if(v.lagst&&v.boka)el('span','Billigast',a,'flapp');else if(v.boka&&v.sedd&&Date.now()/1e3-v.sedd<172800&&v.sedd>(D.varor.reduce((m,x)=>Math.min(m,x.sedd||9e9),9e9)+3600))el('span','Ny',a,'flapp');
  el('b',v.namn,a);if(v.pris)el('span',v.pris.replace(/ /g,'\u00a0'),a,'fpris');el('small',v.butik+(H.annons?.(v.url)?' (annonslänk)':''),a);
  if(g.manad||g.utan){if(!spel&&v.spel!=='ovriga')el('small',H.spel[v.spel],a);if(v.datum)el('small','Släpps '+(v.text||dag(v.datum)),a)}else if(v.datum!==g.datum)el('small','Butiken skriver '+dag(v.datum),a);
  if(v.sprak&&v.sprak!=='en')el('small',{ja:'Japanska',zh:'Kinesiska',ko:'Koreanska'}[v.sprak]||'',a);if(v.fraga&&v.boka)el('small','Du betalar när butiken sagt ja',a);const k=el('span','',a,'fknapp');el('span',v.boka?v.fraga?'Skicka förfrågan':'Förboka':'Se hos butiken',k)};
const VISA=()=>matchMedia('(min-width:900px)').matches?10:6;

// ---- Släppet i mobilens kalender. Påminnelsen läggs klockan 9 svensk tid, för kalendrar plingar sällan för heldagar. ----
const klocka9=d=>{const t=Date.parse(d+'T08:00:00Z'),h=+new Intl.DateTimeFormat('sv-SE',{timeZone:'Europe/Stockholm',hour:'numeric',hourCycle:'h23'}).format(t);return t-(h-9)*36e5};
const slug=t=>t.normalize('NFD').replace(/\p{M}/gu,'').toLowerCase().replace(/[^a-z0-9]+/g,'-').replace(/^-|-$/g,''),utc=t=>new Date(t).toISOString().replace(/[-:]|\.\d+/g,'');
const slapp=(namn,spel,datum,spelnamn)=>{const heter=namn===spelnamn?`Nya ${namn}-produkter`:namn==='Fler kortspel'?'Nya kortspel':spelnamn&&!namn.toLowerCase().includes(spelnamn.toLowerCase())?`${namn} (${spelnamn})`:namn;return{titel:heter+' släpps',datum,start:klocka9(datum),fil:`${spel}-${slug(namn)}-${datum}.ics`,lank:'https://packtown.se/forboka/',
  text:`${heter} släpps ${+datum.slice(8)} ${MANAD[+datum.slice(5,7)-1]}. Se vilka svenska butiker som har det och vad det kostar: https://packtown.se/forboka/\n\nDatumet kan ändras, så titta gärna in på Packtown några dagar innan.`}};
// Kalenderfilen som iPhone, Samsung och Outlook läser. Raderna får vara högst 75 tecken, så långa rader viks.
const ics=(s,nu=Date.now())=>{const fri=t=>t.replace(/\\/g,'\\\\').replace(/([;,])/g,'\\$1').replace(/\n/g,'\\n'),vik=r=>{const b=new TextEncoder(),ut=[];let rad='',n=0;for(const c of r){const m=b.encode(c).length;if(n+m>73){ut.push(rad);rad=' ';n=1}rad+=c;n+=m}return[...ut,rad].join('\r\n')};
  return['BEGIN:VCALENDAR','VERSION:2.0','PRODID:-//Packtown//Slapp//SV','CALSCALE:GREGORIAN','METHOD:PUBLISH','BEGIN:VEVENT','UID:'+s.fil.replace(/-\d{4}-\d\d-\d\d\.ics$/,'')+'@packtown.se','DTSTAMP:'+utc(nu),'DTSTART:'+utc(s.start),'DTEND:'+utc(s.start+18e5),'SUMMARY:'+fri(s.titel),'DESCRIPTION:'+fri(s.text),'URL:'+s.lank,'TRANSP:TRANSPARENT','BEGIN:VALARM','ACTION:DISPLAY','TRIGGER:PT0M','DESCRIPTION:'+fri(s.titel),'END:VALARM','END:VEVENT','END:VCALENDAR'].map(vik).join('\r\n')+'\r\n'};
const google=s=>{const t=x=>utc(x);return'https://calendar.google.com/calendar/render?action=TEMPLATE&text='+encodeURIComponent(s.titel)+'&dates='+t(s.start)+'/'+t(s.start+18e5)+'&ctz=Europe/Stockholm&details='+encodeURIComponent(s.text)};

const ladda=async()=>{if(hamtar)return;hamtar=true;fel=false;try{const s=await H.hamta(),d=typeof s==='string'?JSON.parse(s):s;if(!Array.isArray(d?.varor))throw 0;D=d}catch{fel=!D}hamtar=false;rita()};
const rita=()=>{const r=H?.rot();if(!r)return;if(!document.getElementById('fbokcss')){const s=el('style',CSS,document.head);s.id='fbokcss'}
  r.textContent='';r.className='fbok';
  if(!D){const t=el('div','',r,'ftom');if(fel){el('b','Förhandsbokningarna gick inte att hämta.',t);el('p','Kontrollera att du är uppkopplad och försök igen.',t);const b=el('button','Försök igen',t);b.type='button';b.onclick=()=>{fel=false;rita();ladda()}}else el('b','Hämtar förhandsbokningarna.',t);return}
  if(D.kollat&&Date.now()-D.kollat>1728e5){const t=el('div','',r,'ftom');el('b','Butikerna har inte gått att läsa på ett tag.',t);el('p','Förbokningarna kommer tillbaka av sig själva när det fungerar igen.',t);return}
  if(H.ett)spel=H.ett;let l=urval();const antal=b=>alla().filter(v=>v.boka===b).length;
  const val=el('div','',r,'fval');for(const[b,t]of[[1,'Går att boka nu'],[0,'Kommer snart']]){const k=el('button',t,val);k.type='button';k.setAttribute('aria-pressed',boka===b);el('small',st(antal(b),'vara','varor'),k);k.onclick=()=>{boka=b;butik='';if(spel&&!urval().some(v=>v.spel===spel))spel='';rita()}}
  const n=new Map();for(const v of l)n.set(v.spel,(n.get(v.spel)||0)+1);if(spel&&!n.has(spel))spel='';
  if(n.size>1){const s=el('div','',r,'fspel');s.setAttribute('role','group');s.setAttribute('aria-label','Kortspel');for(const[g,t]of[['','Alla'],...Object.entries(H.spel).filter(([g])=>n.has(g)).sort((a,b)=>(b[0]==='pokemon')-(a[0]==='pokemon')||(a[0]==='ovriga')-(b[0]==='ovriga')||n.get(b[0])-n.get(a[0]))]){const b=el('button',t,s);b.type='button';b.setAttribute('aria-pressed',spel===g);b.onclick=()=>{const x=s.scrollLeft;spel=g;butik='';rita();const y=H.rot().querySelector('.fspel');if(y)y.scrollLeft=x}}}
  if(spel)l=l.filter(v=>v.spel===spel);
  const B=new Map();for(const v of l)B.set(v.butik,(B.get(v.butik)||0)+1);if(butik&&!B.has(butik))butik='';
  const rad=el('div','',r,'frad');el('span',D.kollat?`Kollat för ${sedan(D.kollat)} sedan`:'',rad);if(B.size>1){const s=el('select','',rad);s.setAttribute('aria-label','Butik');s.add(new Option(`Alla ${B.size} butiker`,''));for(const[b,x]of[...B].sort((a,b)=>b[1]-a[1]))s.add(new Option(`${b} (${x})`,b));s.value=butik;s.onchange=()=>{butik=s.value;rita()}}
  if(butik)l=l.filter(v=>v.butik===butik);
  if(!l.length){const t=el('div','',r,'ftom');el('b',boka?'Inget går att förhandsboka just nu.':'Inget är på gång just nu.',t);el('p','Butikerna läses flera gånger i timmen. Titta in igen lite senare.',t);return}
  const G=grupper(l);for(const g of G){const s=el('section','',r,'fset'),h=el('div','',s,'fhuvud'),d=el('span','',h,'fdag'+(g.manad||g.utan?' oviss':'')),[,m,x]=(g.datum||'0-0-0').split('-').map(Number);d.setAttribute('aria-hidden','true');
    el('b',g.utan?'?':g.manad?MAN[m-1]:x,d);if(!g.manad&&!g.utan)el('i',MAN[m-1],d);
    const t=el('div','',h),namn=g.utan?'Utan datum':g.manad?(G.some(x=>x!==g&&x.datum.slice(0,7)===g.datum.slice(0,7))?'Mer i ':'Släpps i ')+MANAD[m-1]:g.set||borjan(g.v)||(g.spel==='ovriga'?'Fler kortspel':H.spel[g.spel]);el('h2',namn,t);
    el('p',g.utan?'Butiken har inte skrivit när de släpps':g.manad?st(g.v.length,'vara','varor'):(namn!==H.spel[g.spel]&&g.spel!=='ovriga'?H.spel[g.spel].replace(/([^!])$/,'$1.')+' ':'')+`Släpps ${dag(g.datum)}, ${nar(om(g.datum))}`,t);
    if(H.kalender&&!g.manad&&!g.utan&&om(g.datum)>0){const s=slapp(namn,g.spel,g.datum,g.spel==='ovriga'?'':H.spel[g.spel]),k=el('button','Lägg i kalendern',t,'fkal');k.type='button';k.setAttribute('aria-label',`Lägg in när ${namn} släpps i kalendern`);k.onclick=()=>H.kalender(s,k)}
    const f=el('div','',s,'fnat'),max=oppna.has(g.k)||g.v.length<=VISA()+1?g.v.length:VISA();for(const v of g.v.slice(0,max))kort(v,g,f);
    if(max<g.v.length){const b=el('button',`Visa alla ${g.v.length}`+(g.set?' från '+g.set:''),s,'fler');b.type='button';b.onclick=()=>{oppna.add(g.k);b.remove();for(const v of g.v.slice(max))kort(v,g,f)}}}
  if(boka&&D.lankar?.length){const s=el('section','',r,'fset');el('h2','Fler butiker med förbokningar',s);el('p','De här läser Packtown inte av sig själv. Kolla deras egna sidor.',s,'funder');const u=el('ul','',s,'flank');for(const x of D.lankar){const a=el('a','',el('li','',u));H.lank(a,x.spel?.[spel]||x.url);el('b',x.namn,a);el('small',x.om,a)}}
  el('p','Du bokar hos butiken, och det är deras villkor som gäller. Datum och priser är butikernas egna och kan ändras.',r,'ffin')};
return{slapp,slappen,ics,google,starta(h){H=h;rita();ladda()},rita,ladda,antal:()=>alla().filter(v=>v.boka).length};
})();
