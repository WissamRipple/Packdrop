// Centreringsmätaren: hur jämn är ramen runt kortet? Samma fil på packtown.se och i appen. Bilden lämnar aldrig telefonen.
// Den sätter inget betyg. Den mäter ramen och jämför med gränserna som PSA och CGC själva skrivit ut.
window.CENTRERA=(()=>{
const el=(t,x,f,k)=>{const e=document.createElement(t);if(x!=null&&x!=='')e.textContent=x;if(k)e.className=k;f&&f.append(e);return e};
// Högsta andelen för den bredaste kanten, fram och bak. Lästa 1 januari 2027 på psacard.com och cgccards.com.
const GRANS=[['PSA 10',55,75],['CGC Gem Mint 10',55,75],['PSA 9',60,90]],NARA=1.5,MM=12; // 12 bildpunkter per millimeter, kortet är 63 × 88 mm
const mitt=l=>{l=[...l].sort((a,b)=>a-b);return l[l.length>>1]};

// ---- Räknandet, utan skärm så att det går att prova ----
// Avbildningen från en rät rektangel w × h till fyra hörn i bilden: vänster upp, höger upp, höger ner, vänster ner.
const avbild=(q,w,h)=>{const r=[[0,0],[w,0],[w,h],[0,h]],A=[];q.forEach(([X,Y],i)=>{const[x,y]=r[i];A.push([x,y,1,0,0,0,-x*X,-y*X,X],[0,0,0,x,y,1,-x*Y,-y*Y,Y])});
 for(let i=0;i<8;i++){let p=i;for(let j=i;j<8;j++)if(Math.abs(A[j][i])>Math.abs(A[p][i]))p=j;[A[i],A[p]]=[A[p],A[i]];if(Math.abs(A[i][i])<1e-9)return null;for(let j=0;j<8;j++)if(j!==i){const f=A[j][i]/A[i][i];for(let k=i;k<9;k++)A[j][k]-=f*A[i][k]}}
 const m=A.map((r,i)=>r[8]/r[i]);return(x,y)=>{const n=m[6]*x+m[7]*y+1;return[(m[0]*x+m[1]*y+m[2])/n,(m[3]*x+m[4]*y+m[5])/n]}};
// Rätar upp kortet, så att en sned bild inte ger fel mått.
const rata=(b,q)=>{const l=(a,c)=>Math.hypot(a[0]-c[0],a[1]-c[1]),ligger=l(q[0],q[1])+l(q[3],q[2])>l(q[1],q[2])+l(q[0],q[3]),w=(ligger?88:63)*MM,h=(ligger?63:88)*MM,f=avbild(q,w,h);if(!f)return null;
 const ut=new ImageData(w,h),d=b.data,o=ut.data,W=b.width,H=b.height;for(let y=0,k=0;y<h;y++)for(let x=0;x<w;x++,k+=4){const[u,v]=f(x+.5,y+.5),X=Math.min(W-2,Math.max(0,u-.5)),Y=Math.min(H-2,Math.max(0,v-.5)),i=X|0,j=Y|0,a=X-i,c=Y-j,p=(j*W+i)*4,n=p+W*4;
  for(let z=0;z<3;z++)o[k+z]=(d[p+z]*(1-a)+d[p+4+z]*a)*(1-c)+(d[n+z]*(1-a)+d[n+4+z]*a)*c;o[k+3]=255}return ut};
// Linje genom punkterna som tål att en del ligger fel: den par av punkter som flest andra håller med om, sedan finjusterad. Ger x=k·y+m.
const linje=p=>{if(p.length<12)return null;let bast=null,flest=0;for(let i=0;i<160;i++){const a=p[(i*7919)%p.length],c=p[(i*104729+p.length/2|0)%p.length];if(Math.abs(a[1]-c[1])<p.length/6)continue;const k=(a[0]-c[0])/(a[1]-c[1]),m=a[0]-k*a[1],n=p.reduce((s,q)=>s+(Math.abs(q[0]-k*q[1]-m)<1.6),0);if(n>flest){flest=n;bast=[k,m]}}
 if(!bast||flest<p.length*.45)return null;const g=p.filter(q=>Math.abs(q[0]-bast[0]*q[1]-bast[1])<1.6),n=g.length,sy=g.reduce((s,q)=>s+q[1],0)/n,sx=g.reduce((s,q)=>s+q[0],0)/n,k=g.reduce((s,q)=>s+(q[1]-sy)*(q[0]-sx),0)/(g.reduce((s,q)=>s+(q[1]-sy)**2,0)||1);return[k,sx-k*sy]};
// Går tvärs över varje sida i full storlek och letar den första skarpa kanten utifrån. En skugga är mjuk och räknas inte.
const finslipa=(b,q,s)=>{const d=b.data,W=b.width,H=b.height,prov=(x,y)=>{x=Math.min(W-2,Math.max(0,x-.5));y=Math.min(H-2,Math.max(0,y-.5));const i=x|0,j=y|0,a=x-i,c=y-j,p=(j*W+i)*4,n=p+W*4;return[0,1,2].map(z=>(d[p+z]*(1-a)+d[p+4+z]*a)*(1-c)+(d[n+z]*(1-a)+d[n+4+z]*a)*c)};
 const rader=[];for(let k=0;k<4;k++){const A=q[k],B=q[(k+1)%4],l=Math.hypot(B[0]-A[0],B[1]-A[1]),e=[(B[0]-A[0])/l,(B[1]-A[1])/l],n=[-e[1],e[0]],U=Math.max(8,l*.012),I=Math.max(16,l*.035),P=[]; // n pekar inåt
  for(let i=0;i<110;i++){const t=l*(.07+.86*i/109),x=A[0]+e[0]*t,y=A[1]+e[1]*t,g=[];for(let u=-U;u<=I;u+=.5){const a=prov(x+n[0]*(u-1.2),y+n[1]*(u-1.2)),c=prov(x+n[0]*(u+1.2),y+n[1]*(u+1.2));g.push(Math.hypot(a[0]-c[0],a[1]-c[1],a[2]-c[2]))}
   const m=Math.max(...g);if(m<22)continue;let j=g.findIndex((v,i)=>v>m*.5&&v>=(g[i-1]||0)&&v>=(g[i+1]||0));if(j<0)continue;let sv=0,sg=0;for(let z=Math.max(0,j-4);z<=Math.min(g.length-1,j+4);z++){sv+=g[z]*z;sg+=g[z]}P.push([-U+sv/sg*.5,t])}
  const f=linje(P);rader.push(f?[[A[0]+n[0]*f[1],A[1]+n[1]*f[1]],[B[0]+n[0]*(f[0]*l+f[1]),B[1]+n[1]*(f[0]*l+f[1])]]:[A,B])}
 const kors=([a,b],[c,d])=>{const x=(a[0]-b[0])*(c[1]-d[1])-(a[1]-b[1])*(c[0]-d[0]),p=a[0]*b[1]-a[1]*b[0],r=c[0]*d[1]-c[1]*d[0];return Math.abs(x)<1e-6?c:[(p*(c[0]-d[0])-(a[0]-b[0])*r)/x,(p*(c[1]-d[1])-(a[1]-b[1])*r)/x]};
 return q.map((a,k)=>{const z=kors(rader[(k+3)%4],rader[k]);return Math.hypot(z[0]-a[0],z[1]-a[1])<Math.max(40,W*.05)?z:a})};
// Letar upp kortet mot bakgrunden. Hittar den inget säkert får man en ram att dra i.
const hitta=b=>{const s=Math.max(1,Math.max(b.width,b.height)/420),w=b.width/s|0,h=b.height/s|0,d=b.data,px=new Float32Array(w*h*3);
 for(let y=0;y<h;y++)for(let x=0;x<w;x++){const n=Math.max(1,s|0);let r=0,g=0,c=0,a=0;for(let j=0;j<n;j++)for(let i=0;i<n;i++){const p=((y*s+j|0)*b.width+(x*s+i|0))*4;r+=d[p];g+=d[p+1];c+=d[p+2];a++}const k=(y*w+x)*3;px[k]=r/a;px[k+1]=g/a;px[k+2]=c/a}
 const kant=[[],[],[]],m=Math.max(2,Math.round(Math.min(w,h)*.02));for(let y=0;y<h;y++)for(let x=0;x<w;x++)if(x<m||y<m||x>=w-m||y>=h-m)for(let z=0;z<3;z++)kant[z].push(px[(y*w+x)*3+z]);
 const bg=kant.map(mitt),av=(x,y)=>{const k=(y*w+x)*3;return Math.hypot(px[k]-bg[0],px[k+1]-bg[1],px[k+2]-bg[2])};const spr=[];for(let y=0;y<h;y+=3)for(const x of[0,1,w-2,w-1])spr.push(av(x,y));for(let x=0;x<w;x+=3)for(const y of[0,1,h-2,h-1])spr.push(av(x,y));spr.sort((a,c)=>a-c);
 const gr=Math.max(26,Math.min(90,spr[spr.length*.9|0]*1.6)),fg=(x,y)=>av(x,y)>gr,hel=(x,y,dx,dy)=>{let n=0;for(let i=0;i<7;i++)n+=fg(Math.min(w-1,Math.max(0,x+dx*i)),Math.min(h-1,Math.max(0,y+dy*i)));return n>=6};
 const V=[],Ho=[],U=[],N=[];for(let y=h*.06|0;y<h*.94;y++){for(let x=1;x<w*.6;x++)if(fg(x,y)&&hel(x,y,1,0)){V.push([x,y]);break}for(let x=w-2;x>w*.4;x--)if(fg(x,y)&&hel(x,y,-1,0)){Ho.push([x+1,y]);break}}
 for(let x=w*.06|0;x<w*.94;x++){for(let y=1;y<h*.6;y++)if(fg(x,y)&&hel(x,y,0,1)){U.push([y,x]);break}for(let y=h-2;y>h*.4;y--)if(fg(x,y)&&hel(x,y,0,-1)){N.push([y+1,x]);break}}
 const v=linje(V),r=linje(Ho),u=linje(U),n=linje(N);if(!v||!r||!u||!n)return null;const skar=(a,c)=>{const y=(c[0]*a[1]+c[1])/(1-c[0]*a[0]);return[a[0]*y+a[1],y]},q=[skar(v,u),skar(r,u),skar(r,n),skar(v,n)];
 const L=(a,c)=>Math.hypot(a[0]-c[0],a[1]-c[1]),br=(L(q[0],q[1])+L(q[3],q[2]))/2,ho=(L(q[0],q[3])+L(q[1],q[2]))/2,f=Math.max(br,ho)/Math.min(br,ho);if(q.flat().some(x=>!isFinite(x))||br*ho<w*h*.1||f<1.22||f>1.6||q.some(([x,y])=>x<-2||y<-2||x>w+2||y>h+2))return null;return finslipa(b,q.map(([x,y])=>[x*s,y*s]),s)};
// Var slutar ramen och börjar bilden? Går inåt från varje kant tills färgen byts längs större delen av sidan.
const ram=b=>{const w=b.width,h=b.height,d=b.data,ut={};for(const[sida,langd,djup,pa]of[['v',h,w,(s,t)=>[t,s]],['h',h,w,(s,t)=>[w-1-t,s]],['u',w,h,(s,t)=>[s,t]],['n',w,h,(s,t)=>[s,h-1-t]]]){
 const S=[];for(let i=0;i<90;i++)S.push(Math.round(langd*(.18+.64*i/89)));const c=(s,t)=>{const[x,y]=pa(s,t),p=(y*w+x)*4;return[d[p],d[p+1],d[p+2]]};
 const a=MM*.8|0,e=MM*1.5|0,ref=S.map(s=>{const l=[];for(let t=a;t<=e;t++)l.push(c(s,t));return[0,1,2].map(z=>mitt(l.map(q=>q[z])))}),all=[0,1,2].map(z=>mitt(ref.map(q=>q[z])));let hit=0;
 for(let t=e;t<MM*11&&!hit;t++){const andel=k=>S.reduce((n,s,i)=>{const q=c(s,t+k),r=ref[i];return n+(Math.hypot(q[0]-r[0],q[1]-r[1],q[2]-r[2])>34&&Math.hypot(q[0]-all[0],q[1]-all[1],q[2]-all[2])>34)},0)/S.length;if(andel(0)>.5&&andel(3)>.5&&andel(6)>.45)hit=t}
 // Övergången sitter där färgen ändras snabbast.
 if(hit){let sv=0,sg=0,topp=0;const g=[];for(let t=Math.max(2,hit-7);t<=hit+7;t++){const v=mitt(S.map(s=>{const a=c(s,t-1),e=c(s,t+1);return Math.hypot(a[0]-e[0],a[1]-e[1],a[2]-e[2])}));g.push([t+.5,v]);topp=Math.max(topp,v)}for(const[t,v]of g)if(v>topp*.5){sv+=t*v;sg+=v}if(sg)hit=sv/sg}ut[sida]=hit}
 const hittade=Object.values(ut).filter(Boolean);return{v:ut.v||MM*3,h:w-(ut.h||MM*3),u:ut.u||MM*3,n:h-(ut.n||MM*3),sakra:hittade.length}};
const matt=(r,w,h)=>{const del=(a,c)=>a+c>0?a/(a+c)*100:50,x=del(r.v,w-r.h),y=del(r.u,h-r.n);return{x,y,varst:Math.max(x,100-x,y,100-y),mm:{v:r.v/MM,h:(w-r.h)/MM,u:r.u/MM,n:(h-r.n)/MM}}};
const dom=(m,bak)=>GRANS.map(([namn,f,b])=>{const g=bak?b:f;return{namn,grans:g,lage:m.varst<=g-NARA?'ja':m.varst<=g+NARA?'nara':'nej'}});

// ---- Skärmen ----
const CSS=`.cent{max-width:560px;margin:0 auto;color:#fff;text-align:left}.cent p{margin:0 0 12px;font-size:16px;line-height:1.5}.cent .cdov{color:#bdb8aa;font-size:15px}.cent h3{margin:18px 0 8px;font:400 24px/1.2 Anton,"Arial Narrow",sans-serif;color:#fff}
.cent .cpro{display:inline-block;margin:0 0 12px;padding:5px 10px;border-radius:8px;background:#ffd500;color:#000;font-weight:700;font-size:14px}.cent .crad{display:flex;flex-wrap:wrap;gap:10px;margin:14px 0}.cent .crad>*{flex:1 1 150px}
.cent .cknapp{display:flex;align-items:center;justify-content:center;min-height:54px;padding:0 18px;border:2px solid #fff;border-radius:14px;background:none;color:#fff;font:700 17px/1.15 Roboto,system-ui,sans-serif;text-align:center;cursor:pointer;position:relative}.cent .cknapp.cgul{background:#ffd500;border-color:#ffd500;color:#000}.cent .cknapp input{position:absolute;inset:0;opacity:0;width:100%;cursor:pointer;font-size:0}.cent .cknapp:focus-within,.cent .cknapp:focus-visible{outline:3px solid #ffd500;outline-offset:3px}
.cent canvas{display:block;width:100%;border-radius:12px;background:#1b1a17;touch-action:none;cursor:grab}.cent .csida{display:flex;gap:8px;margin:0 0 14px}.cent .csida button{flex:1;padding:0;text-align:center;min-height:48px;border:2px solid #57533f;border-radius:12px;background:none;color:#fff;font:700 16px/1 Roboto,system-ui,sans-serif;cursor:pointer}.cent .csida button[aria-pressed=true]{background:#ffd500;border-color:#ffd500;color:#000}
.cent .csiffror{display:grid;grid-template-columns:1fr 1fr;gap:10px;margin:14px 0}.cent .csiffror div{padding:12px 14px;border-radius:14px;background:#000;border:2px solid #3a3832}.cent .csiffror b{display:block;font:400 38px/1.15 Anton,"Arial Narrow",sans-serif;color:#ffd500;white-space:nowrap}.cent .csiffror span{font-size:15px;color:#bdb8aa}
.cent ul{list-style:none;margin:0 0 14px;padding:0}.cent li{display:flex;justify-content:space-between;gap:12px;padding:13px 0;border-bottom:1px solid #3a3832;font-size:17px;line-height:1.3}.cent li small{display:block;font-size:14px;color:#bdb8aa}.cent li b{flex:none;text-align:right}.cent li.ja b{color:#7ddc6a}.cent li.nara b{color:#ffd500}.cent li.nej b{color:#ff8a80}`;
let o={},steg='start',bild=null,bildd=null,horn=null,rak=null,r=null,bak=false,hittad=false;
const las=async f=>{if(!f)return;steg='laser';rita();try{let b;try{b=await createImageBitmap(f,{imageOrientation:'from-image'})}catch{b=await new Promise((k,n)=>{const i=new Image();i.onload=()=>k(i);i.onerror=n;i.src=URL.createObjectURL(f)})}
  const w=b.width||b.naturalWidth,h=b.height||b.naturalHeight,s=Math.min(1,2000/Math.max(w,h));bild=document.createElement('canvas');bild.width=Math.round(w*s);bild.height=Math.round(h*s);const c=bild.getContext('2d',{willReadFrequently:true});c.drawImage(b,0,0,bild.width,bild.height);bildd=c.getImageData(0,0,bild.width,bild.height);
  horn=hitta(bildd);hittad=!!horn;if(!horn){const W=bild.width,H=bild.height,k=Math.min(W*.8/63,H*.8/88),x=63*k/2,y=88*k/2;horn=[[W/2-x,H/2-y],[W/2+x,H/2-y],[W/2+x,H/2+y],[W/2-x,H/2+y]]}steg='horn'}catch{steg='fel'}rita()};
const valj=(far,text,kamera,gul)=>{const l=el('label',text,far,'cknapp'+(gul?' cgul':'')),i=el('input','',l);i.type='file';i.accept='image/*';if(kamera)i.capture='environment';i.onchange=()=>las(i.files[0]);return l};
const knappar=far=>{const d=el('div','',far,'crad'),tel=matchMedia('(pointer:coarse)').matches;if(tel)valj(d,'Ta bild',true,true);valj(d,'Välj bild',false,!tel)};
// En yta att dra i. punkter() ger det som går att flytta och flytta(i,x,y) flyttar. Förstoringen visar exakt var man är.
const yta=(far,kalla,mala,traff,flytta)=>{const c=el('canvas','',far),W=kalla.width,H=kalla.height,bredd=Math.min(560,far.clientWidth||360),tat=Math.min(3,devicePixelRatio||1),kant=18;c.width=bredd*tat;const skala=(bredd-kant*2)/W;c.height=(H*skala+kant*2)*tat;const g=c.getContext('2d');let tag=null;
 const P=(x,y)=>[x*skala+kant,y*skala+kant],rit=()=>{g.setTransform(tat,0,0,tat,0,0);g.clearRect(0,0,bredd,c.height/tat);g.drawImage(kalla,kant,kant,W*skala,H*skala);mala(g,P,tag&&tag.i);
  if(tag){const[x,y]=tag.p,R=62,z=3.2,[sx,sy]=P(x,y),vx=sx<bredd/2?bredd-R-10:R+10,vy=R+10;g.save();g.beginPath();g.arc(vx,vy,R,0,7);g.fillStyle='#000';g.fill();g.clip();g.translate(vx-sx*z,vy-sy*z);g.scale(z,z);g.imageSmoothingEnabled=false;g.drawImage(kalla,kant,kant,W*skala,H*skala);mala(g,P,tag.i,1/z);g.restore();g.beginPath();g.arc(vx,vy,R,0,7);g.lineWidth=4;g.strokeStyle='#fff';g.stroke()}};
 const var_=e=>{const b=c.getBoundingClientRect(),f=bredd/b.width;return[((e.clientX-b.left)*f-kant)/skala,((e.clientY-b.top)*f-kant)/skala]};
 c.onpointerdown=e=>{const[x,y]=var_(e),t=traff(x,y,44/skala);if(!t)return;e.preventDefault();c.setPointerCapture(e.pointerId);tag={i:t.i,p:t.p,dx:t.p[0]-x,dy:t.p[1]-y,fx:x,fy:y};rit()};
 // Långsamma drag flyttar mindre än fingret, så att det går att träffa på en tiondels millimeter.
 c.onpointermove=e=>{if(!tag)return;const[x,y]=var_(e),mx=x-tag.fx,my=y-tag.fy,f=Math.min(1,.35+Math.hypot(mx,my)*skala/9);tag.fx=x;tag.fy=y;tag.p=flytta(tag.i,tag.p[0]+mx*f,tag.p[1]+my*f);rit();c.dispatchEvent(new Event('andrad'))};
 c.onpointerup=c.onpointercancel=()=>{if(tag){tag=null;rit()}};rit();c.rita=rit;return c};
const str=(a)=>{const x=Math.round(a);return x+'/'+(100-x)};
function rita(){const rot=o.rot&&o.rot();if(!rot)return;if(!document.getElementById('centcss')){const s=el('style',CSS,document.head);s.id='centcss'}rot.textContent='';const d=el('div','',rot,'cent');
 if(steg==='laser'){el('p','Letar upp kortet.',d);return}
 if(steg==='start'||steg==='fel'){el('span','Pro, gratis under testet',d,'cpro');el('p','Fota kortet, så mäter Packtown hur jämn ramen är runt om. Bra att veta innan du betalar för att gradera det.',d);if(steg==='fel')el('p','Bilden gick inte att läsa. Prova en annan.',d).style.color='#ff8a80';knappar(d);
  el('h3','Så blir det rätt',d);const u=el('ul','',d);for(const t of['Ta kortet ur plasten och lägg det på något mörkt och enfärgat.','Håll mobilen rakt ovanför, så att hela kortet syns.','Undvik blixt och blänk.'])el('li',t,u);el('p','Kort utan ram, som full art, går inte att mäta så här. Bilden stannar hos dig och skickas inte till Packtown.',d,'cdov');return}
 if(steg==='horn'){el('h3','Stämmer kanterna?',d);el('p',hittad?'Linjerna ska följa kortets ytterkanter. Dra i hörnen om något är fel.':'Packtown hittade inte kortet själv. Dra hörnen så att linjerna följer kortets ytterkanter.',d);
  yta(d,bild,(g,P,i,t=1)=>{g.lineWidth=2.5*t;g.strokeStyle='#ffd500';g.beginPath();horn.forEach((q,n)=>{const[x,y]=P(...q);n?g.lineTo(x,y):g.moveTo(x,y)});g.closePath();g.stroke();if(t===1)horn.forEach((q,n)=>{const[x,y]=P(...q);g.beginPath();g.arc(x,y,n===i?9:13,0,7);g.fillStyle=n===i?'rgba(255,213,0,.25)':'rgba(0,0,0,.45)';g.fill();g.lineWidth=3;g.strokeStyle='#ffd500';g.stroke()})},
   (x,y,nara)=>{let b=null,a=nara*1.6;horn.forEach((q,n)=>{const l=Math.hypot(q[0]-x,q[1]-y);if(l<a){a=l;b={i:n,p:q}}});return b},(i,x,y)=>horn[i]=[Math.min(bild.width,Math.max(0,x)),Math.min(bild.height,Math.max(0,y))]);
  const k=el('div','',d,'crad'),om=el('button','Ta om bilden',k,'cknapp'),n=el('button','Det stämmer',k,'cknapp cgul');om.onclick=()=>{steg='start';rita()};n.onclick=()=>{const x=rata(bildd,horn);if(!x)return;rak=document.createElement('canvas');rak.width=x.width;rak.height=x.height;rak.getContext('2d').putImageData(x,0,0);r=ram(x);steg='ram';rita();o.upp&&o.upp()};return}
 // Resultatet och linjerna ligger på samma skärm, så att siffrorna ändras medan man drar.
 const s=el('div','',d,'csida');for(const[t,b]of[['Framsida',false],['Baksida',true]]){const q=el('button',t,s);q.type='button';q.setAttribute('aria-pressed',bak===b);q.onclick=()=>{if(bak!==b){bak=b;rita()}}}
 const tal=el('div','',d,'csiffror'),A=el('div','',tal),B=el('div','',tal),ax=el('b','',A),am=el('span','',A),bx=el('b','',B),bm=el('span','',B),lista=el('ul','',d);
 const siffror=()=>{const m=matt(r,rak.width,rak.height),mm=x=>x.toFixed(1).replace('.',',');ax.textContent=str(m.x);am.textContent=`Vänster ${mm(m.mm.v)}, höger ${mm(m.mm.h)} mm`;bx.textContent=str(m.y);bm.textContent=`Uppe ${mm(m.mm.u)}, nere ${mm(m.mm.n)} mm`;
  lista.textContent='';for(const x of dom(m,bak)){const l=el('li','',lista,x.lage),t=el('span',x.namn,l);el('small',`Högst ${x.grans}/${100-x.grans} ${bak?'bak':'fram'}`,t);el('b',{ja:'Klarar gränsen',nara:'Nära gränsen',nej:'Utanför gränsen'}[x.lage],l)}};siffror();
 el('h3','Ligger linjerna på ramens insida?',d);el('p',r.sakra<4?'Packtown var osäker på ramen. Dra linjerna dit ramen slutar och bilden börjar.':'Dra i en linje om den ligger fel. Siffrorna ändras direkt.',d);
 const c=yta(d,rak,(g,P,i,t=1)=>{const[x0,y0]=P(0,0),[x1,y1]=P(rak.width,rak.height);for(const n of'vhun'){const lod=n==='v'||n==='h',[x,y]=P(lod?r[n]:0,lod?0:r[n]);g.beginPath();lod?(g.moveTo(x,y0-12),g.lineTo(x,y1+12)):(g.moveTo(x0-12,y),g.lineTo(x1+12,y));g.lineWidth=4.5*t;g.strokeStyle='rgba(0,0,0,.6)';g.stroke();g.lineWidth=(n===i?2.5:2)*t;g.strokeStyle=n===i?'#fff':'#ffd500';g.stroke()}},
  (x,y,nara)=>{let b=null,a=nara;for(const n of'vhun'){const lod=n==='v'||n==='h',l=Math.abs((lod?x:y)-r[n]);if(l<a){a=l;b={i:n,p:lod?[r[n],y]:[x,r[n]]}}}return b},
  (i,x,y)=>{const W=rak.width,H=rak.height,k=(a,b,c)=>Math.min(c,Math.max(b,a));if(i==='v')r.v=k(x,0,W*.45);if(i==='h')r.h=k(x,W*.55,W);if(i==='u')r.u=k(y,0,H*.45);if(i==='n')r.n=k(y,H*.55,H);return i==='v'||i==='h'?[r[i],k(y,0,H)]:[k(x,0,W),r[i]]});
 c.addEventListener('andrad',siffror);
 el('p','Det här är bara centreringen. Hörn, kanter och yta avgör också betyget, och de syns inte säkert på en bild. Räkna med att måttet kan slå fel med någon enhet.',d,'cdov').style.marginTop='14px';
 const k=el('div','',d,'crad'),h=el('button','Ändra hörnen',k,'cknapp'),ny=el('button','Mät ett till',k,'cknapp cgul');h.onclick=()=>{steg='horn';rita();o.upp&&o.upp()};ny.onclick=()=>{steg='start';bak=false;rita();o.upp&&o.upp()}}
return{starta(v){o=v;rita()},rita,bakat(){if(steg==='ram')steg='horn';else if(steg!=='start')steg='start';else return false;rita();return true},prov:{hitta,rata,ram,matt,dom,las,GRANS}}})();
