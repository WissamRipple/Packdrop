// Temadagarna. Rätt dag tänds av sig själv varje år och släcks vid midnatt, både på hemsidan och i appen. Inget behöver göras för hand.
// Prova en dag: packtown.se/?dag=2027-02-09
(()=>{
const url=performance.getEntriesByType?.('navigation')[0]?.name||location.href,PROV=(url.match(/[?&]dag=(\d{4}-\d\d-\d\d)/)||[])[1];
const nu=()=>PROV?Date.parse(PROV+'T12:00:00+01:00'):Date.now();
const sthlm=()=>{const d=Object.fromEntries(new Intl.DateTimeFormat('en-GB',{timeZone:'Europe/Stockholm',year:'numeric',month:'2-digit',day:'2-digit',hour:'2-digit',hourCycle:'h23'}).formatToParts(nu()).map(p=>[p.type,p.value]));return{ar:+d.year,md:d.month+'-'+d.day,tim:+d.hour}};
// Rörliga dagar: påskdagen enligt den gregorianska regeln, fettisdagen 47 dagar före och midsommarafton fredagen 19 till 25 juni.
const pask=y=>{const a=y%19,b=y/100|0,c=y%100,d=b>>2,e=b%4,f=(b+8)/25|0,g=(b-f+1)/3|0,h=(19*a+b-d-g+15)%30,i=c>>2,k=c%4,l=(32+2*e+2*i-h-k)%7,m=(a+11*h+22*l)/451|0,n=h+l-7*m+114;return Date.UTC(y,(n/31|0)-1,n%31+1)};
const md=t=>new Date(t).toISOString().slice(5,10),fran=(y,n)=>md(pask(y)+n*864e5),midsommar=y=>{for(let d=19;d<26;d++)if(new Date(Date.UTC(y,5,d)).getUTCDay()===5)return'06-'+d};

// ---- Teckningarna, 100 × 100 ----
const S='stroke="#000" stroke-width="3.400" stroke-linejoin="round" stroke-linecap="round"',prick=(l,r,f,x='')=>l.map(([a,b])=>`<circle cx="${a}" cy="${b}" r="${r}" fill="${f}" ${x}/>`).join(''),strossel=(l,f)=>`<path d="${l.map(([x,y,a,b])=>`M${x} ${y}l${a} ${b}`).join('')}" fill="none" stroke="${f}" stroke-width="3.400" stroke-linecap="round"/>`;
const RIT={
 pizzabit:`<path d="M10 26Q50 4 90 26L52 95Q50 98 48 95z" fill="#ffd34d" ${S}/><path d="M10 26Q50 4 90 26L85 36Q50 17 15 36z" fill="#d98a3a" ${S}/>${prick([[38,42],[62,46],[49,68]],8,'#e3170a',S)}<path d="M52 32l7 4M34 56l6 3M57 60l6-3" fill="none" stroke="#2f8f3a" stroke-width="4" stroke-linecap="round"/>`,
 pizza:`<circle cx="50" cy="50" r="44" fill="#d98a3a" ${S}/><circle cx="50" cy="50" r="35.500" fill="#ffd34d" stroke="#e3170a" stroke-width="4"/>${prick([[38,34],[63,37],[70,60],[48,70],[30,55],[51,52]],6.500,'#e3170a',S)}<path d="M50 6v88M12 28l76 44M12 72l76-44" stroke="#000" stroke-width="2" opacity=".35"/>`,
 semla:`<path d="M13 58Q10 90 50 91 90 90 87 58z" fill="#c9762b" ${S}/><path d="M9 56q-3-13 10-14 4-10 15-6 8-9 17-2 10-6 17 3 13-3 14 8 10 2 8 12-8 9-17 3-7 8-16 2-8 7-16 0-9 6-16-1-11 5-16-5z" fill="#fff" ${S}/><path d="M22 38Q24 9 50 9T78 38Q64 45 50 41 36 45 22 38z" fill="#d98a3a" ${S}/><path d="M33 24l2 3M46 17l3 2M59 22l2 3M40 31l3 1M66 31l2 2M53 30l2 2" stroke="#fff" stroke-width="4" stroke-linecap="round"/>`,
 mazarin:`<path d="M10 44L24 84Q50 94 76 84L90 44z" fill="#d98a3a" ${S}/><path d="M24 52l7 31M40 55l4 33M60 55l-4 33M76 52l-7 31" stroke="#000" stroke-width="2" opacity=".45"/><ellipse cx="50" cy="42" rx="41" ry="17" fill="#eab465" ${S}/><ellipse cx="50" cy="40" rx="31" ry="11" fill="#fff" ${S}/>`,
 hjarta:`<path d="M50 90C12 62 6 44 10 30 16 10 40 10 50 28 60 10 84 10 90 30 94 44 88 62 50 90z" fill="#e3170a" ${S}/><path d="M22 34q3-10 12-11" fill="none" stroke="#fff" stroke-width="5" stroke-linecap="round"/>`,
 pase:`<path d="M20 10l6-5 6 5 6-5 6 5 6-5 6 5 6-5 6 5 6-5 6 5Q83 50 80 90l-6 5-6-5-6 5-6-5-6 5-6-5-6 5-6-5-6 5-6-5Q17 50 20 10z" fill="#ffd500" ${S}/><path d="M19 22h62M20 78h60" stroke="#000" stroke-width="2.600"/><path d="M50 30l6 14 14 6-14 6-6 14-6-14-14-6 14-6z" fill="#e3170a" ${S}/>`,
 vaffla:(()=>{const h=(x,y,v)=>`<path transform="rotate(${v} 50 50)" d="M50 50C34 42 30 26 36 17 41 9 48 12 50 19 52 12 59 9 64 17 70 26 66 42 50 50z" fill="#e6a23c" ${S}/><path transform="rotate(${v} 50 50)" d="M43 17v18M50 21v25M57 17v18M36 25h28M39 34h22" stroke="#9a5a16" stroke-width="2.400" stroke-linecap="round"/>`;return[0,72,144,216,288].map(v=>h(0,0,v)).join('')+`<circle cx="50" cy="50" r="12" fill="#fff" ${S}/><circle cx="50" cy="49" r="5.500" fill="#e3170a"/>`})(),
 agg:`<path d="M50 6C74 6 86 40 86 60 86 82 70 94 50 94S14 82 14 60C14 40 26 6 50 6z" fill="#ffd500" ${S}/><path d="M17 46l11-9 11 9 11-9 11 9 11-9 11 9" fill="none" stroke="#e3170a" stroke-width="6" stroke-linejoin="round"/><path d="M15 64h70" stroke="#000" stroke-width="5"/>${prick([[30,78],[50,80],[70,78]],4.500,'#fff')}${prick([[50,22]],5,'#fff')}`,
 chokladboll:`<circle cx="50" cy="52" r="40" fill="#5a3219" ${S}/><path d="M28 34q7-11 18-12" fill="none" stroke="#8a5430" stroke-width="5" stroke-linecap="round"/>${strossel([[30,50,5,4],[44,38,5,-3],[60,32,4,4],[72,46,-3,5],[52,54,5,3],[36,68,5,-3],[56,72,5,3],[72,64,-4,4],[22,60,3,4],[46,84,5,-1],[64,54,4,-3]],'#fff')}`,
 burgare:`<path d="M12 44Q12 12 50 12T88 44z" fill="#d98a3a" ${S}/><path d="M32 28l4 2M48 21l4 1M64 28l4-2M44 34l4 1M58 36l3-1" stroke="#fff4d6" stroke-width="4" stroke-linecap="round"/><path d="M8 48q7-7 14 0t14 0 14 0 14 0 14 0 14 0v8H8z" fill="#58b043" ${S}/><path d="M10 56h80l-12 12-9-9-14 11-12-11z" fill="#ffd500" ${S}/><rect x="10" y="60" width="80" height="13" rx="6" fill="#5a3219" ${S}/><path d="M12 76h76v4q0 10-12 10H24q-12 0-12-10z" fill="#d98a3a" ${S}/>`,
 tarta:`<path d="M6 46L60 24Q92 30 94 46v32H6z" fill="#fff" ${S}/><path d="M6 60h88" stroke="#e3170a" stroke-width="6"/><path d="M6 46h88" stroke="#000" stroke-width="2.400"/><path d="M6 76h88v6H6z" fill="#d98a3a" ${S}/><path d="M58 37C43 29 44 14 50 11 56 7 66 7 71 12 77 18 72 32 58 37z" fill="#e3170a" ${S}/><path d="M50 11q6 5 10 1 5 4 11 0-5-8-11-7-6-1-10 6z" fill="#2f8f3a" ${S}/>`,
 jordgubbe:`<path d="M50 94C22 80 8 52 14 36 20 22 38 22 50 26 62 22 80 22 86 36 92 52 78 80 50 94z" fill="#e3170a" ${S}/>${strossel([[30,42,1,4],[48,40,1,4],[67,42,1,4],[38,56,1,4],[58,56,1,4],[48,72,1,4],[26,56,1,3],[74,56,-1,3]],'#ffd500')}<path d="M50 28Q34 36 22 26 34 24 36 14 46 18 50 6 54 18 64 14 66 24 78 26 66 36 50 28z" fill="#2f8f3a" ${S}/>`,
 korv:`<g transform="rotate(-32 50 50)"><rect x="8" y="34" width="84" height="38" rx="19" fill="#e6a85a" ${S}/><rect x="1" y="38" width="98" height="20" rx="10" fill="#c8432b" ${S}/><path d="M12 48q6-8 12 0t12 0 12 0 12 0 12 0 12 0" fill="none" stroke="#ffd500" stroke-width="5" stroke-linecap="round"/></g>`,
 kanelbulle:`<circle cx="50" cy="50" r="42" fill="#d98a3a" ${S}/><path d="M50 52q-7-1-5-8 4-8 13-4 11 6 6 18-7 13-22 9Q23 60 29 41 37 22 57 25q23 5 22 28-2 15-13 24" fill="none" stroke="#7a3f12" stroke-width="5.500" stroke-linecap="round"/>${[[30,26],[46,14],[68,22],[82,40],[62,48],[36,52],[20,58],[48,74],[74,72],[34,82]].map(([x,y])=>`<rect x="${x-3}" y="${y-3}" width="6" height="6" rx="1.400" fill="#fff" stroke="#000" stroke-width="1.400"/>`).join('')}`,
 apple:`<path d="M50 30C38 18 12 24 12 52 12 78 32 94 42 94 47 94 48 91 50 91S53 94 58 94C68 94 88 78 88 52 88 24 62 18 50 30z" fill="#e3170a" ${S}/><path d="M50 32Q48 18 54 8" fill="none" ${S}/><path d="M55 20Q60 6 78 8 76 24 55 20z" fill="#2f8f3a" ${S}/><path d="M22 50q1-14 12-16" fill="none" stroke="#fff" stroke-width="5" stroke-linecap="round"/>`,
 pumpa:`<path d="M46 26Q44 12 54 6l6 5Q54 16 56 26z" fill="#2f8f3a" ${S}/><path d="M50 26C30 18 8 28 8 58S30 94 50 90C70 94 92 88 92 58S70 18 50 26z" fill="#ff8a1f" ${S}/><path d="M36 26Q24 56 36 90M64 26Q76 56 64 90" fill="none" stroke="#b35400" stroke-width="2.800"/><path d="M26 52l9-13 9 13zM56 52l9-13 9 13zM22 64l9 5 8-4 7 6 8 0 7-6 8 4 9-5Q72 84 50 84T22 64z" fill="#000"/>`,
 kladdkaka:`<path d="M6 50L62 26Q92 32 94 50v28H6z" fill="#4a2613" ${S}/><path d="M6 50L62 26Q92 32 94 50z" fill="#6b3a1d" ${S}/><path d="M34 46q-4-12 8-13 3-10 13-6 11-4 13 6 11 2 6 13z" fill="#fff" ${S}/><path d="M16 62q8 5 16 0t16 1 16-1 18 1" fill="none" stroke="#1f0e05" stroke-width="4" stroke-linecap="round"/>`,
 pepparkaka:`<path d="M50 5C62 5 69 13 69 23 69 29 66 33 63 36L84 34Q94 35 94 43T84 52L66 53 76 80Q78 91 69 94 61 96 57 87L50 72 43 87Q39 96 31 94 22 91 24 80L34 53 16 52Q6 51 6 43T16 34L37 36C34 33 31 29 31 23 31 13 38 5 50 5z" fill="#b5692c" ${S}/>${prick([[43,21],[57,21]],2.800,'#000')}<path d="M42 28q8 7 16 0" fill="none" stroke="#fff" stroke-width="3.200" stroke-linecap="round"/>${prick([[50,44],[50,56]],3.800,'#e3170a')}<path d="M12 39l4 4-4 4M88 39l-4 4 4 4M28 84l5-3 4 4M72 84l-5-3-4 4" fill="none" stroke="#fff" stroke-width="3.200" stroke-linecap="round" stroke-linejoin="round"/>`,
 lussekatt:`<path d="M62 24C62 12 42 8 32 18 20 30 30 46 46 44 62 42 66 54 54 58 38 62 34 78 46 88 60 96 78 86 74 70" fill="none" stroke="#000" stroke-width="25" stroke-linecap="round"/><path d="M62 24C62 12 42 8 32 18 20 30 30 46 46 44 62 42 66 54 54 58 38 62 34 78 46 88 60 96 78 86 74 70" fill="none" stroke="#ffc12e" stroke-width="18" stroke-linecap="round"/>${prick([[47,27],[58,74]],5,'#3a1a10')}`,
 klapp:`<rect x="12" y="40" width="76" height="52" rx="4" fill="#e3170a" ${S}/><rect x="7" y="26" width="86" height="18" rx="4" fill="#e3170a" ${S}/><path d="M43 26h14v66H43z" fill="#ffd500" ${S}/><path d="M50 26C34 26 22 20 27 11 33 3 46 10 50 26 54 10 67 3 73 11 78 20 66 26 50 26z" fill="#ffd500" ${S}/>`};

// ---- Schemat: dag, rubrik, text, teckningar, bakgrund, rubrikens färg, textens färg, och vad Bosse säger ----
const DAGAR=y=>({
 '01-01':['Pizzans dag!','Gott nytt år från Packtown. Idag är det pizza som gäller.',['pizzabit','pizza'],'#e3170a','#ffd500','#fff','Gott nytt år! Jag tar en kebabpizza. Och ett pack.'],
 '01-10':['Mazarinens dag!','Kaffe, mazarin och ett pack. Bättre fika finns inte.',['mazarin'],'#f4efe0','#000','#3a2a12','En mazarin till mig, tack.'],
 [fran(y,-47)]:['Fettisdagen!','Idag är det semla som gäller. Grädde på fingrarna? Tvätta dem före korten.',['semla'],'#ffd500','#000','#000','Jag har ätit fyra semlor. Säg inget.'],
 '02-14':['Alla hjärtans dag!','Ge bort ett pack i stället för rosor.',['hjarta','pase'],'#e3170a','#fff','#fff','Jag gillar dig. Nästan lika mycket som foil.'],
 '02-27':['Pokémondagen!','De första spelen släpptes den 27 februari 1996.',['pase'],'#000','#ffd500','#fff','Det här är vår dag. Öppna något fint.'],
 '03-25':['Våffeldagen!','Sylt och grädde på våfflan. Inte på korten.',['vaffla'],'#ffd500','#000','#000','Hjärtan av våffla är det bästa som finns.'],
 [fran(y,-1)]:['Glad påsk!','Hoppas ägget är fullt av packs.',['agg','pase'],'#1d5f2a','#ffd500','#fff','Jag gömde ett pack. Nu minns jag inte var.'],
 [fran(y,0)]:['Glad påsk!','Hoppas ägget är fullt av packs.',['agg','pase'],'#1d5f2a','#ffd500','#fff','Jag gömde ett pack. Nu minns jag inte var.'],
 '05-11':['Chokladbollens dag!','Rund, kladdig och klar på tio minuter.',['chokladboll'],'#f4efe0','#000','#3a2a12','Pärlsocker eller kokos? Pärlsocker.'],
 '05-28':['Burgardagen!','Ät först. Öppna packs sedan.',['burgare'],'#e3170a','#ffd500','#fff','Dubbel ost till mig.'],
 '06-06':['Sveriges nationaldag!','Jordgubbstårta och svenska butiker. Bättre blir det inte.',['tarta','jordgubbe'],'#0a5aa6','#ffd500','#fff','Tårtbit först. Packs sen.'],
 [midsommar(y)]:['Glad midsommar!','Jordgubbar, grädde och kanske ett pack i gräset.',['jordgubbe'],'#1d5f2a','#ffd500','#fff','Jag dansar som en groda. Fråga inte.'],
 '07-23':['Varmkorvens dag!','Senap, ketchup eller båda?',['korv'],'#ffd500','#000','#000','En med allt, tack.'],
 '09-25':['Äpplets dag!','Ett äpple om dagen. Ett pack i veckan.',['apple'],'#1d5f2a','#ffd500','#fff','Äppelpaj räknas också.'],
 '10-04':['Kanelbullens dag!','Koka kaffe, ta en bulle och se vad som fyllts på.',['kanelbulle'],'#ffd500','#000','#000','Pärlsocker i hela ansiktet. Värt det.'],
 '10-31':['Halloween!','Bus, godis eller ett pack?',['pumpa'],'#1a0d22','#ff8a1f','#fff','Bu! Nej, det är bara jag.'],
 '11-07':['Kladdkakans dag!','Kladdig i mitten, precis som den ska vara.',['kladdkaka'],'#f4efe0','#000','#3a2a12','En bit till. Den är liten.'],
 '12-09':['Pepparkakans dag!','Lägg en i handen och önska dig en träff.',['pepparkaka'],'#e3170a','#fff','#fff','Den gick i tre bitar. Önskan gäller.'],
 '12-13':['Glad Lucia!','Lussekatter, kaffe och lite ljus i mörkret.',['lussekatt'],'#14102a','#ffd500','#fff','Jag är stjärngosse idag.'],
 '12-24':['God jul!','Hoppas det ligger ett pack under granen.',['klapp','pase'],'#1d5f2a','#ffd500','#fff','God jul! Den platta klappen är nog kort.'],
 '12-25':['God jul!','Hoppas det låg ett pack under granen.',['klapp','pase'],'#1d5f2a','#ffd500','#fff','Juldagen är till för att sortera.']});
const idag=()=>{const t=sthlm();if(t.md==='12-31'||t.md==='01-01'&&t.tim<6)return{nyckel:'nyar',ar:t.md==='12-31'?t.ar+1:t.ar};const d=DAGAR(t.ar)[t.md];return d&&{nyckel:t.ar+'-'+t.md,d}};
window.DAGAR={RIT,DAGAR};

const drops=document.getElementById('f-drops'),lage=document.getElementById('lage'),start=document.getElementById('senast');
if(!drops&&!(lage&&start&&location.pathname==='/'))return;
const lugn=matchMedia('(prefers-reduced-motion:reduce)').matches,FARG=['#ffd500','#ffd500','#fff','#fff2a8','#ff3b2e'];
const el=(t,x,f,k)=>{const e=document.createElement(t);if(x)e.textContent=x;if(k)e.className=k;f&&f.append(e);return e},svg=n=>`<svg viewBox="0 0 100 100" xmlns="http://www.w3.org/2000/svg">${RIT[n]}</svg>`;
const CSS=`#temadag{position:relative;display:grid;align-content:center;width:100%;min-height:136px;margin:14px 0 18px;padding:24px 64px;border:0;border-radius:20px;overflow:hidden;text-align:center;cursor:pointer;-webkit-tap-highlight-color:transparent;box-sizing:border-box}
#temadag canvas{position:absolute;inset:0;width:100%;height:100%}#temadag b,#temadag span{position:relative;display:block}#temadag b{font:400 clamp(30px,8.400vw,60px)/1.12 Anton,"Arial Narrow",sans-serif;text-wrap:balance}#temadag span{margin-top:7px;font:600 16px/1.4 Roboto,system-ui,sans-serif;text-wrap:balance;font-variant-numeric:tabular-nums}
#temadag i{position:absolute;width:84px;height:84px;animation:tdgung 3.400s ease-in-out infinite alternate}#temadag i svg{display:block;width:100%;height:100%;transform:rotate(var(--v))}@keyframes tdgung{from{transform:translateY(-3px) rotate(-5deg)}to{transform:translateY(4px) rotate(6deg)}}
#temadag i:nth-of-type(1){left:-26px;top:-18px}#temadag i:nth-of-type(2){right:-24px;bottom:-20px;animation-delay:-1.100s}#temadag i:nth-of-type(3){left:-18px;bottom:-24px;width:70px;height:70px;animation-delay:-2s}#temadag i:nth-of-type(4){right:-20px;top:-22px;width:70px;height:70px;animation-delay:-2.700s}#temadag i:nth-of-type(n+5){display:none}
@media(min-width:700px){#temadag{padding:30px 250px}#temadag i{width:118px!important;height:118px!important}#temadag i:nth-of-type(1){left:-14px}#temadag i:nth-of-type(2){right:-14px}#temadag i:nth-of-type(3){left:96px;bottom:-34px}#temadag i:nth-of-type(4){right:96px;top:-34px}#temadag i:nth-of-type(5){display:block;left:178px;top:-44px;width:92px!important;height:92px!important}#temadag i:nth-of-type(6){display:block;right:178px;bottom:-40px;width:92px!important;height:92px!important}}
.nattdag{background:linear-gradient(#05060f,#14102a 70%,#2a1a10)!important;color:#fff}.nattdag b{color:#ffd500;text-shadow:0 2px 14px #000}.nattdag span{text-shadow:0 1px 6px #000,0 0 3px #000}
#temaregn{position:fixed;inset:0;width:100%;height:100%;z-index:60;pointer-events:none}.soker #temadag{display:none}@media(prefers-reduced-motion:reduce){#temadag i{animation:none}}`;

// ---- Regnet: teckningarna faller, studsar en gång och rullar ut ----
let regnduk=null,slappregn=null;
const regn=namn=>{let R=[],gar=0,forr=0,x,W,H;const bilder=namn.map(n=>{const i=new Image();i.src='data:image/svg+xml,'+encodeURIComponent(svg(n).replace('<svg ','<svg width="200" height="200" '));return i});
 const steg=t=>{const d=Math.min((t-forr)/1000,.04)||.016;forr=t;x.clearRect(0,0,W,H);for(let i=R.length;i--;){const r=R[i];if(r.vanta>0){r.vanta-=d;continue}r.vy+=1500*d;r.y+=r.vy*d;r.x+=r.vx*d;r.v+=r.vr*d;const golv=H-r.s*.32;if(r.y>golv&&r.vy>0){if(r.studs++<1){r.y=golv;r.vy*=-.42;r.vx*=1.5;r.vr*=1.4}else if(r.y>H+r.s){R.splice(i,1);continue}}
   if(r.i.complete&&r.i.naturalWidth){x.save();x.translate(r.x,r.y);x.rotate(r.v);x.drawImage(r.i,-r.s/2,-r.s/2,r.s,r.s);x.restore()}}
  if(R.length)gar=requestAnimationFrame(steg);else{gar=0;regnduk?.remove();regnduk=null}};
 return(antal,tid)=>{if(lugn||document.hidden||R.length>90)return;if(!regnduk){regnduk=el('canvas','',document.body);regnduk.id='temaregn';regnduk.setAttribute('aria-hidden','true')}const k=Math.min(devicePixelRatio||1,2);W=innerWidth;H=innerHeight;regnduk.width=W*k;regnduk.height=H*k;x=regnduk.getContext('2d');x.setTransform(k,0,0,k,0,0);
  const bas=Math.min(92,Math.max(56,W*.17));for(let i=0;i<antal;i++){const s=bas*(.7+Math.random()*.7);R.push({i:bilder[Math.random()*bilder.length|0],s,x:Math.random()*W,y:-s,vx:(Math.random()-.5)*90,vy:80+Math.random()*220,v:Math.random()*6,vr:(Math.random()-.5)*5,studs:0,vanta:Math.random()*tid})}if(!gar){forr=performance.now();gar=requestAnimationFrame(steg)}}};

// ---- Nyårsafton: raketer och nedräkning ----
const himmel=c=>{const x=c.getContext('2d'),R=[],G=[];let W=0,H=0,gar=0,forr=0;
 const matt=()=>{const d=Math.min(devicePixelRatio||1,2);W=c.clientWidth;H=c.clientHeight;c.width=W*d;c.height=H*d;x.setTransform(d,0,0,d,0,0)};
 const small=(px,py,f,s)=>{const n=Math.round(34+26*s);for(let i=0;i<n;i++){const a=i/n*Math.PI*2+Math.random()*.12,v=(70+Math.random()*75)*s;G.push({x:px,y:py,vx:Math.cos(a)*v,vy:Math.sin(a)*v,l:1,d:.62+Math.random()*.35,f:Math.random()<.18?'#fff':f})}};
 const steg=t=>{const d=Math.min((t-forr)/1000,.05)||.016;forr=t;x.clearRect(0,0,W,H);x.lineCap='round';
  for(let i=R.length;i--;){const r=R[i];r.y-=r.v*d;x.strokeStyle='#ffe9a0';x.lineWidth=2;x.beginPath();x.moveTo(r.x,r.y);x.lineTo(r.x,r.y+14);x.stroke();if(r.y<=r.m){R.splice(i,1);small(r.x,r.y,r.f,r.s)}}
  for(let i=G.length;i--;){const g=G[i];g.l-=d*g.d;if(g.l<=0){G.splice(i,1);continue}g.vx*=1-1.3*d;g.vy=g.vy*(1-1.3*d)+42*d;const ox=g.x,oy=g.y;g.x+=g.vx*d;g.y+=g.vy*d;x.globalAlpha=Math.min(1,g.l*1.5);x.strokeStyle=g.f;x.lineWidth=2.4;x.beginPath();x.moveTo(ox-g.vx*.03,oy-g.vy*.03);x.lineTo(g.x,g.y);x.stroke()}
  x.globalAlpha=1;if(R.length||G.length)gar=requestAnimationFrame(steg);else{gar=0;x.clearRect(0,0,W,H)}};
 return{skjut(s=1){if(!W||c.clientWidth!==W||c.clientHeight!==H)matt();if(!W)return;R.push({x:W*(.12+Math.random()*.76),y:H,m:H*(.14+Math.random()*.36),v:H*(1.1+Math.random()*.4),f:FARG[Math.random()*FARG.length|0],s});if(!gar){forr=performance.now();gar=requestAnimationFrame(steg)}}}};
const nyar=(ruta,ar)=>{const NYAR=Date.parse(ar+'-01-01T00:00:00+01:00'),duk=el('canvas','',ruta),rubrik=el('b','',ruta),under=el('span','',ruta);duk.setAttribute('aria-hidden','true');ruta.classList.add('nattdag');const liten=himmel(duk);let stor=null,storduk=null,firat=nu()>=NYAR,kvar=30;
 const show=(antal,takt)=>{if(lugn)return;if(!storduk){storduk=el('canvas','',document.body);storduk.id='temaregn';storduk.setAttribute('aria-hidden','true');stor=himmel(storduk)}for(let i=0;i<antal;i++)setTimeout(()=>{if(!document.hidden&&storduk)stor.skjut(1.1+Math.random()*.6)},i*takt)},tva=n=>String(n).padStart(2,'0');
 const skriv=()=>{if(nu()<NYAR){const s=Math.ceil((NYAR-nu())/1000);rubrik.textContent=`Snart ${ar}!`;under.textContent=`${tva(s/3600|0)}:${tva((s%3600)/60|0)}:${tva(s%60)} kvar till nyår`}else{rubrik.textContent=`Gott nytt år ${ar}!`;under.textContent='Må alla dina packs ha en träff i år';if(!firat){firat=true;show(26,380)}}};
 const klocka=setInterval(skriv,1000),raket=setInterval(()=>{if(!lugn&&!document.hidden&&ruta.offsetParent&&kvar>0){kvar--;liten.skjut(.62)}},1300);skriv();ruta.onclick=()=>{kvar=30;show(7,260)};return{halsa:()=>show(6,420),slut(){clearInterval(klocka);clearInterval(raket);storduk?.remove();storduk=null}}};

// ---- Rutan ----
let nyckel='',ruta=null,slut=null,replik='';
const tand=()=>{const t=idag(),n=t?t.nyckel:'';if(n===nyckel)return;nyckel=n;slut?.();slut=null;ruta?.remove();ruta=null;const rep=window.BOSSE?.repliker;if(rep&&replik){const i=rep.indexOf(replik);if(i>=0)rep.splice(i,1)}replik='';if(!t)return;
 if(!document.getElementById('temacss')){const s=el('style',CSS,document.head);s.id='temacss'}ruta=el('button');ruta.type='button';ruta.id='temadag';let halsa;
 if(t.d){const[rub,text,namn,bg,f1,f2,saga]=t.d;ruta.style.background=bg;ruta.style.color=f2;[-18,14,22,-12,30,-26].forEach((v,i)=>{const e=el('i','',ruta);e.setAttribute('aria-hidden','true');e.style.setProperty('--v',v+'deg');e.innerHTML=svg(namn[i%namn.length])});el('b',rub,ruta).style.color=f1;el('span',text,ruta);const kor=regn(namn);ruta.onclick=()=>kor(22,1.1);halsa=()=>kor(26,2.2);replik=saga;if(Array.isArray(rep))rep.unshift(saga)}
 else{const a=nyar(ruta,t.ar);slut=a.slut;halsa=a.halsa}
 if(drops)drops.prepend(ruta);else lage.before(ruta);
 // En kort hälsning första gången man öppnar.
 let sett=false;try{sett=sessionStorage.getItem('temadag')===n;sessionStorage.setItem('temadag',n)}catch{}if(!sett||PROV)setTimeout(halsa,900)};
tand();setInterval(tand,20000);document.addEventListener('visibilitychange',()=>document.hidden||tand());
})();
