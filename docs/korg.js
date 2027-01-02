// Korgen: räknar ut var hela köpet blir billigast med frakten inräknad. Samma fil används på hemsidan och i appen.
// Sidan som använder den lämnar med sig hur den ritar bilder och öppnar varor: KORG.starta({rot, hitta, bild, ...}).
window.KORG=(()=>{
const MINNE='korg',KRYSS='korgkryss',ANTAGEN=149;
const minns=(k,v)=>{try{if(v===undefined)return JSON.parse(localStorage.getItem(k));localStorage.setItem(k,JSON.stringify(v))}catch{return null}};
const kr=k=>String(Math.round(k)).replace(/\B(?=(\d{3})+$)/g,'\u00a0')+'\u00a0kr',st=(n,a,b)=>n+' '+(n===1?a:b),och=l=>l.length<2?l.join(''):l.slice(0,-1).join(', ')+' och '+l.at(-1);

// ---- Uträkningen ----
// frakt: {butik:{steg:[[från,kronor],...],minst,kalla}}. Steget är det butiken skriver på sin egen sida, till exempel 0 kr från 2 000 kr.
// null betyder att butiken visar priset först i kassan. Det gissar vi aldrig på, det står "+ frakt" i stället.
const fraktFor=(f,summa)=>{let k=null;for(const[fran,pris]of f?.steg||[])if(summa>=fran)k=pris;return k};
// rader: [{id,antal,erb:[{butik,kr,...}]}], bara sådant som går att beställa hem.
const rakna=(rader,frakt)=>{
  const n=rader.length,B=new Map();
  rader.forEach((r,i)=>{for(const e of r.erb){let b=B.get(e.butik);if(!b)B.set(e.butik,b={namn:e.butik,f:frakt[e.butik],erb:Array(n).fill(null)});if(!b.erb[i]||e.kr<b.erb[i].kr)b.erb[i]=e}});
  const S=[...B.values()].map(b=>({...b,pris:b.erb.map((e,i)=>e?e.kr*rader[i].antal:Infinity)}));
  // Visar butiken inte frakten räknar vi högt, 149 kr, när vi väljer. Vinner den ändå är den billigast även med dyr frakt. Summan visar aldrig den siffran.
  const vikt=(b,summa)=>{const k=fraktFor(b.f,summa);return k==null?ANTAGEN:k+(b.f.minst&&k?20:0)};
  const kostnad=(M,val)=>{const s=new Map();val.forEach((v,i)=>s.set(v,(s.get(v)||0)+M[v].pris[i]));let t=0;for(const[v,x]of s)t+=x+vikt(M[v],x);return t};
  // Fördelar varorna på butikerna i M. Få varor provas på alla sätt, annars flyttas en vara i taget så länge det blir billigare.
  const fordela=(M,tak)=>{const m=M.length,val=Array(n);let botten=0;for(let i=0;i<n;i++){let b=0;for(let j=1;j<m;j++)if(M[j].pris[i]<M[b].pris[i])b=j;val[i]=b;botten+=M[b].pris[i]}
    if(botten===Infinity||botten>=tak)return null;let bast=kostnad(M,val);if(m===1)return{val,t:bast};
    if(m**n<=3000){const p=Array(n).fill(0);for(;;){let ok=true;for(let i=0;i<n;i++)if(M[p[i]].pris[i]===Infinity){ok=false;break}if(ok){const t=kostnad(M,p);if(t<bast-.001){bast=t;p.forEach((v,i)=>val[i]=v)}}let i=0;while(i<n&&++p[i]===m)p[i++]=0;if(i===n)break}return{val,t:bast}}
    for(let igen=true;igen;){igen=false;for(let i=0;i<n;i++)for(let j=0;j<m;j++)if(j!==val[i]&&M[j].pris[i]<Infinity){const f=val[i];val[i]=j;const t=kostnad(M,val);if(t<bast-.001){bast=t;igen=true}else val[i]=f}
      // Flytta allt från en butik till en annan, så att en hel frakt försvinner.
      for(let a=0;a<m;a++)for(let b=0;b<m;b++)if(a!==b){const nytt=val.map((v,i)=>v===a&&M[b].pris[i]<Infinity?b:v),t=kostnad(M,nytt);if(t<bast-.001){bast=t;nytt.forEach((v,i)=>val[i]=v);igen=true}}}
    return{val,t:bast}};
  const basta=k=>{let bast=null;const prova=M=>{const r=fordela(M,bast?bast.t:Infinity);if(r&&(!bast||r.t<bast.t-.001))bast={M,...r}};
    // De butiker som är billigast på något räcker långt, men alla får vara med så länge de är få nog.
    if(k===1)for(const a of S)prova([a]);
    else if(k===2)for(let i=0;i<S.length;i++)for(let j=i+1;j<S.length;j++)prova([S[i],S[j]]);
    else for(let i=0;i<S.length;i++)for(let j=i+1;j<S.length;j++)for(let l=j+1;l<S.length;l++)prova([S[i],S[j],S[l]]);
    return bast};
  if(!n||!S.length)return null;
  const ett=basta(1),tva=n>1?basta(2):null,tre=n>2?basta(3):null;let bast=[ett,tva,tre].filter(Boolean).sort((a,b)=>a.t-b.t)[0]||null;
  // Fler butiker än tre: lägg till en i taget så länge det lönar sig, eller så länge något saknas.
  const bygg=M=>{let nu=fordela(M,Infinity);for(;;){let b=null;for(const x of S)if(!M.includes(x)){const r=fordela([...M,x],Infinity);if(r&&(!b||r.t<b.t))b={M:[...M,x],...r}}if(!b||nu&&b.t>=nu.t-.001)return nu&&{M,...nu};M=b.M;nu=b}};
  if(n>3){if(bast){const b=bygg(bast.M);if(b&&b.t<bast.t)bast=b}
    else{const M=[];for(let i=0;i<n;i++)if(!M.some(x=>x.pris[i]<Infinity))M.push(S.filter(x=>x.pris[i]<Infinity).sort((a,b)=>b.pris.filter(isFinite).length-a.pris.filter(isFinite).length||a.pris[i]-b.pris[i])[0]);bast=bygg(M)}
    // Byt ut en butik i taget och se om det blir billigare.
    for(let igen=!!bast;igen;){igen=false;for(let i=0;i<bast.M.length&&!igen;i++){const utan=bast.M.filter((_,j)=>j!==i),q=utan.length?fordela(utan,bast.t):null;if(q&&q.t<bast.t-.001){bast={M:utan,...q};igen=true;break}for(const x of S)if(!bast.M.includes(x)){const M=[...utan,x],r=fordela(M,bast.t);if(r&&r.t<bast.t-.001){bast=bygg(M);igen=true;break}}}}}
  const svar=x=>{if(!x)return null;const paket=[];x.M.forEach((b,j)=>{const r=rader.map((r,i)=>x.val[i]===j?{rad:r,erb:b.erb[i],kr:b.pris[i]}:null).filter(Boolean);if(!r.length)return;const varor=r.reduce((s,y)=>s+y.kr,0),f=fraktFor(b.f,varor),fri=(b.f?.steg||[]).find(([fran,k])=>k===0&&fran>varor);
      paket.push({butik:b.namn,rader:r,varor,frakt:f,minst:!!(b.f?.minst&&f),kalla:b.f?.kalla||'',brev:b.f?.brev&&f>b.f.brev?b.f.brev:0,till:fri&&f!==0?fri[0]-varor:0,summa:varor+(f||0)})});
    paket.sort((a,b)=>b.summa-a.summa);return{paket,summa:paket.reduce((s,p)=>s+p.summa,0),okand:paket.filter(p=>p.frakt==null).map(p=>p.butik),minst:paket.some(p=>p.minst)}};
  const b=svar(bast);let farre=null;if(b&&b.paket.length>1)farre=svar(ett)||(b.paket.length>2?svar(tva):null);if(farre&&farre.paket.length>=b.paket.length)farre=null;
  return b&&{bast:b,farre}};

// ---- Det som ligger i korgen ----
const lista=()=>(minns(MINNE)||[]).filter(x=>x&&x.id),spara=l=>{minns(MINNE,l.slice(0,30));for(const f of lyssnar)f()},lyssnar=new Set();
const har=id=>lista().find(x=>x.id===id),antal=()=>lista().reduce((s,x)=>s+x.antal,0);
const lagg=v=>{const l=lista(),x=l.find(y=>y.id===v.id);if(x)x.antal=Math.min(9,x.antal+1);else l.push({id:v.id,namn:v.namn,bilder:(v.bilder||[]).slice(0,3),set:v.set||'',typ:v.typ||'',spel:v.spel||'pokemon',antal:1});spara(l)};
const andra=(id,n)=>spara(n<1?lista().filter(x=>x.id!==id):lista().map(x=>x.id===id?{...x,antal:Math.min(9,n)}:x));

const CSS=`.korgen{--yta:#1b1a17;--linje:#3a3832;--dov:#bdb8aa;--gul:#ffd500;--rod:#e3170a}
.korgen h1,.korgen h2,.korgen .kst{font-family:Anton,"Arial Narrow",sans-serif;font-weight:400;line-height:1.15}.korgen p{margin:0}.korgen h2,.korgen section{padding:0;margin:0}.korgen section.kpaket{margin-top:30px}.korgen section.kslut{margin-top:30px;padding:16px 18px}.korgen section.kruta{margin-top:20px;padding:18px}.korgen .bred .kpaket:first-child{margin-top:0}
.ksumma{position:relative;padding:28px 20px 26px;border-radius:22px;color:#000;background:repeating-conic-gradient(from 6deg at 80% 120%,#ffc000 0 7.5deg,var(--gul) 7.5deg 15deg)}.ksumma .kst{font-size:60px;line-height:1.1;margin:2px 0;font-variant-numeric:tabular-nums}.ksumma .kst small{font-size:30px}.ksumma p{font-weight:500;max-width:32em}.ksumma p:first-child{font-weight:700}
.kval{display:grid;grid-template-columns:1fr 1fr;gap:8px;margin-top:16px}.korgen button,.korgen .kknapp{font-family:inherit;font-weight:700;font-size:16px;line-height:1.25;cursor:pointer;-webkit-tap-highlight-color:transparent}
.kval button{min-height:58px;padding:6px 10px;text-align:center;display:block;border:2px solid var(--linje);border-radius:14px;background:#000;color:#fff}.kval button small{display:block;font-weight:500;font-size:14px;color:var(--dov)}.kval [aria-pressed=true]{background:var(--gul);border-color:var(--gul);color:#000}.kval [aria-pressed=true] small{color:#000}
.kpaket{margin-top:30px}.khuvud{display:flex;align-items:baseline;justify-content:space-between;gap:14px;padding-bottom:8px;border-bottom:1px solid var(--linje)}.khuvud h2{margin:0;font-size:26px}.khuvud .kst{flex:none;font-size:24px;color:var(--gul);white-space:nowrap}
.krad{display:grid;grid-template-columns:64px minmax(0,1fr) auto;gap:14px;align-items:center;padding:12px 0;border-bottom:1px solid var(--linje)}.kbild{width:64px;height:64px;border-radius:12px;overflow:hidden;background:var(--yta);display:grid;place-items:center;font-size:12px;color:var(--dov);text-align:center;padding:4px;border:0}.kbild.klar{background:#fff}.kbild img{width:100%;height:100%;object-fit:contain;display:block}
.knamn{background:none;border:0;padding:0;color:inherit;text-align:left;display:block}.korgen .knamn{font-weight:500;line-height:1.3}.krad .kst{font-size:20px;white-space:nowrap;text-align:right}.krad .kst small{display:block;font:400 13px/1.3 Roboto,Rob,Arial,sans-serif;color:var(--dov)}
.kant{display:flex;align-items:center;gap:2px;margin:4px 0 0 -10px}.korgen .kant button{width:44px;height:44px;padding:0;display:grid;place-items:center;border:0;background:none;color:#fff;font-size:24px;line-height:1}.kant b{min-width:20px;text-align:center}
.kfrakt{display:flex;justify-content:space-between;gap:16px;padding:12px 0 0;color:var(--dov)}.kfrakt a{color:inherit;text-decoration:underline;text-underline-offset:3px}.ktill{color:var(--gul);padding-top:4px;font-weight:500}
.kknapp{display:flex;align-items:center;justify-content:center;gap:10px;width:100%;min-height:54px;padding:8px 18px;border:0;border-radius:14px;background:var(--gul);color:#000;text-decoration:none;text-align:center;box-sizing:border-box}.korgen .kknapp.tunn{background:none;border:2px solid var(--linje);color:#fff}.korgen .kknapp.gkant{background:none;border:2px solid var(--gul);color:var(--gul)}
.khandla{margin-top:28px;display:grid;gap:10px}.kfin{color:var(--dov);font-size:15px;margin-top:18px!important}
.kslut{margin-top:30px;padding:16px 18px;border-radius:18px;background:var(--yta)}.kslut h2{margin:0 0 2px;font-size:22px}
.ksteg{height:14px;border-radius:7px;background:var(--linje);overflow:hidden;margin:14px 0 4px}.ksteg i{display:block;height:100%;border-radius:7px;background:var(--gul);transition:width .25s ease-out}
.kruta{margin-top:20px;padding:18px;border-radius:20px;background:var(--yta)}.kruta .khuvud{border:0;padding:0}.kruta .kfrakt{padding-top:0}.kvara{display:grid;grid-template-columns:44px 52px minmax(0,1fr) auto;gap:10px;align-items:center;margin:12px 0 0 -8px}.kvara .kbild{width:52px;height:52px}.kvara .kst{font-size:18px;color:var(--gul)}
.korgen .kbock{width:44px;height:44px;border:0;background:none;padding:0;display:grid;place-items:center}.kbock span{width:30px;height:30px;box-sizing:border-box;border:2.5px solid #8f8a7a;border-radius:9px;display:grid;place-items:center;color:transparent}.kbock[aria-pressed=true] span{background:var(--gul);border-color:var(--gul);color:#000}.kbock svg{width:20px;height:20px;fill:none;stroke:currentColor;stroke-width:4;stroke-linecap:round;stroke-linejoin:round}
.kvara .kknapp{width:auto;min-height:44px;padding:0 14px}.kruta>.kknapp{margin-top:16px}
.korgen :is(button,a):focus-visible{outline:3px solid #fff;outline-offset:2px}
@media(min-width:900px){.korgen.bred{display:grid;grid-template-columns:minmax(0,1fr) 380px;gap:0 56px;align-items:start}.korgen.bred>.kvanster{grid-column:1;grid-row:1}.korgen.bred>.khoger{grid-column:2;grid-row:1;position:sticky;top:120px}.korgen.bred .kvanster .kpaket:first-child{margin-top:0}}`;
const el=(t,x,f,k)=>{const e=document.createElement(t);if(x!=null&&x!=='')e.textContent=x;if(k)e.className=k;f&&f.append(e);return e};
const knapp=(x,f,k,gor)=>{const b=el('button',x,f,k);b.type='button';b.onclick=gor;return b};
const BOCK='<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M5 12.500l4.500 4.500L19 7.500"/></svg>';

let H=null,FRAKT=null,DAG='',lage='bast',handla=false,svar=null;
const starta=h=>{H=h;if(!document.getElementById('korgcss')){const s=el('style',CSS,document.head);s.id='korgcss'}const ta=f=>{FRAKT=f.butiker||{};DAG=f.dag;rita()};h.frakt().then(f=>{minns('korgfrakt',f);ta(f)},()=>ta(minns('korgfrakt')||{}));lyssnar.add(rita);rita()};
const rader=()=>lista().map(x=>{const p=H.hitta(x.id);return{...x,p,erb:p?H.erbjudanden(p):[]}});
const kryss=()=>{const k=minns(KRYSS)||{};return Date.now()-(k.tid||0)<864e5?k:{klara:[]}};
// Shopify har en öppen länk som fyller butikens egen varukorg: /cart/nummer:antal. storefront=true visar varukorgen i stället för kassan.
const fyllLank=p=>{const v=p.rader.map(r=>[r.erb.vid,r.rad.antal,r.erb.url]);if(!v.every(x=>x[0]))return'';const rot=new URL(v[0][2]).origin;return`${rot}/cart/${v.map(x=>x[0]+':'+x[1]).join(',')}?storefront=true`};
const fraktrad=(p,far)=>{const d=el('div','',far,'kfrakt'),namn='Frakt';if(p.kalla){const a=el('a',namn,d);H.lank(a,p.kalla);a.title='Så skriver butiken om frakten'}else el('span',namn,d);
  el('span',p.frakt==null?DAG?'visas i kassan':'okänd just nu':p.frakt===0?'fri':(p.minst?'minst ':'')+kr(p.frakt),d);
  if(p.till>0&&p.till<=Math.max(400,p.varor*.35))el('p',`Handla för ${kr(p.till)} till, så blir frakten fri.`,far,'ktill')};
const bilden=(x,far)=>{const b=el('span','',far,'kbild');H.bild(x.p||x,b);return b};
const stor=(s,far)=>{const d=el('div','',far,'kst');if(s.minst&&!s.okand.length)el('small','minst ',d);d.append(kr(s.summa));if(s.okand.length)el('small',' + frakt',d)};
const fran=s=>s.paket.length===1?'från '+s.paket[0].butik:`från ${st(s.paket.length,'butik','butiker')}`;
const text=s=>!s.okand.length?'':DAG?`${och(s.okand)} visar frakten först i kassan.`:'Frakten gick inte att hämta just nu.';

const rita=()=>{if(!H)return;const rot=H.rot();if(!rot||rot.hidden)return;const l=lista(),y=scrollY;rot.textContent='';rot.className='korgen'+(H.bred?' bred':'');
  if(!l.length){handla=false;const t=el('div','',rot,'kvanster');el('h2','Korgen är tom',t).style.cssText='font-size:30px;margin:0 0 6px';el('p','Öppna en vara och tryck Lägg i korgen. Packtown räknar ut var hela köpet blir billigast, med frakten inräknad.',t).style.color='var(--dov)';knapp('Bläddra bland korten',el('div','',t,'khandla'),'kknapp',H.bladdra);return}
  if(!H.klar()||!FRAKT){el('p','Räknar på butikernas priser.',rot,'kfin');return}
  const R=rader(),kop=R.filter(r=>r.erb.length),borta=R.filter(r=>!r.erb.length);svar=rakna(kop,FRAKT);const s=svar&&(lage==='farre'&&svar.farre||svar.bast);
  if(handla&&s)return ritaHandla(rot,s);
  const h=el('div','',rot,'khoger'),v=el('div','',rot,'kvanster');
  if(s){const b=el('div','',h,'ksumma'),f=svar.farre,skillnad=f?f.summa-svar.bast.summa:0;el('p',s===f?(f.paket.length===1?'Allt i ett paket':'Färre paket'):'Billigast just nu',b);stor(s,b);
    const ett=f&&(f.paket.length===1?'allt i ett paket':'färre paket'),F=fran(s),m=[s.okand.length?F[0].toUpperCase()+F.slice(1)+'.':`Med frakt, ${F}.`];
    if(f&&!s.okand.length&&!f.okand.length&&Math.round(skillnad)>0)m.push(s===f?`${kr(skillnad)} mer än med ${svar.bast.paket.length} paket.`:`${kr(skillnad)} billigare än ${ett}.`);
    // Den andra vägen ser billigare ut men saknar frakt: säg var gränsen går.
    if(f&&s!==f&&f.okand.length&&!s.okand.length&&f.summa<s.summa&&DAG)m.push(`${ett[0].toUpperCase()+ett.slice(1)} lönar sig bara om ${och(f.okand)} tar mindre än ${kr(s.summa-f.summa)} i frakt.`);
    if(text(s))m.push(text(s));el('p',m.join(' '),b);
    if(f){const val=el('div','',h,'kval');val.setAttribute('role','group');val.setAttribute('aria-label','Så vill du handla');for(const[k,namn,q]of[['bast','Billigast',svar.bast],['farre',f.paket.length===1?'Allt i ett paket':'Färre paket',f]]){const n=knapp(namn,val,'',()=>{lage=k;rita()});n.setAttribute('aria-pressed',(s===q)+'');el('small',(q.minst&&!q.okand.length?'minst ':'')+kr(q.summa)+(q.okand.length?' + frakt':''),n)}}
    for(const p of s.paket){const k=el('section','',v,'kpaket'),t=el('div','',k,'khuvud');el('h2',p.butik,t);el('div',kr(p.summa)+(p.frakt==null?' + frakt':''),t,'kst');
      for(const r of p.rader){const d=el('div','',k,'krad');bilden(r.rad,d);const m=el('div','',d);knapp(r.rad.p.namn,m,'knamn',()=>H.visa(r.rad.p));steg(r.rad,m);const c=el('div',kr(r.kr),d,'kst');if(r.rad.antal>1)el('small',kr(r.erb.kr)+' styck',c)}
      fraktrad(p,k)}
    const g=el('div','',H.bred?h:v,'khandla');knapp('Börja handla',g,'kknapp',()=>{handla=true;rita();H.upp?.()});knapp('Skicka korgen till en vän',g,'kknapp tunn',()=>H.dela(`Min korg på Packtown: ${och(kop.map(r=>(r.antal>1?r.antal+' ':'')+r.p.namn))}. Billigast ${kr(svar.bast.summa)}${svar.bast.okand.length?' plus frakt':' med frakt'}. packtown.se`))}
  if(borta.length){const k=el('section','',v,'kslut');el('h2','Går inte att beställa just nu',k);for(const r of borta){const d=el('div','',k,'krad');bilden(r,d);const m=el('div','',d);el('div',r.p?.namn||r.namn,m,'knamn');el('p',r.p?'Finns bara i butik':'Slut hos alla butiker',m).style.cssText='color:var(--dov);font-size:15px';knapp('Ta bort',d,'kknapp tunn',()=>taBort(r)).style.cssText='width:auto;min-height:44px'}}
  el('p',`Du betalar hos butikerna, inte hos oss. Priserna är butikernas egna${H.kollat?.()?', kollade för '+H.kollat()+' sedan':''}. Frakten gäller paket till ombud inom Sverige${DAG?', enligt butikernas sidor '+DAG:''}. Kolla alltid summan i kassan.`,v,'kfin');
  scrollTo(0,y)};
const taBort=r=>{const l=lista();andra(r.id,0);H.saga(`${r.namn} är borttagen. Ångra`,()=>spara(l))};
const steg=(r,far)=>{const d=el('div','',far,'kant');const m=knapp('−',d,'',()=>r.antal<2?taBort(r):andra(r.id,r.antal-1));m.setAttribute('aria-label',r.antal<2?`Ta bort ${r.namn}`:`En mindre ${r.namn}`);el('b',r.antal,d);const p=knapp('+',d,'',()=>andra(r.id,r.antal+1));p.setAttribute('aria-label',`En till ${r.namn}`);if(r.antal>8)p.disabled=true};

const ritaHandla=(rot,s)=>{const k=kryss(),klara=new Set(k.klara),alla=s.paket.flatMap(p=>p.rader.map(r=>r.erb.url)),n=alla.filter(u=>klara.has(u)).length,bocka=(u,pa)=>{for(const x of[].concat(u))pa?klara.add(x):klara.delete(x);minns(KRYSS,{tid:Date.now(),klara:[...klara]});rita()};
  const h=el('div','',rot,'khoger'),v=el('div','',rot,'kvanster');const b=el('div','',h,'ksumma');el('p',n===alla.length?'Allt är klart':`${n} av ${alla.length} klara`,b);stor(s,b);el('p',s.okand.length?text(s):'Hela köpet med frakt',b);const g=el('div','',b,'ksteg');g.style.background='rgba(0,0,0,.18)';const i=el('i','',g);i.style.background='#000';i.style.width=n/alla.length*100+'%';
  knapp('Tillbaka till korgen',el('div','',h,'khandla'),'kknapp tunn',()=>{handla=false;rita();H.upp?.()}).parentNode.style.marginTop='14px';
  for(const p of s.paket){const r=el('section','',v,'kruta'),t=el('div','',r,'khuvud');el('h2',p.butik,t);el('div',kr(p.summa)+(p.frakt==null?' + frakt':''),t,'kst');fraktrad(p,r);if(H.annons?.(p.rader[0].erb.url))el('p','Annonslänkar. Handlar du via dem kan butiken ge Packtown en liten del. Du betalar samma pris.',r,'kfin').style.cssText='margin:8px 0 0!important';const lank=fyllLank(p),u=p.rader.map(x=>x.erb.url);
    if(lank){const a=el('a',`Öppna ${p.butik} med varorna i korgen`,r,'kknapp');H.lank(a,lank);a.addEventListener('click',()=>setTimeout(()=>bocka(u,true),400))}
    for(const x of p.rader){const d=el('div','',r,'kvara'),pa=klara.has(x.erb.url),c=knapp('',d,'kbock',()=>bocka(x.erb.url,!pa));c.innerHTML=`<span>${BOCK}</span>`;c.setAttribute('aria-pressed',pa+'');c.setAttribute('aria-label','Bocka av '+x.rad.namn);bilden(x.rad,d);const m=el('div','',d);el('div',(x.rad.antal>1?x.rad.antal+' st ':'')+x.rad.p.namn,m).style.cssText='font-weight:500;line-height:1.3';el('div',kr(x.kr),m,'kst');const a=el('a','Öppna',d,'kknapp gkant');H.lank(a,x.erb.url);a.setAttribute('aria-label',`Öppna ${x.erb.namn} hos ${p.butik}`)}}
  const f=el('section','',v,'kslut');el('h2','Stämmer inte priset?',f);el('p','Säg till, så kollar vi butiken.',f).style.cssText='color:var(--dov);margin-bottom:12px';knapp('Priset är fel',f,'kknapp tunn',()=>H.fel(`Hej! Priset eller frakten stämmer inte.\n\n${s.paket.map(p=>`${p.butik}: ${p.rader.map(x=>`${x.erb.namn} ${kr(x.kr)}`).join(', ')}, frakt ${p.frakt==null?'okänd':kr(p.frakt)}`).join('\n')}\n\nDet här såg jag hos butiken: `)).style.width='auto'};
return{rakna,fraktFor,starta,rita,lista,har,lagg,andra,antal,lyssna:f=>lyssnar.add(f),tillbaka(){if(!handla)return false;handla=false;rita();return true}}})();
if(typeof module==='object')module.exports=window.KORG;
// Rabattkoder som butiker gett oss. De skrivs in i vakt/butiker.json: "rabatt":{"kod":"PACKTOWN","procent":3,"till":"2027-06-30"}.
// Koden ändrar aldrig priset som visas eller ordningen i listan, och den är alltid märkt som annons.
window.KOD=(()=>{let M=new Map();const namn=b=>(b||'').replace(/ butik$/,''),el=(t,x,f,k)=>{const e=document.createElement(t);if(x)e.textContent=x;if(k)e.className=k;f&&f.append(e);return e};
const idag=()=>new Date().toLocaleDateString('sv-SE',{timeZone:'Europe/Stockholm'});
const CSS=`.kodruta{display:grid;grid-template-columns:1fr auto;gap:4px 14px;align-items:center;margin:16px 20px 4px;padding:14px 16px;border:2px dashed #ffd500;border-radius:14px;background:#000;color:#fff;text-align:left}.kodruta b{font:400 25px/1.15 Anton,"Arial Narrow",sans-serif;color:#ffd500;letter-spacing:.02em}.kodruta span{font-size:15px;line-height:1.35}.kodruta button{grid-column:2;grid-row:1/3;min-height:48px;padding:0 18px;border:0;border-radius:12px;background:#ffd500;color:#000;font:700 16px/1 Roboto,system-ui,sans-serif;cursor:pointer}.kodruta small{grid-column:1/-1;font-size:13px;color:#bdb8aa}`;
const kopiera=async t=>{try{await navigator.clipboard.writeText(t);return true}catch{}const a=el('textarea','',document.querySelector('dialog[open]')||document.body);a.value=t;a.style.cssText='position:fixed;top:0;left:0;opacity:0';a.select();let ok=false;try{ok=document.execCommand('copy')}catch{}a.remove();return ok};
const hos=b=>{const r=M.get(namn(b));return r&&(!r.till||r.till>=idag())?r:null};
return{las(l){M=new Map((l||[]).filter(b=>b.rabatt&&b.rabatt.kod&&b.rabatt.procent>0).map(b=>[namn(b.namn),b.rabatt]))},hos,
 lapp:b=>{const r=hos(b);return r?`${String(r.procent).replace('.',',')} % med koden ${r.kod}`:''},
 ruta(b,far){const r=hos(b);if(!r)return null;if(!document.getElementById('kodcss')){const s=el('style',CSS,document.head);s.id='kodcss'}
  const d=el('div','',far,'kodruta');el('b',r.kod,d);el('span',`${String(r.procent).replace('.',',')} % rabatt hos ${namn(b)}. Skriv koden i kassan.`,d);const k=el('button','Kopiera',d);k.type='button';k.onclick=async()=>{const ok=await kopiera(r.kod);k.textContent=ok?'Kopierad':'Skriv av koden';setTimeout(()=>k.textContent='Kopiera',2500)};
  el('small','Annons. Packtown får en del av köpet när du använder koden. Priset här är utan rabatten.',d);return d}}})();
// Bra pris eller inte: jämför det billigaste priset med mittpriset hos alla butiker som har samma vara i lager.
// Säger inget när färre än fyra butiker har varan, för då vet vi för lite.
window.PRIS=(()=>{const el=(t,x,f,k)=>{const e=document.createElement(t);if(x)e.textContent=x;if(k)e.className=k;f&&f.append(e);return e},kr=n=>Math.round(n).toLocaleString('sv-SE').replace(/\s/g,' ')+' kr';
const dom=p=>{if(!p||!p.nyckel||!(p.butiker>=4)||!p.kr||!p.mitt)return null;const u=1-p.kr/p.mitt,proc=Math.round(u*100);
 return u>=.12&&p.mitt-p.kr>=20?{typ:'toppen',ord:'Riktigt bra pris',proc}:u>=.05&&p.mitt-p.kr>=5?{typ:'bra',ord:'Bra pris',proc}:{typ:'vanligt',ord:'Vanligt pris',proc}};
const CSS=`.prisdom{margin:14px 20px 4px;padding:14px 16px;border-radius:14px;background:#000;color:#fff;text-align:left}.prisdom b{display:flex;align-items:center;gap:9px;font:400 22px/1.2 Anton,"Arial Narrow",sans-serif;letter-spacing:.01em}.prisdom b::before{content:"";width:13px;height:13px;border-radius:50%;background:#bdb8aa}.prisdom.toppen b,.prisdom.bra b{color:#7ddc6a}.prisdom.toppen b::before,.prisdom.bra b::before{background:#7ddc6a}.prisdom p{margin:5px 0 0;font-size:15px;line-height:1.4;color:#d8d3c6}`;
return{dom,ruta(p,far){const d=dom(p);if(!d)return null;if(!document.getElementById('priscss')){const s=el('style',CSS,document.head);s.id='priscss'}const r=el('div','',far,'prisdom '+d.typ);el('b',d.ord,r);
 el('p',d.typ==='vanligt'?`De flesta av de ${p.butiker} butikerna tar ungefär lika mycket. Mittpriset är ${kr(p.mitt)}.`:`${d.proc} % under mittpriset, som är ${kr(p.mitt)} hos ${p.butiker} butiker.`,r);return r}}})();
// Prislarm: man väljer hur billig varan ska bli. Priset sparas bara i den egna telefonen eller webbläsaren.
window.PRISLARM=(()=>{const el=(t,x,f,k)=>{const e=document.createElement(t);if(x)e.textContent=x;if(k)e.className=k;f&&f.append(e);return e},kr=n=>Math.round(n).toLocaleString('sv-SE').replace(/\s/g,' ')+' kr';
// Tre jämna priser under dagens, ungefär fem, tio och tjugo procent lägre.
const forslag=p=>{const s=p>=3000?100:p>=1000?50:p>=200?10:p>=60?5:1,ut=[];for(const d of[.95,.9,.8]){let n=Math.floor(p*d/s)*s;while(ut.includes(n))n-=s;if(n>0&&n<p)ut.push(n)}return ut};
const CSS=`.plarm{margin:10px 20px 4px;text-align:left;color:#fff;border-radius:14px;background:#000}.plarm .poppna{display:flex;align-items:center;gap:12px;width:100%;min-height:54px;padding:10px 16px;border:0;background:none;color:inherit;font:inherit;text-align:left;cursor:pointer}.plarm svg{width:24px;height:24px;flex:none;fill:none;stroke:#ffd500;stroke-width:2;stroke-linejoin:round;stroke-linecap:round}.plarm b{display:block;font-size:17px;line-height:1.3}.plarm small{display:block;font-size:14px;line-height:1.35;color:#bdb8aa}.plarm .pval{padding:2px 16px 16px}.plarm .prad{display:flex;flex-wrap:wrap;gap:8px}.plarm .prad button{min-height:48px;padding:0 16px;border:2px solid #fff;border-radius:12px;background:none;color:#fff;font:700 16px/1 Roboto,system-ui,sans-serif;cursor:pointer}.plarm form{display:flex;gap:8px;margin-top:10px}.plarm label{display:flex;align-items:center;gap:8px;flex:1;min-width:0;min-height:48px;padding:0 14px;border-radius:12px;background:#fff;color:#000;font-size:16px}.plarm input{flex:1;min-width:0;width:60px;border:0;outline:0;background:none;color:#000;font:700 17px/1 Roboto,system-ui,sans-serif}.plarm label:focus-within{box-shadow:0 0 0 3px #ffd500}.plarm form button{min-height:48px;padding:0 18px;border:0;border-radius:12px;background:#ffd500;color:#000;font:700 16px/1 Roboto,system-ui,sans-serif;cursor:pointer}.plarm .pfel{margin:10px 0 0;font-size:15px;color:#ff8a80}.plarm .pbort{margin-top:12px;padding:10px 0;border:0;background:none;color:#fff;font:500 15px/1 Roboto,system-ui,sans-serif;text-decoration:underline;text-underline-offset:3px;cursor:pointer}`;
const KLOCKA='<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 3a6 6 0 0 0-6 6c0 5-2 7-2 7h16s-2-2-2-7a6 6 0 0 0-6-6zM10 20h4"/></svg>';
return{forslag,kr,ruta({pris,tak,satt,bort,text},far){if(!pris)return null;if(!document.getElementById('plarmcss')){const s=el('style',CSS,document.head);s.id='plarmcss'}
 const r=el('div','',far,'plarm'),o=el('button','',r,'poppna');o.type='button';o.innerHTML=KLOCKA;const d=el('span','',o),nadd=tak&&pris<=tak;el('b',tak?nadd?'Under ditt pris nu':'Prislarm på '+kr(tak):'Prislarm',d);
 el('small',tak?nadd?`Du valde högst ${kr(tak)}. Den kostar ${kr(pris)}.`:`Den kostar ${kr(pris)} nu. Tryck för att ändra.`:'Välj hur billig den ska bli',d);
 const v=el('div','',r,'pval');v.hidden=true;o.setAttribute('aria-expanded','false');o.onclick=()=>{v.hidden=!v.hidden;o.setAttribute('aria-expanded',!v.hidden)};
 const rad=el('div','',v,'prad');for(const n of forslag(pris)){const b=el('button',kr(n),rad);b.type='button';b.onclick=()=>satt(n)}
 const f=el('form','',v),l=el('label','Högst',f),i=el('input','',l);i.inputMode='numeric';i.autocomplete='off';i.maxLength=7;i.placeholder='eget pris';i.setAttribute('aria-label','Högsta pris i kronor');l.append('kr');el('button','Spara',f);const fel=el('p','',v,'pfel');fel.hidden=true;
 f.onsubmit=e=>{e.preventDefault();const n=+i.value.replace(/\D/g,'');if(!n||n>=pris){fel.textContent=n?`Den kostar redan ${kr(pris)}. Välj ett lägre pris.`:'Skriv ett pris i kronor.';fel.hidden=false;return}satt(n)};
 if(text)el('small',text,v).style.marginTop='12px';if(tak){const b=el('button','Ta bort prislarmet',v,'pbort');b.type='button';b.onclick=bort}return r}}})();
// Hem till dig: priset med frakten, och hur fort varan brukar ta slut. Samma ruta på hemsidan och i appen.
window.HEM=(()=>{const el=(t,x,f,k)=>{const e=document.createElement(t);if(x)e.textContent=x;if(k)e.className=k;f&&f.append(e);return e},kr=n=>String(Math.round(n)).replace(/\B(?=(\d{3})+$)/g,' ')+' kr',namn=b=>(b||'').replace(/ butik$/,'');
const ROT='https://raw.githubusercontent.com/WissamRipple/Packdrop/';let F=null,S=null,tid=0;
const ladda=klar=>{if(Date.now()-tid<6e5)return;tid=Date.now();const h=(u,gor)=>fetch(ROT+u).then(r=>{if(!r.ok)throw r.status;return r.json()}).then(gor).then(()=>klar&&klar()).catch(()=>{if(!F)tid=0});
 h('frakt/frakt.json',d=>{F=d.butiker||{}});h('data/fart.json',d=>{S=d})};
// Frakten är det butiken själv skriver. Visar den priset först i kassan gissar vi inte.
const frakt=v=>{const f=F&&F[namn(v.butik)];if(!f||!v.kr)return null;const k=window.KORG.fraktFor(f,v.kr);if(k==null)return null;const brev=f.brev&&k>f.brev;return{kr:brev?f.brev:k,minst:!!(k&&(f.minst||brev))}};
const text=v=>{if(!F||v.nat===false)return'';const f=frakt(v);return!f?'plus frakt':!f.kr?'fri frakt':(f.minst?'minst ':'')+kr(v.kr+f.kr)+' med frakt'};
// Billigast hem, men bara när vi säkert vet frakten för den som är billigast utan.
const bast=alla=>{if(!F)return null;const l=alla.filter(v=>v.nat!==false&&v.kr),a=l[0],fa=a&&frakt(a);if(!fa||fa.minst)return null;let b=null;for(const v of l){const f=frakt(v);if(f&&!f.minst&&(!b||v.kr+f.kr<b.tot))b={v,tot:v.kr+f.kr}}return b&&namn(b.v.butik)!==namn(a.butik)&&a.kr+fa.kr-b.tot>=5?{...b,mindre:a.kr+fa.kr-b.tot,osaker:l.some(v=>{const f=frakt(v);return(!f||f.minst)&&v.kr+(f?f.kr:0)<b.tot})}:null};
const hur=m=>m<20?'under 20 minuter':m<55?`ungefär ${Math.round(m/10)*10} minuter`:m<90?'ungefär en timme':m<2160?`ungefär ${Math.round(m/60)} timmar`:`${Math.round(m/1440)} dygn`;
const fart=(nyckel,urlar)=>{if(!S)return null;const u=new Set(urlar),hit=(n,x)=>nyckel?n===nyckel:u.has(x),l=(S.slut||[]).filter(r=>hit(r[0],r[1])).sort((a,b)=>b[5]-a[5]).slice(0,3);
 if(l.length){const m=l.map(r=>r[4]).sort((a,b)=>a-b)[l.length>>1];return{typ:m<=360?'fort':m<=2880?'lagom':'lugnt',ord:m<=360?'Tar slut fort':m<=2880?'Brukar ligga kvar en stund':'Du hinner',text:(l.length>1?'De senaste påfyllningarna tog slut efter ':'Förra påfyllningen tog slut efter ')+l.map(r=>hur(r[4])+' hos '+namn(r[2])).join(', ').replace(/, ([^,]*)$/,' och $1')+'.'}}
 const o=Object.entries(S.oppna||{}).filter(([x,r])=>!r[4]&&u.has(x)&&Date.now()-r[0]>2*864e5).sort((a,b)=>b[1][0]-a[1][0])[0];if(!o)return null;
 return{typ:'lugnt',ord:'Du hinner',text:`Den har legat inne i ${Math.floor((Date.now()-o[1][0])/864e5)} dygn hos ${namn(o[1][1])} sedan den fylldes på.`}};
const CSS=`.hemruta{margin:10px 20px 4px;padding:14px 16px;border-radius:14px;background:#000;color:#fff;text-align:left}.hemruta b{display:block;font:400 22px/1.2 Anton,"Arial Narrow",sans-serif;letter-spacing:.01em}.hemruta p{margin:5px 0 0;font-size:15px;line-height:1.4;color:#bdb8aa}.hemruta.fort b{color:#ff6b5e}.hemruta.hem b{color:#ffd500}.hemruta a{display:inline-flex;align-items:center;min-height:44px;color:#ffd500;font-weight:700}.hemruta small{margin-left:10px;font-size:13px;color:#bdb8aa}:is(.hos em,.hos .siffra):has(.hempris){text-align:right}.hempris{display:block;font:400 14px/1.3 Roboto,Rob,Arial,sans-serif;color:#bdb8aa;text-align:right;letter-spacing:0}`;
const stil=()=>{if(!document.getElementById('hemcss')){const s=el('style',CSS,document.head);s.id='hemcss'}};
return{ladda,text,bast,fart,frakt,satt(f,s){F=f;S=s;tid=Date.now()},
 rad(v,far){const t=text(v);if(t){stil();el('small',t,far,'hempris')}},
 ruta(p,far,lank){stil();const b=bast(p.alla);if(b){const r=el('div','',far,'hemruta hem');el('b',`${kr(b.tot)} hem till dig`,r);el('p',b.osaker?`Med frakten är ${namn(b.v.butik)} ${kr(b.mindre)} billigare än ${namn(p.alla[0].butik)}. Hos några butiker vet vi inte frakten.`:`Med frakten är ${namn(b.v.butik)} billigast, ${kr(b.mindre)} mindre än hos ${namn(p.alla[0].butik)}.`,r);if(lank(el('a','Till '+namn(b.v.butik),r),b.v.url,b.v))el('small','Annonslänk',r)}
  const f=fart(p.alla[0]?.jfr?p.nyckel:'',p.alla.map(v=>v.url));if(f){const r=el('div','',far,'hemruta '+f.typ);el('b',f.ord,r);el('p',f.text,r)}}}})();
