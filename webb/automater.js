// Automater: var kortautomaterna i Sverige står, närmast först, och vad som ligger i dem när ägaren visar det. Samma fil används på hemsidan och i appen.
// Sidan som använder den lämnar med sig hur den hämtar listan, öppnar länkar och hittar platsen: AUTOMAT.starta({rot, hamta, lank, plats, fraga, tipsa}).
window.AUTOMAT=(()=>{
const st=(n,a,b)=>n+' '+(n===1?a:b),el=(t,x,f,k)=>{const e=document.createElement(t);if(x!=null&&x!=='')e.textContent=x;if(k)e.className=k;f&&f.append(e);return e},knapp=(x,f,k,gor)=>{const b=el('button',x,f,k);b.type='button';b.onclick=gor;return b};
const MANAD='januari februari mars april maj juni juli augusti september oktober november december'.split(' '),dag=d=>{const[,m,x]=d.split('-').map(Number);return x+' '+MANAD[m-1]};
const sedan=t=>{const m=Math.max(1,Math.round((Date.now()/1e3-t)/60));return m<60?m+' min':Math.round(m/60)+' tim'};
const RAD=Math.PI/180,avstand=(a,b)=>{const x=Math.sin((b[0]-a[0])*RAD/2)**2+Math.cos(a[0]*RAD)*Math.cos(b[0]*RAD)*Math.sin((b[1]-a[1])*RAD/2)**2;return 12742*Math.asin(Math.sqrt(x))};
const LAND='M375 -155l-5 4-6 7-9 0 2 5-7 0-8-10-4 5 2 16 4 1 0 5 10 4-7 1-3 22-6 6 0 12 4 0-1 10 6 1-1 7-8-8 1 4-5-4-6-1 6 4-8 5 7 3-8-1 3 2-4 2 6 2-5 1 4 2 0 9 3-1-6 5 9 9-7-2 3 4-5-3 6 8-4 4 0 8 3 2-2 8 4 1-4 6 9 18-8 8 9 4-1 3 12-3 5 4-3 3 3 8 4 0 4-9 8 0-1 8 16 13-2 5 10-2 3 6-3 0 9 5-10-2-5-6 6 13 4 3 2-1 2 10 0-7 4-1 4 3 3 11-2-7 3-4 5 17 6 7 2-2-2 6-7-9 2 8-10 8 16-1 0 4-5 2-2-3-10 8 1 3-4 0-1 6-13 10-6 0 2 8-6-1-1-5-3 0-3 6-2-1 7 7-3 1 6 1 6-6 7 4-1-6 3 0-4-4 3 1 8 10-6 3-12-2-1 6 7 4-5 0 6 8-21 9-7 19-6-10 0 7 0-23-3 7-2-12-5 21 3 4-5 2 3 4-7-4 2 10-8-1 1 6-17 0 6 5-3 4-6-3 3 5-5 1-36-4 1 3-4 0 8 0 3 5 3-6 18 4 2 8 6 4-10 6-18-5 18 11 1 3-7-1 4 5 4-2-4 5 4 2 1 6-2 6-8-7 6 11-3 3 4 4-3 2-3-3 5 6 1 9-4-4-4 2 2-2-6-8 3 11-6-1 12 16-14-16 15 20-7-1 2 8-3 4-2-4 0 6 5 1 4 9-12 19 0 10 6 13-7 0-2 25 3 2-5 2 0 10-6 2-11 38-10 17-3-2 2-5-9-4-3 4 0-5-6 6-4-3-2 4-3-1 0-4-5 4-7-4-1 4-17-2-2 5 5 9-8 2-3-5-11 11-6 9-2 12 9 22-11 13-13-5-14 2-13 7-21-5-7 2 1-6 4 2 3-3-4-10 7-14-6-6 0-8-6-6-19-41 13 8 6-2 1-4-11-14 5-5 9 1 2-9-3-10-7 0-7-17-13-10 0-9-10-18 2-2-5-3 3 0-3-1 2-6-4-4 3-4-3 0 0-7-4 11-4-4 1-23-3 1-2-5 5-4-11 0 5-8-8-6 6-6 1-20 5-12-4-8 4-3-8 0-11 9 8-18-4 2-2-6-2 12-6 7 1-12-4 4 4-9-4 7-6 2 3-23-5-14 3-9-2-11-5-3 4-4-4-2 4-7 7-2 6 11 1 9 11-2 7-33-7-36 12-10-3-16 15-3 18-18 0-23 6-11 0-10-11-23-7-25 23-5 10-30-14-20-11-3-13-15 8-56-11-30zM327 373l-12 28 0 12-17 53-4 15-4 1 1-36 10-28 6-3 12-41 4-5zM426 318l2 4-7 5 0 5-7 0-3 10 3 2-2 14 7 3 1 5-13 8 2 7-16 10 3 1-5 3-1 7 3 3-6 6-8 2 8-17-5 2 2-6-7-13 4-12-2-17 28-36 3-1 4 9 2-9 3 0 0 3 4-2zM53 282l0 10-5 3-6-2-4 3-3-2 0 4-2-5 6-9 7-3 1-5z',SJO='M172 198l-7 7 2 5-3 12-4 2-2 7-8 7-3-3-14 7-8 13-4-4 3-7-16 3 3 5-13 9 1 2-7 6-2-1 6-11-6 8-10 2-1-2 17-24-7-4 1-11-3 2-3-4 2-2 4 2-5-15 6 6-2 7 4 1 7-25 1 2 7-4 0 4 10 4-1 4 8 9 3-4-10-35 3-1-1-5 3-4 2 6 4 0-2-3 2-3 9 1 11-5 0 3 5-2-1 7 3 0 0-3 6 5 2-4 3 4 3-1-1 11-7 12 2 4 5-2 1-5zM213 224l3 3-3 15-4 4 7 2 0 4-5 7-4-1-6 8-4 19-13 24-4 14-6 3-4-15 8-31 13-25 4-14 17-18 1-6 4 5zM288 176l-26 9 3 3-5 3-13-4 4-3-5-2 0-4-7 2-9-2 1-3 9 2 7-5 13 6 1-5 0 3 12 2 11-4zM221 16l-1 5-4 2 0 9-5-2 3-3-1-4-10 4-3-7-9-7 4-8 17 14zM377 172l-6 0-5 11-3-5-4 0 2 1-3 2-1-4-5-1-1 7-6-9-6-2 2 8-9-1 3-2-2-4 3-3-13-1-11-13-7 2 10 8-4 0-8-9-3 3-27-1-3-4 11 2 2-2 2 4 4-5 4 1-1-3 5-2-2-5 2-1 8 8 6-7 7 5 6-1-3-4 2-1 4 6 15 8-4-15 2-4 0 5 6 6 3 0-1 5 6 0 4 5 3-9-11-12 2-7-4-1-1 3 1 14-4-11 2-5-6-2 9-1 2-5 5 8-5 7 7 3 0-7 5 11-2 20z',B=445,HJ=585,punkt=(la,lo)=>[(lo*.51504-5.55)*100,(61.05-la)*100];
let H=null,D=null,fel=false,hamtar=false,lan='',grupp=null,karta=false;

const CSS=`.amat{--yta:#1b1a17;--linje:#3a3832;--dov:#bdb8aa;--gul:#ffd500;--rod:#e3170a;--krusa:conic-gradient(from 135deg at 50% 0,#000 90deg,transparent 0) 50% 0/22px 12px repeat-x}
.amat h2,.amat h3{font-family:Anton,"Arial Narrow",sans-serif;font-weight:400;line-height:1.14;margin:0;padding:0;text-wrap:balance}.amat p,.amat ul{margin:0;padding:0}.amat ul{list-style:none}
.amat button{font-family:inherit;font-size:16px;text-align:center;cursor:pointer;-webkit-tap-highlight-color:transparent}.amat :focus-visible{outline:3px solid var(--gul);outline-offset:3px}
.aom{font-size:17px;line-height:1.5}.aom small{display:block;color:var(--dov);font-size:15px}
.aval{display:flex;gap:10px;margin-top:16px}.aval button{flex:1;min-height:54px;border-radius:14px;border:2px solid var(--gul);background:var(--gul);color:#000;font-weight:700}.aval .ihalig{background:none;color:var(--gul)}.aval button:disabled{opacity:.6}
.afel{margin-top:12px!important;color:#fff}
.alan{display:flex;gap:9px;overflow-x:auto;scrollbar-width:none;margin:18px calc(var(--kant,0px)*-1) 0;padding:3px var(--kant,0px)}.alan::-webkit-scrollbar{display:none}
.alan button{flex:none;min-height:44px;padding:0 14px;border:2px solid var(--linje);border-radius:12px;background:none;color:#fff;font-weight:600}.alan small{font-size:14px;color:var(--dov);font-weight:500;margin-left:6px}.alan [aria-pressed=true]{background:var(--gul);border-color:var(--gul);color:#000}.alan [aria-pressed=true] small{color:#000}
.akarta{position:relative;aspect-ratio:445/585;max-width:460px;margin:18px auto 0}.akarta svg{display:block;width:100%;height:100%;-webkit-mask:linear-gradient(transparent,#000 9%);mask:linear-gradient(transparent,#000 9%)}
.apunkt{position:absolute;transform:translate(-50%,-50%);width:44px;height:44px;padding:0;border:0;background:none;display:grid;place-items:center;z-index:1}.apunkt i{display:grid;place-items:center;font:400 15px/1 Anton,"Arial Narrow",sans-serif;background:var(--gul);color:#000;border-radius:99px;min-width:16px;height:16px;box-shadow:0 0 0 3px #000}.apunkt.flera{z-index:2}.apunkt.flera i{min-width:28px;height:28px}.apunkt[aria-pressed=true] i{background:#fff;box-shadow:0 0 0 3px #000,0 0 0 6px var(--gul)}.apunkt:hover i{background:#fff}
.anamn{position:absolute;font-size:13px;line-height:1;font-weight:600;color:#fff;white-space:nowrap;pointer-events:none;text-shadow:0 0 3px #000,0 0 3px #000,0 0 6px #000;transform:translate(-50%,-50%);z-index:3}
.adu{position:absolute;width:18px;height:18px;margin:-9px 0 0 -9px;border-radius:50%;background:var(--rod);border:3px solid #fff;z-index:4;pointer-events:none}
.anara{position:relative;margin:26px calc(var(--kant,0px)*-1) 0;padding:34px var(--kant,20px) 36px;color:#000;background:repeating-conic-gradient(from 6deg at 80% 30%,#ffc000 0 8deg,var(--gul) 8deg 16deg)}.anara::before,.anara::after{content:"";position:absolute;left:0;right:0;height:12px;background:var(--krusa)}.anara::before{top:0}.anara::after{bottom:0;transform:scaleY(-1)}
.anara>p:first-child{font-weight:700}.anara h2{font-size:clamp(32px,8vw,44px);margin:6px 0!important}.anara p{line-height:1.45}.anara .aga{color:#000}.anara .alank a{color:#000;text-decoration-color:#000}.anara .alank a:first-child{background:#000;color:var(--gul);border-color:#000}.anara .afack b{color:#000}.anara .afack small,.anara .alas{color:#000}.anara :focus-visible{outline-color:#000}
.agrupp{margin-top:40px!important;font-size:30px}.aplats{padding:20px 0;border-bottom:1px solid var(--linje)}.aplats h3{font-size:23px}.ahuvud{display:flex;gap:16px;justify-content:space-between;align-items:baseline}.akm{flex:none;font:400 22px/1.1 Anton,"Arial Narrow",sans-serif;color:var(--gul)}.aplats p{line-height:1.45;margin-top:3px}.aga{color:var(--dov);font-size:15px;text-wrap:pretty}
.asnart{color:var(--gul);font-weight:600}
.alank{display:flex;flex-wrap:wrap;gap:4px 16px;margin-top:8px}.alank a{min-height:44px;display:inline-flex;align-items:center;color:#fff;font-weight:600;text-decoration:underline;text-decoration-color:var(--gul);text-decoration-thickness:2px;text-underline-offset:5px}.alank a:first-child{text-decoration:none;border:2px solid var(--gul);border-radius:12px;padding:0 16px}
.alas{font-size:15px;color:var(--dov);margin-top:12px!important}.alas b{color:#fff}.anara .alas b{color:#000}
.afack{display:flex;gap:12px;overflow-x:auto;scrollbar-width:none;margin:10px calc(var(--kant,0px)*-1) 0!important;padding:2px var(--kant,0px)!important}.afack::-webkit-scrollbar{display:none}.afack li{flex:0 0 104px}
.abild{display:grid;place-items:center;aspect-ratio:1;border-radius:12px;overflow:hidden;background:var(--yta);position:relative}.abild.klar{background:#fff}.abild img{position:absolute;inset:0;width:100%;height:100%;padding:8px;box-sizing:border-box;object-fit:contain}
.afack b{display:block;font-weight:500;font-size:14px;line-height:1.25;margin-top:7px;overflow-wrap:anywhere}.afack span{font:400 18px/1.2 Anton,"Arial Narrow",sans-serif;display:block;margin-top:3px}
.atom{margin-top:26px;padding:24px 22px;border-radius:18px;background:var(--yta);line-height:1.5}.atom b{display:block;font-size:19px;margin-bottom:4px}.atom button{margin-top:16px;min-height:50px;padding:0 20px;border:0;border-radius:12px;background:var(--gul);color:#000;font-weight:700}
.afin{color:var(--dov);font-size:14px;line-height:1.5;margin-top:30px!important}
@media(max-width:899px){.akarta:not(.oppen){display:none}}
@media(min-width:900px){.amat.ord{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,400px);gap:0 64px;align-items:start}.akartrad{position:sticky;top:var(--akant,150px);grid-column:2;grid-row:1}.alista{grid-column:1;grid-row:1}.akarta{margin:0;max-width:calc((100vh - var(--akant,150px) - 30px)*.76)}.akartknapp{display:none}.aval button{flex:none;padding:0 26px}.alan{flex-wrap:wrap}.anara{margin-inline:0;padding-inline:28px}.afack{margin-inline:0!important;padding-inline:0!important}}
@media(hover:hover){.alan button:hover{border-color:var(--gul)}}`;

const alla=()=>D.platser.filter(p=>p.la&&p.lo&&p.adress),star=()=>alla().filter(p=>!p.snart),antal=l=>l.reduce((s,p)=>s+(p.antal||1),0);
const vag=p=>'https://www.google.com/maps/dir/?api=1&destination='+encodeURIComponent([p.namn,p.adress,(p.postnr+' '+p.ort).trim()].join(', ')),tidlank=p=>'https://www.google.com/maps/search/?api=1&query='+encodeURIComponent([p.namn.replace(/^Vid /,''),p.adress,p.ort].join(', '));
const kmText=(k,cirka)=>cirka?(k<1.5?'1 km':Math.round(k)+' km'):k<.95?Math.max(1,Math.round(k*10))*100+' m':k<9.95?k.toFixed(1).replace('.',',')+' km':Math.round(k)+' km';
const lank=(t,f,u)=>{const a=el('a',t,f);H.lank(a,u);return a};

// En automat. Den närmaste får det gula kortet, resten står som rader.
const rad=(p,far,u,stor)=>{const a=el('article','',far,stor?'anara':'aplats'),km=u&&kmText(avstand(u.ll,[p.la,p.lo]),u.cirka);
  if(stor){el('p',`Närmast ${u.namn}, ${u.cirka?'cirka ':''}${km}`,a);el('h2',p.namn,a)}else{const h=el('div','',a,'ahuvud');el('h3',p.namn,h);if(km)el('span',km,h,'akm')}
  el('p',[p.adress,(p.postnr+' '+p.ort).trim()].join(', '),a);if(p.antal>1||p.var)el('p',[p.antal>1?p.antal+' automater':'',p.var||''].filter(Boolean).join('. '),a);
  if(p.snart)el('p',p.snart,a,'asnart');
  if(p.tider&&!p.snart)el('p','Ordinarie tider: '+p.tider[0].toLowerCase()+p.tider.slice(1),a,'aga');if(p.kort)el('p',p.kort,a,'aga');
  if(p.uppe===false)el('p','Ägaren visar automaten som avstängd just nu.',a,'asnart');
  const v=p.varor||[];if(v.length&&Date.now()/1e3-p.last<14400){const t=el('p','',a,'alas');el('b','I automaten nu',t);t.append(`, läst för ${sedan(p.last)} sedan`);const l=el('ul','',a,'afack');l.tabIndex=0;l.setAttribute('aria-label','I automaten nu');
    for(const x of v){const i=el('li','',l),y=el('span','',i,'abild');if(x.bild){const b=new Image();b.alt='';b.loading='lazy';b.referrerPolicy='no-referrer';b.onload=()=>y.classList.add('klar');b.onerror=()=>b.remove();b.src=x.bild;y.append(b)}el('b',x.namn,i);el('span',x.kr+' kr',i)}}
  const k=el('div','',a,'alank');lank('Visa vägen',k,vag(p));if(!p.tider&&!p.snart)lank('Öppettider',k,tidlank(p));lank(p.agare,k,p.lank);return a};

// Automater som skulle hamna på varandra på kartan slås ihop till en siffra.
const hopar=l=>{const g=[];for(const p of l){const[x,y]=punkt(p.la,p.lo),n=g.find(q=>Math.hypot(q.x-x,q.y-y)<27);if(n){n.p.push(p);n.x+=(x-n.x)/n.p.length;n.y+=(y-n.y)/n.p.length}else g.push({x,y,p:[p]})}
  for(const q of g){const n=new Map();for(const p of q.p)n.set(p.ort,(n.get(p.ort)||0)+1);q.ort=[...n].sort((a,b)=>b[1]-a[1])[0][0];q.orter=n.size}return g};
const ritaKarta=(far,u)=>{const r=el('div','',far,'akartrad'),k=el('div','',r,'akarta'+(karta?' oppen':''));k.innerHTML=`<svg viewBox="0 0 ${B} ${HJ}" aria-hidden="true"><path d="${LAND}" fill="#1b1a17" stroke="#6b675b" stroke-width="1.500" stroke-linejoin="round"/><path d="${SJO}" fill="#000" stroke="#4a473e"/></svg>`;
  const g=hopar(star()),tagna=[];for(const q of g){const n=antal(q.p),b=knapp('',k,'apunkt'+(n>1?' flera':''),()=>{const samma=grupp&&grupp.k===nyckel(q);grupp=samma?null:{k:nyckel(q),ids:new Set(q.p.map(p=>p.id)),ort:q.ort,orter:q.orter};lan='';rita();if(!samma)visaLista()});
    el('i',n>1?n:'',b);b.style.left=q.x/B*100+'%';b.style.top=q.y/HJ*100+'%';b.setAttribute('aria-pressed',!!grupp&&grupp.k===nyckel(q));b.setAttribute('aria-label',st(n,'automat','automater')+' '+(q.orter>1?'runt ':'i ')+q.ort)}
  // Ortnamn bara där de får plats, störst först.
  for(const q of [...g].sort((a,b)=>antal(b.p)-antal(a.p))){const w=q.ort.length*8.2+6,mal=antal(q.p)>1?22:15,prov=[[q.x+mal,q.y],[q.x-mal-w,q.y],[q.x-w/2,q.y+mal+7],[q.x-w/2,q.y-mal-7]].map(([x,y])=>({x,x2:x+w,y:y-9,y2:y+9})).find(b=>b.x>-6&&b.x2<B+6&&!tagna.some(t=>b.x<t.x2&&b.x2>t.x&&b.y<t.y2&&b.y2>t.y)&&!g.some(z=>{const r=antal(z.p)>1?17:11;return z!==q&&z.x>b.x-r&&z.x<b.x2+r&&z.y>b.y-r+4&&z.y<b.y2+r-4}));
    if(!prov)continue;tagna.push(prov);const n=el('span',q.ort,k,'anamn');n.style.left=(prov.x+prov.x2)/2/B*100+'%';n.style.top=(prov.y+9)/HJ*100+'%'}
  if(u&&u.exakt){const[x,y]=punkt(...u.ll);if(x>0&&x<B&&y>0&&y<HJ){const d=el('span','',k,'adu');d.style.left=x/B*100+'%';d.style.top=y/HJ*100+'%'}}};
const nyckel=q=>q.p.map(p=>p.id).sort().join();
const visaLista=()=>{const m=H.rot()?.querySelector('.atraff');if(m&&innerWidth<900)m.scrollIntoView({behavior:matchMedia('(prefers-reduced-motion:reduce)').matches?'auto':'smooth',block:'start'})};

const ladda=async()=>{if(hamtar)return;hamtar=true;fel=false;try{const s=await H.hamta(),d=typeof s==='string'?JSON.parse(s):s;if(!Array.isArray(d?.platser))throw 0;D=d}catch{fel=!D}hamtar=false;rita()};
const rita=()=>{const r=H?.rot();if(!r)return;if(!document.getElementById('amatcss')){const s=el('style',CSS,document.head);s.id='amatcss'}
  if(!D){if(!fel&&r.querySelector('.astat'))return;r.textContent='';r.className='amat';const t=el('div','',r,'atom');if(fel){el('b','Listan gick inte att hämta.',t);el('p','Kontrollera att du är uppkopplad och försök igen.',t);knapp('Försök igen',t,'',()=>{fel=false;rita();ladda()})}else el('b','Hämtar automaterna.',t);return}
  const rull=r.querySelector('.alan')?.scrollLeft||0,s=star(),pl=H.plats(),u=pl.ll?pl:null;r.textContent='';r.className='amat ord';
  const L=el('div','',r,'alista');ritaKarta(r,u);
  const om=el('p',`${st(antal(s),'kortautomat','kortautomater')} i ${st(new Set(s.map(p=>p.ort)).size,'ort','orter')}.`,L,'aom');el('small',`Adresserna kollades ${dag(D.kollad)}.`,om);
  const v=el('div','',L,'aval');const n=knapp(pl.letar?'Letar efter dig':u&&u.exakt?'Uppdatera platsen':'Närmast mig',v,u&&u.exakt?'ihalig':'',()=>{lan='';grupp=null;H.fraga()});n.disabled=!!pl.letar;
  const kk=knapp(karta?'Dölj kartan':'Visa kartan',v,'ihalig akartknapp',()=>{karta=!karta;rita()});kk.setAttribute('aria-expanded',karta);
  if(pl.fel)el('p',pl.fel,L,'afel').setAttribute('role','status');
  // På telefonen ligger kartan mellan knapparna och listan, på datorn bredvid.
  if(innerWidth<900)v.after(r.querySelector('.akartrad'));
  const nl=new Map();for(const p of s)nl.set(p.lan||'Nya',(nl.get(p.lan||'Nya')||0)+(p.antal||1));if(lan&&!nl.has(lan))lan='';
  const c=el('div','',L,'alan');c.setAttribute('role','group');c.setAttribute('aria-label','Område');
  for(const[k,x]of[['',antal(s)],...[...nl].sort((a,b)=>b[1]-a[1]||a[0].localeCompare(b[0],'sv'))]){const b=knapp(k||'Hela Sverige',c,'',()=>{lan=k;grupp=null;rita()});el('small',x,b);b.setAttribute('aria-pressed',lan===k&&!grupp)}c.scrollLeft=rull;
  const T=el('div','',L,'atraff');T.style.scrollMarginTop='var(--akant,16px)';let l=s.filter(p=>grupp?grupp.ids.has(p.id):!lan||(p.lan||'Nya')===lan);
  if(grupp){const h=el('h2',`${st(antal(l),'automat','automater')} ${grupp.orter>1?'runt':'i'} ${grupp.ort}`,T,'agrupp');h.style.marginTop='30px'}
  if(u){l.sort((a,b)=>avstand(u.ll,[a.la,a.lo])-avstand(u.ll,[b.la,b.lo]));l.forEach((p,i)=>rad(p,T,u,!i&&!lan&&!grupp))}
  else{const o=[...nl.keys()].sort((a,b)=>nl.get(b)-nl.get(a)||a.localeCompare(b,'sv'));for(const k of o){const x=l.filter(p=>(p.lan||'Nya')===k).sort((a,b)=>a.ort.localeCompare(b.ort,'sv')||a.namn.localeCompare(b.namn,'sv'));if(!x.length)continue;if(!grupp)el('h2',k==='Nya'?'Nya på listan':k,T,'agrupp');for(const p of x)rad(p,T)}}
  const sn=alla().filter(p=>p.snart&&!grupp&&(!lan||p.lan===lan));if(sn.length){el('h2','På väg',T,'agrupp');if(u)sn.sort((a,b)=>avstand(u.ll,[a.la,a.lo])-avstand(u.ll,[b.la,b.lo]));for(const p of sn)rad(p,T,u)}
  const t=el('div','',L,'atom');t.style.marginTop='44px';el('b','Saknas en automat?',t);el('p','Skriv var den står, så lägger vi in den. Säg gärna till om någon har flyttat också.',t);knapp('Tipsa om en automat',t,'',()=>H.tipsa());
  el('p','Automaterna sköts av sina ägare och inte av Packtown. Tiderna är platsens vanliga och kan ändras vid helger, så kolla innan du åker långt.',L,'afin')};
let bred=innerWidth>=900;addEventListener('resize',()=>{const b=innerWidth>=900;if(b!==bred){bred=b;if(D)rita()}});
return{starta(h){H=h;rita();ladda()},rita,ladda,antal:()=>D?antal(star()):0};
})();
