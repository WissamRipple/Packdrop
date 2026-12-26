// Bosse, Packtowns maskot: ett öppnat boosterpack på ben. Han hoppar mellan rubriker, knappar och kanter som syns, och ställer sig bara där han inte skymmer något.
// Samma fil används på hemsidan och i appen. Appen ställer in den med window.BOSSE: ytor, golv (underkanter), repliker, bredd och z.
(()=>{
const C=window.BOSSE||{},MINNE='bosse',lugn=matchMedia('(prefers-reduced-motion:reduce)');
const minns=v=>{try{if(v===undefined)return localStorage.getItem(MINNE);v?localStorage.setItem(MINNE,v):localStorage.removeItem(MINNE)}catch{return null}};
const NS='http://www.w3.org/2000/svg',ny=(namn,attr,i)=>{const e=document.createElementNS(NS,namn);for(const k in attr)e.setAttribute(k,attr[k]);i?.append(e);return e};

// ---- Figuren. Fötterna står på y=160. Allt ritas två gånger: först som vit klistermärkeskant, sedan i färg. ----
const PACK='M25 57L31 50L38 57L45 49L52 57L60 50L68 57L75 49L82 57L89 50L95 57Q99 90 95 121L89 128L82 121L75 128L68 121L60 128L52 121L45 128L38 121L31 128L25 121Q21 90 25 57Z';
const KANT='M25.500 112Q60 117 94.500 112L95 121L89 128L82 121L75 128L68 121L60 128L52 121L45 128L38 121L31 128L25 121Z';
const SKO='M-8 -3Q-9 -12 -2 -13Q4 -13 6 -9Q15 -8 16 -2L16 0L-8 0Z',SULA='M-9 -3H17Q18 1 14 1H-6Q-10 1 -9 -3Z';
const rita=()=>{const s=ny('svg',{viewBox:'0 0 120 164','aria-hidden':'true'}),del={};
  for(const kant of[1,0]){const g=ny('g',kant?{fill:'#fff',stroke:'#fff','stroke-width':9,'stroke-linejoin':'round','stroke-linecap':'round'}:{},s);
    const lagg=(namn,typ,attr,i)=>{const e=ny(typ,kant?Object.fromEntries(Object.entries(attr).filter(([k])=>!/^(fill|stroke)/.test(k))):attr,i);if(namn)(del[namn]??=[]).push(e);return e};
    const lem=(namn,i)=>{const e=ny('path',{fill:'none',stroke:kant?'#fff':'#000','stroke-width':kant?17:8,'stroke-linecap':'round'},i);(del[namn]??=[]).push(e)};
    for(const b of['v','h']){lem('ben'+b,g);const f=ny('g',{},g);(del['fot'+b]??=[]).push(f);lagg('','path',{d:SKO,fill:'#e3170a'},f);lagg('','path',{d:SULA,fill:'#fff',...kant?{}:{stroke:'#000','stroke-width':1.5}},f)}
    const k=ny('g',{},g);(del.kropp??=[]).push(k);
    lem('armb',k);lagg('handb','circle',{r:7,fill:'#ffd500'},k);
    for(const[n,f,m]of[['kort1','#e3170a','#fff'],['kort3','#ffd500','#000'],['kort2','#fff','#e3170a']]){const q=ny('g',{},k);(del[n]??=[]).push(q);lagg('','rect',{x:-15,y:-46,width:30,height:74,rx:4,fill:f,stroke:'#000','stroke-width':2.500},q);if(!kant){ny('rect',{x:-10,y:-41,width:20,height:16,rx:2,fill:m},q);ny('path',{d:'M-10 -20H10M-10 -14.500H3',stroke:m,'stroke-width':2.500,'stroke-linecap':'round'},q)}}
    lagg('','path',{d:PACK,fill:'#000'},k);
    if(!kant){ny('path',{d:KANT,fill:'#ffd500'},k);ny('path',{d:'M33 116V121M41 117V121M49 118V121M57 118V122M64 118V122M72 118V121M80 117V121M88 116V121',stroke:'#000','stroke-width':1.800,'stroke-linecap':'round'},k);
      ny('path',{d:'M31 64Q28 84 30 104',fill:'none',stroke:'#4b463a','stroke-width':3.500,'stroke-linecap':'round'},k);
      const a=ny('g',{},k);del.ansikte=[a];const o=ny('g',{},a);del.ogon=[o];
      ny('ellipse',{cx:49,cy:78,rx:10,ry:12.500,fill:'#fff'},o);ny('ellipse',{cx:72,cy:78,rx:11,ry:13.500,fill:'#fff'},o);const p=ny('g',{},o);del.pupill=[p];
      for(const x of[51,73]){ny('circle',{cx:x,cy:80,r:5.500,fill:'#000'},p);ny('circle',{cx:x+2,cy:77.500,r:1.900,fill:'#fff'},p)}
      del.mun=[ny('path',{fill:'#e3170a',stroke:'#fff','stroke-width':2.200,'stroke-linejoin':'round'},a)]}
    lem('armf',k);lagg('handf','circle',{r:7,fill:'#ffd500'},k)}
  return{s,del}};
const {s:svg,del}=rita(),satt=(n,k,v)=>{for(const e of del[n]||[])e.setAttribute(k,v)};
// En ställning. ner: kroppen sjunker, ben: fötternas läge i förhållande till marken, arm: 0 nere till 1 rakt upp, kort: hur långt korten sticker upp.
const VILA={ner:0,tryck:1,fv:[44,160,0],fh:[72,160,0],arm:.12,armb:.12,kort:0,sprid:1,tittx:0,titty:0,blund:1,gap:.35};
let stall={...VILA};
const stallning=p=>{const q=stall={...VILA,...p},n=q.ner;
  satt('kropp','transform',`translate(60 ${128+n}) scale(${1+(1-q.tryck)*.7} ${q.tryck}) translate(-60 -128)`);
  for(const[b,f,h]of[['v',q.fv,46],['h',q.fh,72]]){const y=126+n,kn=Math.max(0,(160-126)-(f[1]-y))*.55;satt('ben'+b,'d',`M${h} ${y-3}Q${(h+f[0])/2+kn+2} ${(y+f[1])/2-5} ${f[0]} ${f[1]-8}`);satt('fot'+b,'transform',`translate(${f[0]} ${f[1]}) rotate(${f[2]})`)}
  for(const[a,x,r,u]of[['b',28,-1,q.armb],['f',92,1,q.arm]]){const v=(1-u)*1.25-u*1.15,hx=x+r*Math.cos(v)*23,hy=94+Math.sin(v)*23;satt('arm'+a,'d',`M${x} 92Q${x+r*15} ${94+Math.sin(v)*4} ${hx} ${hy}`);satt('hand'+a,'cx',hx);satt('hand'+a,'cy',hy)}
  satt('kort1','transform',`translate(${45-q.kort*.15} ${64-q.kort}) rotate(${-17*q.sprid})`);satt('kort2','transform',`translate(60 ${60-q.kort*1.15})  rotate(${2*q.sprid})`);satt('kort3','transform',`translate(${76+q.kort*.15} ${65-q.kort}) rotate(${18*q.sprid})`);
  satt('ogon','transform',`translate(0 ${78*(1-q.blund)}) scale(1 ${q.blund})`);satt('pupill','transform',`translate(${q.tittx*3.500} ${q.titty*4.500})`);
  const g=q.gap*16;satt('mun','d',`M47 98Q60 ${102+g*.1} 75 97Q${74} ${101+g} 61 ${102+g}Q48 ${101+g} 47 98Z`)};
stallning({});

// ---- Kroppen på sidan ----
const css=document.createElement('style');css.textContent=`
#bosse{position:absolute;left:0;top:0;z-index:${C.z||6};width:var(--b);height:0;pointer-events:none;visibility:hidden}
#bosse button{all:unset;position:absolute;left:0;bottom:calc(var(--b)*-.033);width:100%;height:calc(var(--b)*1.367);cursor:pointer;pointer-events:auto;-webkit-tap-highlight-color:transparent;touch-action:manipulation}
#bosse button:focus-visible{outline:3px solid currentColor;outline-offset:4px;border-radius:12px}
#bosse svg{display:block;width:100%;height:100%;overflow:visible;transform-origin:50% 60%;pointer-events:none}
#bossesager{position:absolute;left:0;top:0;z-index:${C.z||7};width:max-content;max-width:min(280px,calc(100vw - 24px));padding:12px 14px;border:3px solid #000;border-radius:14px;background:#fff;color:#000;font:500 16px/1.4 Rob,Roboto,Arial,sans-serif;box-shadow:0 0 0 3px #fff}
#bossesager p{margin:0;color:#000}
#bossesager button{all:unset;display:block;margin-top:4px;padding:8px 0 4px;font-size:14px;font-weight:700;text-decoration:underline;text-underline-offset:3px;cursor:pointer}
#bossesager button:focus-visible,.bosseval:focus-visible{outline:3px solid #000;outline-offset:3px}
.bosseval{all:unset;display:inline-block;padding:10px 0;cursor:pointer;text-decoration:underline;text-underline-offset:4px}
.bosseval:focus-visible{outline-color:#fff}
@media print{#bosse,#bossesager{display:none}}`;
const hus=document.createElement('div');hus.id='bosse';
const knapp=document.createElement('button');knapp.type='button';knapp.setAttribute('aria-label','Bosse, Packtowns maskot');knapp.append(svg);hus.append(knapp);
const pratar=document.createElement('div');pratar.id='bossesager';pratar.setAttribute('role','status');pratar.hidden=true;

let bredd=0,hojd=0,x=0,y=0,at=0,plats=null,ror=false,luft=false,framme=false,av=minns()==='borta',klocka=0,senast=0;
const storlek=()=>{bredd=C.bredd||(innerWidth<700?58:86);hojd=bredd*1.367;hus.style.setProperty('--b',bredd+'px')};
const flytta=(nx,ny,rot=0)=>{x=nx;y=ny;hus.style.transform=`translate(${nx-bredd/2}px,${ny}px)`;svg.style.transform=`rotate(${rot}deg) scaleX(${at||1})`};
const synlig=()=>y-hojd*.5>scrollY&&y<scrollY+innerHeight+4;

// ---- Var kan han stå? Bokstävernas ovankant i rubriker, knappar, bilder och sektionernas kanter. ----
const YTOR=C.ytor||'header p:not(.notis p),h1,h2,h3,.knapp,.notis,figure .lur,.bildruta,#spana .bild,details,section.paket,section.vanner,#film,footer,video,input[type=search],#livelista li';
const pensel=document.createElement('canvas').getContext('2d');
const forstaRaden=e=>{const r=document.createRange();r.selectNodeContents(e);const l=[...r.getClientRects()].filter(q=>q.width>2);if(!l.length)return null;
  const rad=l.filter(q=>Math.abs(q.top-l[0].top)<4),c=getComputedStyle(e);pensel.font=`${c.fontWeight} ${c.fontSize} ${c.fontFamily}`;const m=pensel.measureText('HTI');
  return{v:Math.min(...rad.map(q=>q.left)),h:Math.max(...rad.map(q=>q.right)),t:l[0].top+Math.max(0,(m.fontBoundingBoxAscent||0)-(m.actualBoundingBoxAscent||0))-(e.tagName==='P'?4:2)}};
const kant=e=>{if(/^(H\d|P)$/.test(e.tagName))return forstaRaden(e);const r=e.getBoundingClientRect();return r.width>30?{v:r.left,h:r.right,t:C.golv&&e.matches(C.golv)?r.bottom-8:r.top}:null};
// Ledigt betyder att ingen text, bild eller knapp ligger bakom honom där han ställer sig.
const ledigt=(cx,fot)=>{const v=cx-bredd*.42,h=cx+bredd*.42,t=fot-hojd*.97,b=fot-3;if(t<4||b>innerHeight-4||v<4||h>document.documentElement.clientWidth-4)return false;
  const sett=new Set();for(let i=0;i<=3;i++)for(let j=0;j<=5;j++)for(const e of document.elementsFromPoint(v+(h-v)*i/3,t+(b-t)*j/5)){if(e===document.body||e===document.documentElement)break;if(hus.contains(e)||pratar.contains(e))continue;sett.add(e)}
  for(const e of sett){if(e.tagName==='SUMMARY'&&h>e.getBoundingClientRect().right-52)return false;if(/^(IMG|VIDEO|INPUT|SELECT|CANVAS|IFRAME)$/.test(e.tagName)||e.closest('svg,a.knapp,button,.notis,table,summary .bild'))return false;
    for(const n of e.childNodes)if(n.nodeType===3&&n.data.trim()){const r=document.createRange();r.selectNodeContents(n);for(const q of r.getClientRects())if(q.right>v&&q.left<h&&q.bottom-4>t&&q.top+4<b)return false}}
  return true};
const stallen=()=>{const ut=[],mitt=document.documentElement.clientWidth;
  for(const e of[...document.querySelectorAll(YTOR+(C.golv?','+C.golv:''))].sort(()=>Math.random()-.5)){if(ut.length>9)break;const g=e.getBoundingClientRect();if(!g.height||g.bottom<hojd*.7||g.top>innerHeight-6)continue;const k=kant(e);if(!k||k.t<hojd||k.t>innerHeight-6)continue;
    const v=Math.max(k.v+bredd*.2,bredd*.5+4),h=Math.min(k.h-bredd*.2,mitt-bredd*.5-4);if(h<v)continue;
    const n=Math.min(9,1+Math.floor((h-v)/(bredd*.6))),l=Array.from({length:n},(_,i)=>n>1?v+(h-v)*(i+Math.random()*.5)/(n-.5):(v+h)/2).sort(()=>Math.random()-.5);
    let c=0;for(const cx of l){if(plats?.e===e&&Math.abs(cx-x)<bredd)continue;if(ledigt(cx,k.t)){ut.push({e,cx:cx-g.left,dy:k.t-g.top,x:cx+scrollX,y:k.t+scrollY});if(++c>1)break}}}
  return ut};
const valj=()=>{const l=stallen();if(!l.length)return null;
  const vikt=l.map(p=>{const d=Math.hypot(p.x-x,p.y-y);return(p.e===plats?.e?.5:1)*(framme?1/(1+Math.abs(d-260)/220):p.e.matches('h1,.notis')&&scrollY<200?8:1)*(/^H\d$/.test(p.e.tagName)?1.6:1)});
  let r=Math.random()*vikt.reduce((a,b)=>a+b,0);return l[vikt.findIndex(v=>(r-=v)<=0)]||l[0]};

// ---- Rörelse ----
const mjuk=t=>t*t*(3-2*t),ut3=t=>1-(1-t)**3,studs=t=>1-Math.exp(-5*t)*Math.cos(t*13);
let nummer=0;
const spela=(ms,rad)=>new Promise(klar=>{const mitt=nummer,start=performance.now(),steg=nu=>{if(mitt!==nummer)return klar(false);const t=Math.min(1,(nu-start)/ms);rad(t);t<1?requestAnimationFrame(steg):klar(true)};requestAnimationFrame(steg)});
const landa=()=>spela(420,t=>{const s=studs(t),d=1-s;stallning({ner:15*d,tryck:1-.2*d,arm:.12+.3*d,armb:.12+.3*d,kort:-12*d,sprid:1+.5*d,gap:.35+.3*d})});
const hoppa=async(p,snurr)=>{ror=true;const min=++nummer,x0=x,y0=y,dx=p.x-x0,dy=p.y-y0,langt=Math.hypot(dx,dy);at=Math.abs(dx)>12?Math.sign(dx):at||1;tyst();
  if(framme&&!await spela(210,t=>{const s=mjuk(t);flytta(x0,y0);stallning({ner:15*s,tryck:1-.18*s,arm:0,armb:0,kort:-8*s,gap:.1,tittx:s*.9,titty:dy<-20?-s:dy>20?s:0})}))return;
  luft=true;  hus.style.visibility='visible';const h=Math.min(150,46+langt*.16)+Math.max(0,-dy)*.12,ms=Math.min(980,430+langt*.62),flip=snurr??(langt>300&&Math.random()<.55);
  const ok=await spela(ms,t=>{const upp=1-2*t,s=Math.sin(Math.PI*t);flytta(x0+dx*t,y0+dy*(dy<0?ut3(t)*.35+t*.65:t*t*.35+t*.65)-4*h*t*(1-t),flip?360*at*mjuk(t):-7*at*s*upp);
    stallning({ner:-8*s,tryck:1+.1*Math.abs(upp)*s,fv:[44-9*s,160-12*s,26*s],fh:[72-7*s,160-5*s,30*s],arm:.12+.85*s,armb:.12+.8*s,kort:s*(upp>0?6:18),sprid:1+.55*s,gap:.35+.65*s,titty:t>.5?.8*s:-.6*s})});
  luft=false;if(!ok)return;
  plats=p;framme=true;folj();if(!await landa()||min!==nummer)return;ror=false;vila()};
// Flyttar sig sidan under honom, till exempel när en fråga fälls ut, står han kvar på samma sak.
const folj=()=>{if(!plats||!framme)return;const g=plats.e.getBoundingClientRect();if(!g.height){plats=null;return}const nx=g.left+scrollX+plats.cx,ny=g.top+scrollY+plats.dy;if(Math.abs(nx-x)>1||Math.abs(ny-y)>1)flytta(nx,ny)};
const smasaker=[()=>spela(170,t=>stallning({blund:1-.92*Math.sin(Math.PI*t)})),
  ()=>spela(1300,t=>stallning({tittx:Math.sin(t*Math.PI*2),titty:-.2,blund:t>.48&&t<.54?.1:1})),
  ()=>spela(1200,t=>stallning({arm:mjuk(Math.min(1,t*5,(1-t)*5))*(.86+.14*Math.sin(t*38)),gap:.35+.4*Math.sin(Math.PI*t),kort:2*Math.sin(Math.PI*t)})),
  ()=>spela(520,t=>{const s=Math.abs(Math.sin(t*Math.PI*2));flytta(x,plats?plats.e.getBoundingClientRect().top+scrollY+plats.dy-9*s:y);stallning({ner:-3*s,kort:7*s,arm:.12+.5*s,armb:.12+.5*s,fv:[44-2*s,160-3*s,10*s],fh:[72-2*s,160-3*s,10*s]})})];
const vila=()=>{clearTimeout(klocka);if(av||document.hidden)return;klocka=setTimeout(tick,framme&&!synlig()?60:lugn.matches?1500:900+Math.random()*900)};
const skriver=()=>/^(INPUT|TEXTAREA|SELECT)$/.test(document.activeElement?.tagName||'');
const stallDit=p=>{plats=p;framme=true;flytta(p.x,p.y);hus.style.visibility='visible';stallning({})};
async function tick(){if(av||ror||document.hidden)return;folj();const borta=!framme||!synlig()||!plats&&!ledigt(x-scrollX,y-scrollY),stor=performance.now()-senast>3400+Math.random()*2600;
  if(lugn.matches){if(borta){const p=valj();p?stallDit(p):hus.style.visibility='hidden'}return vila()}
  if(borta||stor&&pratar.hidden&&!skriver()){const p=valj();if(p){senast=performance.now();
      if(borta){const ner=!framme||y<scrollY+innerHeight/2;framme=false;x=Math.max(bredd,Math.min(innerWidth-bredd,p.x+(Math.random()<.5?-1:1)*(120+Math.random()*160)));y=ner?scrollY-10:scrollY+innerHeight+hojd+10;stallning({})}
      return hoppa(p)}
    if(borta){hus.style.visibility='hidden';framme=false;return vila()}}
  if(pratar.hidden){ror=true;nummer++;if(!await smasaker[Math.random()<.5?0:1+Math.floor(Math.random()*3)]())return;folj();stallning({});ror=false}vila()}

// ---- Trycker man på honom säger han något. Det som gäller lagret kommer ur listan på sidan. ----
const nyss=()=>{const l=[...document.querySelectorAll('#livelista li')];if(!l.length)return null;const li=l[Math.floor(Math.random()*Math.min(4,l.length))],tid=li.querySelector('time')?.textContent.trim(),hos=li.querySelector('small')?.textContent.trim(),namn=(li.querySelector('a')||li.children[1])?.cloneNode(true);namn?.querySelectorAll?.('small').forEach(q=>q.remove());const n=namn?.textContent.trim();return n&&tid&&hos?`${n} fylldes på ${/sedan|nyss/.test(tid)?'för '+tid.replace(/^för /,''):tid}. ${hos}.`.replace('för nyss','nyss'):null};
const REPLIKER=C.repliker||['Tjena! Bosse heter jag. Jag hoppar tills hyllorna är fulla.',nyss,'Ser du kort i en butik? Tipsa i Spana, så hinner fler dit.','På väg till Gekås? Säg till i Spana om du ser kort.','Ja, jag är öppnad. Nej, du får inte se vad jag drog.',nyss,'Pokémon, One Piece, Magic. Jag är inte kräsen.'];
let replik=0,sluta=0;
const tyst=()=>{pratar.hidden=true;clearTimeout(sluta)};
const sag=()=>{let t=null;for(let i=0;i<REPLIKER.length&&!t;i++){const r=REPLIKER[replik++%REPLIKER.length];t=typeof r==='function'?r():r}
  pratar.textContent='';const p=document.createElement('p');p.textContent=t;const g=document.createElement('button');g.type='button';g.textContent='Göm Bosse';g.onclick=()=>stang(true);pratar.append(p,g);pratar.hidden=false;
  const r=pratar.getBoundingClientRect(),b=document.documentElement.clientWidth,fx=Math.max(12,Math.min(b-r.width-12,x-r.width/2)),over=y-hojd-r.height-12;pratar.style.transform=`translate(${fx}px,${over>scrollY+6?over:y+12}px)`;clearTimeout(sluta);sluta=setTimeout(tyst,7000)};
knapp.onclick=async()=>{if(luft||!plats&&!lugn.matches)return;clearTimeout(klocka);if(lugn.matches){sag();return vila()}folj();const p={x,y};ror=luft=true;nummer++;at=at||1;tyst();
  await spela(130,t=>stallning({ner:14*mjuk(t),tryck:1-.16*mjuk(t),arm:0,armb:0,kort:-8*mjuk(t)}));
  await spela(560,t=>{const s=Math.sin(Math.PI*t);flytta(p.x,p.y-4*66*t*(1-t),360*at*mjuk(t));stallning({ner:-6*s,fv:[44-6*s,160-9*s,20*s],fh:[72+6*s,160-9*s,-14*s],arm:.12+.88*s,armb:.12+.88*s,kort:24*s,sprid:1+.9*s,gap:.35+.65*s})});
  flytta(p.x,p.y);luft=false;if(av)return;sag();if(!await landa())return;ror=false;senast=performance.now();vila()};
document.addEventListener('pointerdown',e=>{if(!pratar.hidden&&!pratar.contains(e.target)&&!hus.contains(e.target))tyst()});
document.addEventListener('keydown',e=>{if(e.key==='Escape')tyst()});

const val=document.createElement('button');val.type='button';val.className='bosseval';
const stang=bort=>{av=bort;minns(bort?'borta':null);val.textContent=bort?'Visa Bosse':'Göm Bosse';C.andrad?.(!bort);nummer++;ror=luft=false;tyst();clearTimeout(klocka);framme=false;plats=null;hus.style.visibility='hidden';if(!bort){senast=0;vila()}};
val.onclick=()=>stang(!av);
window.bosse={arPa:()=>!av,satt:pa=>stang(!pa)};
const igang=()=>{document.head.append(css);storlek();document.body.append(hus,pratar);if(!C.andrad)['footer .mitt>div','footer .mitt','footer','main'].map(q=>document.querySelector(q)).find(Boolean)?.append(val);val.textContent=av?'Visa Bosse':'Göm Bosse';
  let rull=0;addEventListener('scroll',()=>{clearTimeout(rull);rull=setTimeout(()=>{if(!luft&&!av&&(!framme||!synlig())){clearTimeout(klocka);nummer++;ror=false;tyst();tick()}},120)},{passive:true});
  addEventListener('resize',()=>{storlek();if(!ror)folj()});new ResizeObserver(()=>{if(!ror)folj()}).observe(document.body);
  document.addEventListener('visibilitychange',()=>document.hidden?clearTimeout(klocka):ror||vila());
  (document.fonts?.ready||Promise.resolve()).then(()=>{if(!av)klocka=setTimeout(tick,700)})};
document.readyState==='loading'?document.addEventListener('DOMContentLoaded',igang):igang();
})();
