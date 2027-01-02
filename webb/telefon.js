// Appens skärm i mobilens webbläsare. I appen svarar telefonen på frågorna, här svarar webbläsaren: listorna kommer från nätet och valen sparas i den egna webbläsaren.
(()=>{
const DATA='https://raw.githubusercontent.com/WissamRipple/Packdrop/data/',UA=navigator.userAgent;
const IPHONE=/iPhone|iPad|iPod/.test(UA)||/Macintosh/.test(UA)&&navigator.maxTouchPoints>1,HEMSKARM=matchMedia('(display-mode:standalone)').matches||navigator.standalone===true;
// Instagram, TikTok och Facebook öppnar länkar i en egen liten webbläsare, som ofta inte får se var man är.
const INUTI=(/Instagram/.test(UA)&&'Instagram')||(/FBAN|FBAV|FB_IAB/.test(UA)&&'Facebook')||(/musical_ly|BytedanceWebview|TikTok/i.test(UA)&&'TikTok')||(/Snapchat/.test(UA)&&'Snapchat')||'';
//ANNONS
const lasval=()=>{try{return JSON.parse(localStorage.getItem('app.val'))||{}}catch{return{}}};
let v={stad:'Sverige',orter:['Sverige'],typer:'',spel:'@ALLASPEL@',nat:true,jakt:[],jaktBara:false,...lasval()},data={varor:[],andra:[],larm:{larm:[],butiker:[],kollat:0},spellarm:{larm:[]}},hamtar=false,nekad=false,R=null,installera=null;
// Den som valt alla kortspel innan sportkorten kom ska få se dem också.
if(v.spel.split(',').length>=18&&!/hockey/.test(v.spel))v.spel+=',hockey,fotboll,sport';
const satt=(k,x)=>{v[k]=x;try{localStorage.setItem('app.val',JSON.stringify(v))}catch{}window.rita?.()};
const galler=l=>v.nat&&l.nat||(l.stader||[]).some(s=>v.orter.includes(s)),harSpel=g=>(','+v.spel+',').includes(','+(g||'pokemon')+',');

// Förra besökets listor visas direkt om de är färskare än en timme, medan de nya hämtas. Hur gamla de är står alltid på skärmen.
const LADA='packtown-1',lada=async()=>{try{return await caches.open(LADA)}catch{return null}};
const hamta=async(f,fran)=>{const c=await lada();if(fran){const r=await c?.match(DATA+f);return r?r.json():null}
  for(let n=0;;n++)try{const r=await fetch(DATA+f);if(!r.ok)throw r.status;const k=r.clone();const j=await r.json();c?.put(DATA+f,k).catch(()=>{});return j}catch(e){if(n>1)throw e;await new Promise(k=>setTimeout(k,1500*(n+1)))}};
const rakna=()=>{for(const l of[data.varor,data.andra])for(const x of l)if(x.annons!==true&&annons(x.url))x.annons=true};
const visa=()=>{rakna();window.nyaVaror?.();oppnaLank()};
const uppdatera=async()=>{if(hamtar)return;hamtar=true;try{
    const[a,b]=await Promise.all([hamta('varor.json'),hamta('larm.json')]);const nytt=b.kollat!==data.larm.kollat||!data.varor.length;data.varor=a;data.larm=b;if(nytt&&!data.andra.length)visa();
    const[c,d]=await Promise.all([hamta('spelvaror.json'),hamta('spellarm.json').catch(()=>data.spellarm)]);data.andra=c;data.spellarm=d;visa()}
  catch{window.rita?.()}finally{hamtar=false}};
const borja=async()=>{try{const[a,b,c,d]=await Promise.all(['varor.json','larm.json','spelvaror.json','spellarm.json'].map(f=>hamta(f,true)));if(a&&b&&Date.now()-b.kollat<36e5){data={varor:a,larm:b,andra:c||[],spellarm:d||{larm:[]}};visa()}}catch{}uppdatera()};
document.addEventListener('visibilitychange',()=>{if(!document.hidden&&Date.now()-data.larm.kollat>9e5)uppdatera()});setInterval(()=>document.hidden||uppdatera(),3e5);

const larm=()=>{const m=new Map();for(const l of[...data.larm.larm||[],...data.spellarm.larm||[]])m.set(l.id,l);return[...m.values()].filter(l=>galler(l)&&harSpel(l.spel)).sort((a,b)=>b.tid-a.tid).slice(0,30)};
// Varuhusens öppettider gäller hela landet, för fliken Nära.
const oppet=()=>{let o=null;for(const b of data.larm.butiker||[]){const x=b.oppet;if(!x?.hus)continue;if(!o||x.dag>o.dag)o={dag:x.dag,hus:{}};if(x.dag===o.dag)Object.assign(o.hus,x.hus)}return o};
const oppna=u=>{const w=window.open(u,'_blank','noopener')};
const mejl=(amne,text)=>location.href='mailto:@MEJL@?subject='+encodeURIComponent(amne)+(text?'&body='+encodeURIComponent(text):'');
const lankar=(a,u)=>{const x=annons(u);a.href=x||u;a.rel='noopener'+(x?' sponsored':'');
  // Stoppar besökarens annonsblockerare länken går den raka vägen till butiken i stället för till en tom sida.
  if(x)a.addEventListener('pointerdown',()=>{fetch('https://addrevenue.io/favicon.ico',{mode:'no-cors',credentials:'omit',cache:'no-store'}).catch(()=>{a.href=u;a.rel='noopener'})})
  // iPhone har Apples kartor inbyggda. Googles öppnas annars som en webbsida där.
  else if(IPHONE&&/^https:\/\/www\.google\.com\/maps\/dir\//.test(u))a.href='https://maps.apple.com/?daddr='+encodeURIComponent(new URL(u).searchParams.get('destination')||'')};
const narmasteOrt=(la,lo)=>Object.entries(R?.ORTLAGE||{}).map(([s,p])=>[R.avstand([la,lo],p),s]).filter(x=>R.PLATSER.some(b=>R.avstand(R.ORTLAGE[x[1]],[b[3],b[4]])<=25)).sort((a,b)=>a[0]-b[0])[0];
const platser=()=>{if(!navigator.geolocation)return window.nyPlats(0,0,true);navigator.geolocation.getCurrentPosition(p=>{nekad=false;const{latitude:la,longitude:lo,accuracy:m}=p.coords;
    // Har man inte valt ort själv blir det den närmaste, så att hyllorna i butikerna där också syns på Drops.
    if(v.stad==='Sverige'){const o=narmasteOrt(la,lo);if(o&&o[0]<60){v.orter=R.orterFor(o[1]);satt('stad',o[1])}}window.nyPlats(la,lo,false,m)},
  e=>{nekad=e.code===1;window.nyPlats(0,0,nekad)},{timeout:12000,maximumAge:3e5})};

window.Telefon={webb:true,lank:lankar,annons,
  lage:()=>JSON.stringify({...v,spana:false,notiser:true,kollat:data.larm.kollat,oppet:oppet(),larm:larm(),butiker:(data.larm.butiker||[]).filter(galler)}),
  varor:()=>[...harSpel('pokemon')?data.varor:[],...data.andra.filter(x=>harSpel(x.spel))],
  valjOrt(s,o){v.orter=o.split('|');satt('stad',s)},valjSpel:x=>satt('spel',x),valjTyper:x=>satt('typer',x),valjNat:x=>satt('nat',x),valjJakt:j=>satt('jakt',JSON.parse(j)),valjJaktBara:x=>satt('jaktBara',x),valjTyst(){},valjTips(){},
  uppdatera,oppna,tillat(){},testa(){},tips:()=>'{"kollat":0,"tips":[]}',hamtaTips(){},startflik:()=>'',
  harPlats:()=>!nekad&&!!navigator.geolocation,plats:platser,
  platshjalp:()=>INUTI?`Du är inne i ${INUTI}, och där går det sällan att visa sin plats. Öppna packtown.se i ${IPHONE?'Safari':'Chrome'}, eller välj ort.`:IPHONE?'Öppna Inställningar, Integritet och säkerhet, Platstjänster och Safari-webbplatser. Välj När appen används och prova igen. Du kan också välja ort.':'Tillåt plats för packtown.se i webbläsarens inställningar och prova igen, eller välj ort.',
  async dela(t){try{if(navigator.share)await navigator.share({text:t});else{await navigator.clipboard.writeText(t);R?.sagTill('Texten är kopierad','Klistra in den där du vill skicka den')}}catch{}},
  tyck:()=>mejl('Packtown på webben'),felpris:t=>mejl('Fel pris i korgen',t),tipsaAutomat:()=>mejl('Tips om en kortautomat','Var står automaten? (butik, gata och ort)\n\n\nVad heter den eller vem äger den, om du vet?\n\n'),
  // iPhone öppnar en kalenderfil direkt. Alla andra får välja kalender.
  kalender(s,k){if(IPHONE&&slapp?.has(s.fil)){location.href='/slapp/'+s.fil;return}const d=document.createElement('div');d.className='fkalval';const g=document.createElement('a'),a=document.createElement('a');g.textContent='Google Kalender';g.href=FORBOK.google(s);g.target='_blank';g.rel='noopener';a.textContent='Annan kalender';a.href=URL.createObjectURL(new Blob([FORBOK.ics(s)],{type:'text/calendar'}));a.download=s.fil;d.append(g,a);k?.replaceWith(d)},
  redo(r){R=r;hjartan();fot();start();borja()},
  efter(){clearTimeout(efterTid);efterTid=setTimeout(spara,0)}};
let slapp=null;if(IPHONE)fetch('/slapp/index.json').then(r=>r.ok?r.json():[]).then(l=>slapp=new Set(l)).catch(()=>{});

// ---- Bakåtknappen: i appen stänger den rutan eller går till första fliken. Här gör webbläsarens bakåt samma sak. ----
const FLIK={nara:'nara',forboka:'forboka',automater:'automater',hitta:'lager',tillbehor:'tillbehor',jakt:'jakt',korgen:'korg',centrering:'centrera'},NAMN=Object.fromEntries(Object.entries(FLIK).map(([a,b])=>[b,a]));
let vakt=false,efterTid=0;const adress=()=>{const f=NAMN[R.flik()];return '/'+(f?'#'+f:'')};
const spara=()=>{if(!R)return;const u=adress();if(R.djup()&&!vakt){vakt=true;history.pushState({vakt:1},'',u)}else if(location.pathname+location.hash!==u||location.search)history.replaceState(history.state,'',u)};
addEventListener('popstate',e=>{if(!R)return;
  // Ett tryck på en länk till en flik ser också ut som bakåt, men saknar märket vi själva satt.
  const f=FLIK[location.hash.slice(1)];if(!e.state&&f){vakt=true;history.replaceState({vakt:1},'');if(f!==R.flik())R.till(f);return}
  if(!vakt)return;vakt=false;if(window.bakat())spara();else history.back()});

// Länkar rakt till en vara, en sökning eller en flik.
let q=new URLSearchParams(location.search),vara=q.get('vara'),forsok=0;
const oppnaLank=()=>{if(!vara||!R)return;const p=R.vara(vara);if(p){vara='';R.visaBlad(p)}else if(data.andra.length){vara='';R.sagTill('Varan är slut just nu','Titta in igen om några dagar')}};
const start=()=>{history.replaceState({rot:1},'');const f=FLIK[location.hash.slice(1)],s=(q.get('sok')||'').slice(0,80);if(f)R.till(f);if(s)R.soker(s)};

// Det man sparat med hjärtan på den gamla mobilsidan följer med hit.
const hjartan=()=>{try{const g=JSON.parse(localStorage.getItem('mina'));if(!Array.isArray(g)||localStorage.getItem('app.flyttat'))return;localStorage.setItem('app.flyttat','1');const n=g.map(x=>String(x.namn||'').replace(/[<>=@]/g,' ').trim().slice(0,70)).filter(Boolean).reverse();if(n.length)satt('jakt',[...new Set([...v.jakt,...n])].slice(-60))}catch{}};

// ---- Längst ner på Drops: spara på hemskärmen, och länkar till resten av hemsidan ----
const fot=()=>{const h=document.getElementById('somapp'),vill=()=>{try{return localStorage.getItem('app.hem')!=='nej'}catch{return true}};
  const visaRad=()=>{if(!h)return;h.hidden=HEMSKARM||!vill();if(h.hidden)return;const t=h.querySelector('span'),b=h.querySelector('b'),k=h.querySelector('.ja');k.hidden=true;
    if(INUTI){b.textContent=`Öppna i ${IPHONE?'Safari':'Chrome'}`;t.textContent=`Du är inne i ${INUTI}. Gå till packtown.se i din vanliga webbläsare, så funkar allt.`}
    else if(installera){b.textContent='Lägg Packtown på hemskärmen';t.textContent='Öppnas som en vanlig app.';k.hidden=false;k.textContent='Lägg till';k.onclick=async()=>{await installera.prompt();installera=null;h.hidden=true}}
    else if(IPHONE){b.textContent='Få Packtown som app';t.textContent='Tryck på Dela i Safari och välj Lägg till på hemskärmen.'}
    else{b.textContent='Få en notis när det fylls på';t.textContent='Appen för Android är gratis.';k.hidden=false;k.textContent='Hämta';k.onclick=()=>location.href='/testa/'}};
  h?.querySelector('.nej').addEventListener('click',()=>{h.hidden=true;try{localStorage.setItem('app.hem','nej')}catch{}});visaRad();addEventListener('beforeinstallprompt',e=>{e.preventDefault();installera=e;visaRad()});
  document.getElementById('valbak')?.addEventListener('click',()=>window.bakat());
  document.getElementById('webbfot')?.addEventListener('click',e=>{const a=e.target.closest('a[data-set]');if(a){e.preventDefault();R.visaLager({set:a.dataset.set})()}})};
})();
