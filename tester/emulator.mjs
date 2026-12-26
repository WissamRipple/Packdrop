// Provar den riktiga appen på en emulator: välj stad, få en testnotis och kör bakgrundsjobbet.
import{execFileSync as x}from'node:child_process';
import{mkdirSync,writeFileSync}from'node:fs';
const P='com.egmt.packtown',sleep=t=>new Promise(r=>setTimeout(r,t));
const adb=(...a)=>x('adb',a,{encoding:'utf8',maxBuffer:5e7});
mkdirSync('bilder',{recursive:true});let bad=0;
const pic=n=>writeFileSync(`bilder/${n}.png`,x('adb',['exec-out','screencap','-p'],{maxBuffer:5e7}));
const logg=[];const ok=(b,t)=>{const r=(b?'OK   ':'FEL  ')+t;console.log(r);logg.push(r);writeFileSync('bilder/prov.txt',logg.join('\n'));if(!b)bad++};
const until=async(f,ms)=>{for(const e=Date.now()+ms;Date.now()<e;await sleep(1000)){try{const v=await f();if(v)return v}catch{}}return null};
let ws,id=0;const wait=new Map();
const js=async code=>{const i=++id,p=new Promise(r=>wait.set(i,r));ws.send(JSON.stringify({id:i,method:'Runtime.evaluate',params:{expression:code,returnByValue:true}}));const{result:r}=await p;if(r.exceptionDetails)throw Error(JSON.stringify(r.exceptionDetails));return r.result.value};
try{
  adb('install','-r','app-debug.apk');adb('shell','pm','grant',P,'android.permission.POST_NOTIFICATIONS');adb('logcat','-c');
  adb('shell','am','start','-W','-n',P+'/.MainActivity');
  const pid=await until(()=>adb('shell','pidof',P).trim(),30000);
  const url=await until(async()=>{adb('forward','tcp:9222','localabstract:webview_devtools_remote_'+pid);return(await(await fetch('http://127.0.0.1:9222/json')).json()).find(t=>t.url.includes('index.html'))?.webSocketDebuggerUrl},60000);
  ws=new WebSocket(url);ws.onmessage=m=>{const d=JSON.parse(m.data);wait.get(d.id)?.(d);wait.delete(d.id)};await new Promise((r,n)=>{ws.onopen=r;ws.onerror=n});
  ok(await until(()=>js("document.querySelectorAll('.stad').length>5"),30000),'stadsvalet visas');await sleep(2000);pic('1-stad');
  await js("document.querySelector('.stad').click()");await sleep(3000);
  ok(await js("document.querySelector('#namn').textContent==='Göteborg'&&!document.querySelector('#hem').hidden"),'Göteborg är vald');pic('2-hem');
  ok(await js("document.querySelector('#kollat').textContent.indexOf('Exempel')<0"),'appen visar inga exempel som riktiga larm');
  ok(await until(()=>js("document.querySelectorAll('.kort').length>20"),30000),'startskärmen är fylld med varor');ok(await until(()=>js("[...document.querySelectorAll('.foto')].filter(i=>i.naturalWidth>0).length>3"),30000),'butikernas bilder laddas');await sleep(1500);pic('2-hem');await js('scrollTo(0,640)');await sleep(2500);pic('2a-hyllor');
  ok(/com\.egmt\.packtown\/\.KollaJobb/.test(adb('shell','dumpsys','jobscheduler')),'bakgrundsjobbet är planerat');
  await js("scrollTo(0,0);document.querySelector('[data-f=lager]').click();document.querySelector('#ordning').value='butiker';document.querySelector('#ordning').onchange()");await sleep(2500);pic('2c-hitta');
  ok(await js("document.querySelectorAll('#hylla .vara').length>20"),'varorna går att söka bland');
  await js("document.querySelector('#hylla .vara').click()");await sleep(2500);pic('2d-vara');
  ok(await js("!document.querySelector('#blad').hidden&&document.querySelectorAll('#blad .hos a').length>1"),'priser jämförs mellan butiker');
  adb('shell','input','keyevent','BACK');await sleep(800);ok(await js("document.querySelector('#blad').hidden&&!document.querySelector('#hem').hidden"),'bakåt stänger varan');
  // Nära: först utan plats, sedan med. Platsen sätts till Kungsbacka.
  await js("document.querySelector('[data-f=nara]').click()");await sleep(1200);pic('2e-nara');
  ok(await js("document.querySelectorAll('#narlista .butik').length>=10&&document.querySelector('#franvar').textContent.includes('centrala Göteborg')"),'butiker nära visas utan att platsen delas');
  adb('shell','pm','grant',P,'android.permission.ACCESS_COARSE_LOCATION');adb('shell','pm','grant',P,'android.permission.ACCESS_FINE_LOCATION');
  try{adb('shell','cmd','location','set-location-enabled','true')}catch{}
  const fix=()=>adb('emu','geo','fix','12.077','57.487');fix();await js("document.querySelector('#platsknapp').click()");
  const plats=await until(()=>{fix();return js("/Från din/.test(document.querySelector('#franvar').textContent)")},50000);await sleep(800);pic('2f-nara');logg.push(adb('shell','dumpsys','location').split('\n').filter(l=>/provider:|enabled|last location|packtown/i.test(l)).slice(0,24).join('\n'));
  ok(plats,'telefonens plats används: '+await js("document.querySelector('#franvar').textContent+' | '+[...document.querySelectorAll('#narlista .butik')].slice(0,3).map(b=>b.textContent).join(' / ')"));
  await js("document.querySelector('#narlista .butik').click()");await sleep(900);pic('2g-butik');ok(await js("!document.querySelector('#blad').hidden&&!!document.querySelector('#blad a').href"),'butiken öppnas med väg dit');
  adb('shell','input','keyevent','BACK');await sleep(700);
  await js("document.querySelector('[data-f=jakt]').click()");await js("document.querySelector('#forslag button').click()");await sleep(800);
  ok(await js("document.querySelectorAll('.jakt').length===1&&JSON.parse(Telefon.lage()).jakt[0][0]==='@'"),'en jakt sparas i telefonen');pic('2b-jakt');
  ok(await js("!!document.querySelector('#tyck')&&!!document.querySelector('#bjud')&&typeof Telefon.tyck==='function'"),'tyck till och bjud in finns');await js("document.querySelector('#rarefinds').scrollIntoView({block:'center'})");await sleep(700);pic('2h-tyck');
  await js("document.querySelector('#testa').click()");
  ok(await until(()=>adb('shell','dumpsys','notification','--noredact').includes('Testlarm från Packtown'),20000),'testnotisen kom');
  adb('shell','cmd','statusbar','expand-notifications');await sleep(2500);pic('3-notis');adb('shell','cmd','statusbar','collapse');
  adb('shell','cmd','jobscheduler','run','-f',P,'1');await sleep(8000);
  // En riktig direktnotis hela vägen: GitHub -> Google -> appen. Mora får prova, så att inga andra väcks.
  const antal=()=>adb('logcat','-d','-s','Packtown').split('Väckt av servern').length,fore=antal();
  adb('shell','am','start','-n',P+'/.MainActivity');await sleep(2000);await js("Telefon.valjOrt('Orsa','Orsa|Mora')");
  const klar=await until(()=>adb('logcat','-d','-s','Packtown').includes('stad-mora'),60000);adb('shell','input','keyevent','HOME');
  const t0=Date.now();let svar='';const kom=klar&&await until(async()=>{try{svar=x('python3',['vakt/notis.py','--prov','Mora'],{encoding:'utf8',stdio:'pipe'}).trim()}catch(e){svar=String(e.stderr).slice(-600)}await sleep(12000);return antal()>fore},150000);
  logg.push(`${kom?'OK   ':'OBS  '}riktig direktnotis via Google (prenumererar: ${!!klar}, sändning: ${svar}, ${Math.round((Date.now()-t0)/1000)} s)`);console.log(logg.at(-1));writeFileSync('bilder/prov.txt',logg.join('\n'));
  if(!kom)writeFileSync('bilder/push.txt',adb('logcat','-d').split('\n').filter(l=>/packtown|firebase|GCM|FCM/i.test(l)).slice(-120).join('\n'));
  // Låtsas att servern väcker telefonen, med appen i bakgrunden. Bara systemet får göra det, därför root.
  const innan=antal();adb('root');await sleep(4000);adb('wait-for-device');adb('shell','input','keyevent','HOME');await sleep(1500);
  adb('shell','am','broadcast','-a','com.google.android.c2dm.intent.RECEIVE','-n',P+'/com.google.firebase.iid.FirebaseInstanceIdReceiver','--es','google.message_id','prov1','--es','nytt','1');
  ok(await until(()=>antal()>innan,20000),'servern kan väcka appen');await sleep(5000);
  ok(!adb('logcat','-d','-s','Packtown').includes('Kunde inte hämta larm'),'larmen hämtas när den väcks');
}catch(e){ok(false,String(e?.stack||e));try{pic('fel')}catch{}}
const crash=adb('logcat','-d').split('\n').filter(l=>/FATAL EXCEPTION|AndroidRuntime.*(Exception|Error|at com\.egmt)/.test(l)).slice(0,15);
ok(!crash.length,'inga krascher'+(crash.length?'\n'+crash.join('\n'):''));
process.exit(bad?1:0);
