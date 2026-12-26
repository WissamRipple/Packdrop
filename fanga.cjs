const{chromium}=require('playwright-core'),fs=require('fs');const SP=['pokemon','onepiece','weiss','magic','lorcana','yugioh','riftbound','starwars','digimon','dragonball','gundam','fab','finalfantasy','unionarena'];
(async()=>{const d=f=>fetch('https://raw.githubusercontent.com/WissamRipple/Packdrop/data/'+f).then(r=>r.json());const[v,s,l]=await Promise.all([d('varor.json'),d('spelvaror.json'),d('larm.json')]);
const b=await chromium.launch({channel:'chrome'}),p=await b.newPage({viewport:{width:384,height:1000},deviceScaleFactor:2});p.on('pageerror',e=>console.log('FEL',e.message));
const lage=spel=>JSON.stringify({stad:'Göteborg',orter:['Göteborg'],typer:'',spel,spana:true,tips:true,nat:true,jakt:[],notiser:true,kollat:Date.now()-12e4,larm:[],butiker:l.butiker});
await p.addInitScript(([lage,varor])=>{window._l=lage;const o={lage:()=>window._l,varor:()=>varor,tips:()=>'{"tips":[],"kollat":0}'};window.Telefon=new Proxy(o,{get:(o,k)=>o[k]||(()=>undefined)})},[lage(SP.join(',')),JSON.stringify([...v,...s])]);
await p.goto('file://'+process.cwd()+'/appen/index.html');await p.waitForTimeout(1500);await p.click('nav button[data-f=lager]');await p.selectOption('#ordning','butiker');
const NAMN=await p.evaluate(()=>[...document.querySelectorAll('#lagerspel button')].map(b=>b.textContent)),ut={};
for(let i=0;i<SP.length;i++){await p.evaluate(i=>{const b=document.querySelectorAll('#lagerspel button')[i+1];b.click();const c=document.querySelectorAll('#lagerspel button')[i+1];c.parentElement.scrollLeft=c.offsetLeft-130},i);
 for(let n=0;n<24;n++){await p.waitForTimeout(500);if(await p.evaluate(()=>[...document.querySelectorAll('#hylla .vara')].slice(0,8).every(x=>x.querySelector('.foto.klar')||x.querySelector('.ord'))))break}
 await p.waitForTimeout(400);ut[SP[i]]=[NAMN[i+1],await p.textContent('#antal'),await p.evaluate(()=>[...document.querySelectorAll('#hylla .vara')].slice(0,8).map(x=>!!x.querySelector('.foto.klar')))];
 await p.evaluate(()=>{document.querySelector('nav').style.display='none'});await p.screenshot({path:`ut/${SP[i]}.jpg`,type:'jpeg',quality:92})}
await p.evaluate(x=>{window._l=x;rita()},lage('pokemon,onepiece,weiss'));await p.evaluate(()=>document.querySelector('nav button[data-f=jakt]').click());await p.waitForTimeout(500);await p.screenshot({path:'ut/jakt.jpg',type:'jpeg',quality:92});
fs.writeFileSync('ut/info.json',JSON.stringify(ut));await b.close()})().catch(e=>{console.error(e);process.exit(1)})
