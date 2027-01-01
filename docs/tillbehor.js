// Tillbehören: sleeves, toploaders, pärmar, akrylboxar och annat. Delas av hemsidan och appen.
// Filen från vakten är packad för att gå snabbt i mobilen. Här blir den vanliga rader, likadana som kortens.
window.TILLBEHOR=(()=>{
const SORTER={akryl:'Akrylboxar',sleeves:'Sleeves',toploader:'Toploaders',parm:'Pärmar',deckbox:'Deckboxar',matta:'Spelmattor',forvaring:'Förvaring'},CDN='https://cdn.shopify.com/s/files/1/';
const FIL='https://raw.githubusercontent.com/WissamRipple/Packdrop/tillbehor/tillbehor.json';
// Har ingen läst butikerna på två dygn visas inget alls. Gamla priser är värre än inga.
const las=d=>(Date.now()-d.kollat>1728e5?[]:d.varor).filter(r=>SORTER[r[0]]&&r[3]>0).map(([sort,b,namn,kr,url,bild,vid,kod,fler])=>({spel:sort,butik:d.butiker[b][0],namn,kr,url:/^https:/.test(url)?url:d.butiker[b][1]+url,bild:(bild||'').replace(/^~/,CDN),...vid?{vid}:{},typ:'',set:'',sprak:'',nat:true,stader:[],
 ...kod?{jfr:1,nyckel:'tillbehor|||'+kod,titel:(d.titlar||{})[kod]||''}:{nyckel:''},...fler?{fler}:{}}));
// Vad som skyddar det man tittar på. Texten visas i kortets ruta och länken går rätt i Tillbehör.
const skydd=p=>{if(SORTER[p.spel])return null;const n=p.alla?.[0]?.namn||p.namn||'',a=(text,sok)=>({text,sort:'akryl',sok});
 return p.typ==='etb'?a('Akrylboxar för Elite Trainer Box','elite trainer'):/bundle/i.test(n+p.namn)?a('Akrylboxar för booster bundle','bundle'):/ultra[ -]?premium|\bupc\b/i.test(n+p.namn)?a('Akrylboxar för UPC','ultra premium'):p.typ==='display'?a('Akrylboxar för booster box','booster box'):p.typ==='booster'?{text:'Sleeves och toploaders till korten',sort:'',sok:''}:null};
return{SORTER,FIL,las,skydd}})();
if(typeof module==='object')module.exports=window.TILLBEHOR;
