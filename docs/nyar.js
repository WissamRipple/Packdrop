// Nyårstemat. Syns till och med 1 januari 2027 och stänger sedan av sig självt, både på hemsidan och i appen.
(()=>{
const NYAR=Date.parse('2027-01-01T00:00:00+01:00'),SLUT=Date.parse('2027-01-02T00:00:00+01:00');
if(Date.now()>=SLUT||Date.now()<NYAR-864e5)return;
const drops=document.getElementById('f-drops'),lage=document.getElementById('lage'),start=document.getElementById('senast');
if(!drops&&!(lage&&start&&location.pathname==='/'))return;
const lugn=matchMedia('(prefers-reduced-motion:reduce)').matches,FARG=['#ffd500','#ffd500','#fff','#fff2a8','#ff3b2e'];
const el=(t,x,f,k)=>{const e=document.createElement(t);if(x)e.textContent=x;if(k)e.className=k;f&&f.append(e);return e};
el('style',`#nyar{position:relative;display:block;width:100%;margin:14px 0 18px;padding:26px 20px 24px;border:0;border-radius:20px;overflow:hidden;background:linear-gradient(#05060f,#14102a 70%,#2a1a10);color:#fff;text-align:center;cursor:pointer;-webkit-tap-highlight-color:transparent}
#nyar canvas{position:absolute;inset:0;width:100%;height:100%}#nyar b,#nyar span{position:relative;display:block}#nyar b{font:400 clamp(36px,9vw,64px)/1.12 Anton,"Arial Narrow",sans-serif;color:#ffd500;text-shadow:0 2px 14px #000}#nyar span{margin-top:6px;font:600 16px/1.4 Roboto,system-ui,sans-serif;text-shadow:0 1px 6px #000,0 0 3px #000;font-variant-numeric:tabular-nums}
#nyarhimmel{position:fixed;inset:0;width:100%;height:100%;z-index:60;pointer-events:none}.soker #nyar{display:none}`,document.head);

// En himmel som ritar raketer. Ritar bara när något händer.
const himmel=c=>{const x=c.getContext('2d'),R=[],G=[];let W=0,H=0,gar=0,forr=0;
 const matt=()=>{const d=Math.min(devicePixelRatio||1,2);W=c.clientWidth;H=c.clientHeight;c.width=W*d;c.height=H*d;x.setTransform(d,0,0,d,0,0)};
 const small=(px,py,f,s)=>{const n=Math.round(34+26*s);for(let i=0;i<n;i++){const a=i/n*Math.PI*2+Math.random()*.12,v=(70+Math.random()*75)*s;G.push({x:px,y:py,vx:Math.cos(a)*v,vy:Math.sin(a)*v,l:1,d:.62+Math.random()*.35,f:Math.random()<.18?'#fff':f})}};
 const steg=t=>{const d=Math.min((t-forr)/1000,.05)||.016;forr=t;x.clearRect(0,0,W,H);x.lineCap='round';
  for(let i=R.length;i--;){const r=R[i];r.y-=r.v*d;x.strokeStyle='#ffe9a0';x.lineWidth=2;x.beginPath();x.moveTo(r.x,r.y);x.lineTo(r.x,r.y+14);x.stroke();if(r.y<=r.m){R.splice(i,1);small(r.x,r.y,r.f,r.s)}}
  for(let i=G.length;i--;){const g=G[i];g.l-=d*g.d;if(g.l<=0){G.splice(i,1);continue}g.vx*=1-1.3*d;g.vy=g.vy*(1-1.3*d)+42*d;const ox=g.x,oy=g.y;g.x+=g.vx*d;g.y+=g.vy*d;x.globalAlpha=Math.min(1,g.l*1.5);x.strokeStyle=g.f;x.lineWidth=2.4;x.beginPath();x.moveTo(ox-g.vx*.03,oy-g.vy*.03);x.lineTo(g.x,g.y);x.stroke()}
  x.globalAlpha=1;if(R.length||G.length)gar=requestAnimationFrame(steg);else{gar=0;x.clearRect(0,0,W,H)}};
 return{skjut(s=1){if(!W||c.clientWidth!==W||c.clientHeight!==H)matt();if(!W)return;R.push({x:W*(.12+Math.random()*.76),y:H,m:H*(.14+Math.random()*.36),v:H*(1.1+Math.random()*.4),f:FARG[Math.random()*FARG.length|0],s});if(!gar){forr=performance.now();gar=requestAnimationFrame(steg)}}}};

const ruta=el('button');ruta.type='button';ruta.id='nyar';const duk=el('canvas','',ruta),rubrik=el('b','',ruta),under=el('span','',ruta);duk.setAttribute('aria-hidden','true');
if(drops)drops.prepend(ruta);else lage.before(ruta);
const liten=himmel(duk);let stor=null,storduk=null;
const show=(antal,takt)=>{if(lugn)return;if(!storduk){storduk=el('canvas','',document.body);storduk.id='nyarhimmel';storduk.setAttribute('aria-hidden','true');stor=himmel(storduk)}for(let i=0;i<antal;i++)setTimeout(()=>{if(!document.hidden&&storduk)stor.skjut(1.1+Math.random()*.6)},i*takt)};
const tva=n=>String(n).padStart(2,'0');let firat=Date.now()>=NYAR;
const skriv=()=>{const nu=Date.now();if(nu>=SLUT){clearInterval(klocka);clearInterval(raket);ruta.remove();storduk?.remove();storduk=null;return}
 if(nu<NYAR){const s=Math.ceil((NYAR-nu)/1000);rubrik.textContent='Snart 2027!';under.textContent=`${tva(s/3600|0)}:${tva((s%3600)/60|0)}:${tva(s%60)} kvar till nyår`}
 else{rubrik.textContent='Gott nytt år 2027!';under.textContent='Må alla dina packs ha en träff i år';if(!firat){firat=true;show(26,380)}}};
const klocka=setInterval(skriv,1000);let syns=true,kvar=30;
const raket=setInterval(()=>{if(!lugn&&syns&&!document.hidden&&ruta.offsetParent&&kvar>0){kvar--;liten.skjut(.62)}},1300);
if('IntersectionObserver'in window)new IntersectionObserver(e=>{syns=e[0].isIntersecting}).observe(ruta);
ruta.setAttribute('aria-label','Gott nytt år. Tryck för fyrverkerier');ruta.onclick=()=>{kvar=30;show(7,260)};skriv();
// En kort hälsning första gången man öppnar.
let sett=false;try{sett=sessionStorage.getItem('nyar');sessionStorage.setItem('nyar','1')}catch{}if(!sett)setTimeout(()=>show(6,420),1200);
})();
