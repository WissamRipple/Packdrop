// Räknar besök: bara totalsummor per dag, inga kakor och inget om vem som besöker. Siffrorna visas på /siffror/.
(()=>{
let egen=false;try{egen=localStorage.getItem('raknainte')==='1'}catch{}
if(egen||navigator.webdriver||/bot|crawl|spider|inspection|lighthouse|headless|preview|facebookexternal|slurp|monitor/i.test(navigator.userAgent)||navigator.globalPrivacyControl||location.hostname!=='packtown.se')return;
const DB='https://packtown-26b4e-default-rtdb.europe-west1.firebasedatabase.app/besok/',ETT={'.sv':{increment:1}};
const skicka=(...falt)=>fetch(DB+Math.floor((Date.now()+36e5)/864e5)+'.json?print=silent',{method:'PATCH',body:JSON.stringify(Object.fromEntries(falt.map(f=>[f,ETT]))),keepalive:true}).catch(()=>{});
const sida=/^\/(lager|korgen|forboka|automater|testa|lista|tillbehor)\//.test(location.pathname)?'lager':/^\/uppdatera\//.test(location.pathname)?'uppdatera':/^\/appen\//.test(location.pathname)?'appen':'start';
let fran='';try{fran=document.referrer?new URL(document.referrer).hostname:''}catch{}
const typ=performance.getEntriesByType?.('navigation')[0]?.type,ny=fran!=='packtown.se'&&typ!=='reload'&&typ!=='back_forward';
const markt=(new URLSearchParams(location.search).get('fran')||'').toLowerCase(),KALLOR=[['tiktok',/tiktok/],['instagram',/instagram/],['facebook',/facebook|fb\.|messenger/],['youtube',/youtu/],['google',/(^|\.)google\.|googlequicksearch/],['sok',/bing|duckduckgo|ecosia|yahoo|brave|qwant/],['rarefinds',/rarefinds/]];
const kalla=(KALLOR.find(([,r])=>r.test(markt))||KALLOR.find(([,r])=>r.test(fran))||[fran||markt?'annan':'direkt'])[0];
const rakna=()=>skicka('sidor/'+sida,...ny?['besok','kalla/'+kalla,...innerWidth<700?['mobil']:[]]:[]);
// En sida som läses in i förväg men aldrig visas är inget besök.
document.visibilityState==='visible'?rakna():document.addEventListener('visibilitychange',rakna,{once:true});
// Klick per butik: bara hur många varje butik fick den dagen. Annonslänkar räknas på butiken de leder till.
const BUTIKER=/*BUTIKER*/{},vard=u=>{try{return new URL(u).hostname.replace(/^www\./,'')}catch{return''}},butiken=h=>{let v=vard(h);if(v==='addrevenue.io')v=vard(new URL(h).searchParams.get('u')||'');return BUTIKER[v]?v.replace(/\./g,'_'):''};
document.addEventListener('click',e=>{const h=e.target.closest?.('a[href]')?.href||'';if(!/^https:/.test(h)||h.startsWith(location.origin))return;const b=butiken(h);if(b)return skicka('klick/butik','butiker/'+b);
  const k=/groups\.google\.com\/g\/packtown/.test(h)?'testare':/com\.egmt\.packtown|releases\/latest/.test(h)?'installera':/rarefinds/.test(h)?'rarefinds':'';if(k)skicka('klick/'+k)},true);
// Hur många som söker, aldrig vad de söker på.
const ruta=document.getElementById('sokvara')||document.getElementById('sok'),sokte=()=>{if(ruta.value.trim().length>1){ruta.removeEventListener('input',sokte);skicka('klick/sokning')}};ruta?.addEventListener('input',sokte);
})();
