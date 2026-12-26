const{chromium}=require('playwright'),fs=require('fs');
const U='https://raw.githubusercontent.com/WissamRipple/Packdrop/data/';
(async()=>{const las=async f=>(await fetch(U+f)).json();const[larm,pok,spel]=await Promise.all(['larm.json','varor.json','spelvaror.json'].map(las));
const b=await chromium.launch(),c=await b.newContext({viewport:{width:402,height:874},deviceScaleFactor:3,hasTouch:true,isMobile:true,locale:'sv-SE',timezoneId:'Europe/Stockholm'});const p=await c.newPage();const logg=[];p.on('pageerror',e=>logg.push(e.message));
// mest eftertraktade drop överst, bara riktiga larm
await p.addInitScript(({larm,pok,spel})=>{try{localStorage.setItem('bosse','borta')}catch{}
const nu=Date.now(),st=window.__st={stad:'Göteborg',orter:['Göteborg'],typer:'',spel:'pokemon,onepiece',nat:true,jakt:['@Prismatic Evolutions','30th upc','@OP-16 The Time of Battle'],jaktBara:false,tyst:true,spana:true,tips:true};const r=()=>setTimeout(()=>window.rita&&rita());
const alder=[7,26,52,98,190,420,700,900];let i=0;const l=larm.larm.filter(x=>x.butik!=='Packtown').map(x=>({...x,tid:nu-(alder[i++]||1000+i*60)*6e4}));
const tips=[['wotig1','pokemon','finns',['booster','etb'],9,'a'],['wotig1','pokemon','finns',['booster'],31,'b'],['n1jj9t6s','pokemon','lite',['booster'],22,'c'],['n9cn9tp','pokemon','finns',['booster','ovrigt'],48,'d'],['w1v7s2e','pokemon','slut',[],64,'e'],['n1b4yhx6','onepiece','finns',['booster'],80,'f']].map(([b,s,l,v,m,h])=>({b,s,l,v,t:nu-m*6e4,h}));
window.Telefon={lage:()=>JSON.stringify({...st,notiser:true,kollat:nu-2*6e4,larm:l,butiker:larm.butiker,oppet:larm.butiker[0].oppet}),varor:()=>JSON.stringify([...pok,...spel]),tips:()=>JSON.stringify({kollat:nu,tips}),hamtaTips(){},valjSpel(){},valjOrt(){},valjJakt(j){st.jakt=JSON.parse(j);r()},valjTyper(){},valjNat(){},valjJaktBara(){},valjTyst(){},uppdatera(){},dela(){},oppna(){},testa(){},tillat(){},startflik:()=>''}},{larm,pok,spel});
await p.goto('file://'+process.cwd()+'/skott/index.html');await p.waitForTimeout(9000);
const s=async n=>{await p.waitForTimeout(3500);await p.screenshot({path:`ut/${n}.jpg`,type:'jpeg',quality:92})};
await s('1-start');logg.push(await p.innerText('#senast'));
await p.evaluate(()=>scrollTo(0,620));await s('1b-hyllor');await p.evaluate(()=>scrollTo(0,0));
await p.fill('#sokvara','prismatic');await s('2-sok');await p.evaluate(()=>document.activeElement.blur());
await p.fill('#sokvara','prismatic etb');await p.waitForTimeout(600);await p.click('#hylla .vara');await s('3-pris');logg.push(await p.innerText('#blad'));await p.click('#blad .stang');
await p.click('[data-f=nara]');await p.waitForTimeout(400);await p.evaluate(()=>window.nyPlats&&nyPlats(57.7050,11.9670,false,30));await s('4-nara');logg.push(await p.innerText('#narkort'));
await p.click('[data-f=spana]');await s('5-spana');logg.push(await p.innerText('#f-spana'));
await p.click('[data-f=jakt]');await s('6-jakt');
fs.writeFileSync('ut/logg.json',JSON.stringify({logg,larm:larm.larm.slice(0,8),butiker:larm.butiker.length,ok:larm.butiker.filter(b=>b.ok).length}));await b.close()})()
