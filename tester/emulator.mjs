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
  ok(await until(()=>js("document.querySelectorAll('.kort').length>20"),90000),'startskärmen är fylld med varor');ok(await until(()=>js("[...document.querySelectorAll('.foto')].filter(i=>i.naturalWidth>0).length>3"),30000),'butikernas bilder laddas');await sleep(1500);pic('2-hem');await js('scrollTo(0,640)');await sleep(2500);pic('2a-hyllor');
  // Bildväggen fylls på när man bläddrar, och hjärtat gör varan till en jakt.
  await js("scrollTo(0,document.querySelector('#vaggdel').getBoundingClientRect().top+scrollY-10)");await sleep(2500);pic('2q-vagg');
  for(let i=0;i<6;i++){await js('scrollBy(0,2400)');await sleep(300)}ok(await js("document.querySelectorAll('#vagg .kort').length>60"),'bildväggen fylls på: '+await js("document.querySelectorAll('#vagg .kort').length")+' varor');
  await js("document.querySelector('#vagg .hjarta').click()");await sleep(700);ok(await js("JSON.parse(Telefon.lage()).jakt.length===1&&document.querySelector('#vagg .hjarta').getAttribute('aria-pressed')==='true'"),'hjärtat blir en jakt: '+await js("JSON.parse(Telefon.lage()).jakt[0]"));
  await js("document.querySelector('#vagg .hjarta').click()");await sleep(700);ok(await js("JSON.parse(Telefon.lage()).jakt.length===0"),'hjärtat går att ta bort');
  ok(await js("JSON.parse(Telefon.varor()).some(v=>v.butik==='SF Bokhandeln butik'&&Object.keys(v.hus||{}).some(h=>h.startsWith('Göteborg')))"),'hyllan hos SF Bokhandeln i Göteborg syns');
  // Sök från startskärmen med riktiga tryck. One Piece är inte valt, men ska hittas ändå. Sedan en felstavning.
  await js("scrollTo(0,0)");await sleep(500);
  {const m=JSON.parse(await js("(()=>{const r=document.querySelector('#sokvara').getBoundingClientRect();return JSON.stringify([(r.left+r.width/2)*devicePixelRatio,(r.top+r.height/2)*devicePixelRatio])})()")),topp=+(adb('shell','dumpsys','window').match(/type=statusBars[^\n]*?frame=\[0,0\]\[\d+,(\d+)\]/)||[])[1]||0;
  adb('shell','input','tap',String(Math.round(m[0])),String(Math.round(m[1]+topp)));await sleep(1500);if(!await js("document.activeElement.id==='sokvara'")){logg.push('OBS  trycket missade rutan, fokus sätts i stället');await js("document.querySelector('#sokvara').focus()")}
  adb('shell','input','text','op16');}
  ok(await until(()=>js("[...document.querySelectorAll('#hylla .kort')].some(v=>/One Piece/.test(v.textContent))"),30000),'sökningen från start hittar även kortspel man inte följer: '+await js("document.querySelector('#antal').textContent"));
  ok(await js("document.activeElement.id==='sokvara'&&document.querySelector('#sokvara').value==='op16'"),'man kan skriva klart utan att rutan tappar taget');await sleep(1500);pic('2n-sok');
  adb('shell','input','keyevent','ENTER');await sleep(700);await js("(()=>{const f=document.querySelector('#sokvara');f.value='prismtic etb';f.dispatchEvent(new Event('input'))})()");await sleep(900);
  ok(await js("/prismatic etb/.test(document.querySelector('#menade').textContent)&&document.querySelectorAll('#hylla .kort').length>0"),'felstavning rättas: '+await js("document.querySelector('#menade').textContent+' '+document.querySelector('#antal').textContent"));pic('2o-felstavat');
  adb('shell','input','keyevent','BACK');await sleep(900);ok(await js("!document.querySelector('#f-drops').hidden&&document.querySelector('#sokvara').value===''"),'bakåt tömmer sökningen och visar start');
  ok(/com\.egmt\.packtown\/\.KollaJobb/.test(adb('shell','dumpsys','jobscheduler')),'bakgrundsjobbet är planerat');
  await js("scrollTo(0,0);document.querySelector('[data-f=lager]').click();document.querySelector('#ordning').value='butiker';document.querySelector('#ordning').onchange()");await sleep(2500);pic('2c-hitta');
  ok(await js("document.querySelectorAll('#hylla .kort').length>20"),'varorna går att söka bland');
  await js("document.querySelector('#hylla .kort .oppna').click()");await sleep(2500);pic('2d-vara');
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
  // Ett kortspel till: varorna ska komma och gå att visa för sig.
  await js("[...document.querySelectorAll('#spelval button')].find(b=>b.textContent==='One Piece').click()");
  ok(await until(()=>js("JSON.parse(Telefon.lage()).spel==='pokemon,onepiece'&&JSON.parse(Telefon.varor()).filter(v=>v.spel==='onepiece').length>50"),40000),'One Piece är valt och varorna är hämtade');
  await js("document.querySelector('[data-f=lager]').click();[...document.querySelectorAll('#lagerspel button')].find(b=>b.textContent==='One Piece').click()");await sleep(2500);pic('2i-onepiece');
  ok(await js("document.querySelectorAll('#hylla .kort').length>20&&parseInt(document.querySelector('#antal').textContent)>50"),'One Piece visas för sig: '+await js("document.querySelector('#antal').textContent"));
  await js("document.querySelector('[data-f=jakt]').click()");
  ok(await until(()=>js("(()=>{const r=document.querySelector('#bosse button')?.getBoundingClientRect();return !!r&&document.querySelector('#bosse').style.visibility==='visible'&&r.top>=0&&r.bottom<innerHeight})()"),20000),'Bosse hoppar in');await sleep(900);pic('2m-bosse');
  await js("document.querySelector('#bosse button').click()");await sleep(1500);ok(await js("!document.querySelector('#bossesager').hidden"),'Bosse säger: '+await js("document.querySelector('#bossesager p')?.textContent"));
  await js("document.querySelector('#bosseval').click()");ok(await js("localStorage.getItem('bosse')==='borta'&&document.querySelector('#bosse').style.visibility==='hidden'"),'Bosse går att stänga av och telefonen minns det');await js("document.querySelector('#bosseval').click()");
  // Förboka: listan hämtas, spelen går att välja och Kommer snart visar något annat.
  await js("document.querySelector('[data-f=forboka]').click()");ok(await until(()=>js("document.querySelectorAll('#forbok .fkort').length>8"),30000),'förbokningarna visas: '+await js("document.querySelector('#forbok .fval')?.innerText.replace(/\\n+/g,' ')"));await sleep(2500);pic('2t-forboka');
  ok(await js("[...document.querySelectorAll('#forbok .fkort')].every(a=>/^https:/.test(a.href))&&[...document.querySelectorAll('#forbok .fbild img')].filter(i=>i.naturalWidth>40).length>1"),'förbokningarna har länkar och riktiga bilder');
  await js("document.querySelector('#forbok .fval button:nth-child(2)').click()");await sleep(1200);pic('2u-kommer-snart');ok(await js("document.querySelectorAll('#forbok .fkort.snart').length>5"),'Kommer snart visas för sig');
  // Automater: adresserna hämtas, den närmaste ligger överst och kartan går att trycka på.
  // Släppet i telefonens kalender: kalendern ska öppnas med allt ifyllt, utan att appen har någon behörighet.
  await js("document.querySelector('[data-f=forboka]').click()");ok(await until(()=>js("document.querySelectorAll('#forbok .fkal').length>3"),30000),'släppen går att lägga i kalendern: '+await js("document.querySelectorAll('#forbok .fkal').length")+' st');await js("document.querySelector('#forbok .fkal').scrollIntoView({block:'center'})");await sleep(1500);pic('2r-kalenderknapp');
  {const fram=()=>(adb('shell','dumpsys','activity','activities').match(/topResumedActivity=\S+ \S+ (\S+)/)||adb('shell','dumpsys','activity','activities').match(/ResumedActivity: \S+ \S+ (\S+)/)||[])[1]||'';
  await js("document.querySelector('#forbok .fkal').click()");const dit=await until(()=>{const a=fram();return a&&!a.startsWith(P)&&a},15000);const avsikt=(adb('shell','dumpsys','activity','activities').match(/Intent \{[^}]*act=android\.intent\.action\.INSERT[^}]*\}/)||[])[0]||'';await sleep(5000);pic('2s-kalendern');ok(dit&&/com\.android\.calendar\/events/.test(avsikt)&&/has extras/.test(avsikt),'kalendern öppnas med släppet ifyllt: '+dit+' '+avsikt.slice(0,160));for(let i=0;i<5&&!fram().startsWith(P);i++){adb('shell','input','keyevent','BACK');await sleep(1500)}if(!fram().startsWith(P)){adb('shell','am','start','-W','-n',P+'/.MainActivity');await sleep(1500)}ok(fram().startsWith(P),'tillbaka i Packtown')}
  // Temadagarna tänds av sig själva. Fettisdagen och påsken flyttar sig, så de räknas ut.
  {const r=await js("JSON.stringify([DAGAR.DAGAR(2027)['02-09'][0],DAGAR.DAGAR(2028)['02-29'][0],DAGAR.DAGAR(2027)['06-25'][0],!!document.querySelector('#temadag')])");ok(/^\["Fettisdagen!","Fettisdagen!","Glad midsommar!"/.test(r),'temadagarna hamnar rätt: '+r)}
  // Centreringsmätaren: kameran och bildväljaren ska öppnas, och ångrar man sig ska det gå att prova igen.
  {const topp=()=>(adb('shell','dumpsys','activity','activities').match(/ResumedActivity[=:] ?\S+ \S+ (\S+)/)||[])[1]||'',tryck=async n=>{const i=++id,p=new Promise(r=>wait.set(i,r));ws.send(JSON.stringify({id:i,method:'Runtime.evaluate',params:{expression:`document.querySelectorAll('#centrera input')[${n}].click()`,userGesture:true}}));await p};
  await js("document.querySelector('[data-f=drops]').click()");await js("document.querySelector('#matrad').scrollIntoView({block:'center'})");await sleep(600);pic('2v-rad');await js("document.querySelector('#matrad').click()");await sleep(300);ok(await js("!!document.querySelector('#centrera .cstart')&&document.querySelector('#hittaval [aria-pressed=true]').textContent==='Mät kort'"),'raden på Drops öppnar mätaren');await js("window.bakat()");ok(await js("document.querySelector('nav [aria-current]').dataset.f==='drops'"),'bakåt går tillbaka till Drops');
  await js("document.querySelector('[data-f=jakt]').click()");await js("document.querySelector('#matkort').click()");await sleep(800);pic('2v-centrering');ok(await js("document.querySelectorAll('#centrera input').length===1"),'centreringsmätaren öppnas');
  const tillbaka=async()=>{for(let i=0;i<5&&!topp().startsWith(P);i++){adb('shell','input','keyevent','BACK');await sleep(1500)}if(!topp().startsWith(P)){adb('shell','am','start','-n',P+'/.MainActivity');await sleep(2500)}},gest=async k=>{const i=++id,p=new Promise(r=>wait.set(i,r));ws.send(JSON.stringify({id:i,method:'Runtime.evaluate',params:{expression:k,userGesture:true}}));await p};
  for(const t of['bildväljaren','bildväljaren igen']){await tryck(0);const d=await until(()=>{const a=topp();return a&&!a.startsWith(P)&&a},15000);await sleep(2500);ok(!!d,t+' öppnas: '+d);await tillbaka()}
  // Kameran: först ett nej, sedan ett ja. Säger man nej ska det stå vad man kan göra.
  const knapp="document.querySelector('#centrera .cstart .cgul')";await gest(knapp+'.click()');const fraga=await until(()=>{const a=topp();return/permission/i.test(a)&&a},10000);await sleep(1000);pic('2v-fraga');ok(!!fraga,'telefonen frågar om kameran: '+fraga);await tillbaka();
  ok(await until(()=>js(knapp+"?.textContent==='Tillåt kameran'&&!document.querySelector('.ckam')"),8000),'ett nej till kameran förklaras');
  await gest(knapp+'.click()');await until(()=>!topp().startsWith(P),8000);await sleep(1500);await tillbaka();adb('shell','pm','grant',P,'android.permission.CAMERA');await sleep(800);
  await gest(knapp+'.click()');ok(await until(()=>js("(v=>!!v&&v.videoWidth>0&&!v.paused)(document.querySelector('.ckam video'))"),20000),'kameran visas i appen: '+await js("(v=>v?v.videoWidth+' x '+v.videoHeight:document.querySelector('#centrera').innerText.slice(0,200))(document.querySelector('.ckam video'))"));await sleep(2500);pic('2v-kameran');
  ok(await js("document.querySelector('.ckam canvas').width>300&&/\\S/.test(document.querySelector('.klage').textContent)"),'ramen och rådet visas: '+await js("document.querySelector('.klage').textContent")+', verktyg: '+await js("[...document.querySelectorAll('.kverk button')].filter(b=>!b.hidden).map(b=>b.innerText.trim()).join(' ')"));
  await gest("document.querySelector('.kta').click()");ok(await until(()=>js("!document.querySelector('.ckam')&&/Stämmer kanterna/.test(document.querySelector('#centrera').textContent)"),10000),'bilden tas och går vidare');
  await js("window.bakat()");await sleep(300);await gest(knapp+'.click()');await until(()=>js("!!document.querySelector('.ckam video')"),8000);await sleep(1500);adb('shell','input','keyevent','BACK');await sleep(1200);ok(await js("!document.querySelector('.ckam')&&!!document.querySelector('.cstart')"),'bakåt stänger bara kameran');
  const mat=await js("(()=>{const c=document.createElement('canvas');c.width=900;c.height=1200;const g=c.getContext('2d');g.fillStyle='#202024';g.fillRect(0,0,900,1200);g.fillStyle='#f5d020';g.fillRect(135,160,630,880);g.fillStyle='#2050c0';g.fillRect(165,190,580,820);const d=g.getImageData(0,0,900,1200),q=CENTRERA.prov.hitta(d);if(!q)return 'hittade inget';const r=CENTRERA.prov.rata(d,q),m=CENTRERA.prov.matt(CENTRERA.prov.ram(r),r.width,r.height);return Math.round(m.x)+'/'+Math.round(m.y)})()");ok(mat==='60/50','mätaren räknar rätt i telefonen: '+mat);
  await js("document.querySelector('[data-f=drops]').click()");await sleep(500)}
  // Önskelistan: två hjärtan blir en länk som telefonens egen delningsruta får.
  await js("document.querySelector('[data-f=drops]').click()");await sleep(1200);await js("document.querySelectorAll('#vagg .hjarta')[0].click()");await sleep(900);await js("document.querySelectorAll('#vagg .hjarta')[3].click()");await sleep(900);await js("document.querySelector('#jagade .rhuvud .lank').click()");await sleep(2500);
  ok(await js("(l=>l.length>=2&&l.length===JSON.parse(Telefon.lage()).jakt.length&&l.slice(0,2).every(s=>/kr hos /.test(s.textContent))&&l.every(s=>/\\d\\skr/.test(s.textContent)))([...document.querySelectorAll('#blad .lsaker small')])"),'önskelistan visar det man jagar: '+await js("document.querySelector('#blad .lsaker').innerText.replace(/\\n+/g,' ')"));pic('2t-onskelista');
  await js("document.querySelector('#blad .lknappar button').click()");await sleep(3500);pic('2u-dela');ok(/ChooserActivity|ResolverActivity|intentresolver/i.test(adb('shell','dumpsys','activity','activities')),'delningsrutan öppnas');adb('shell','input','keyevent','BACK');await sleep(1500);adb('shell','input','keyevent','BACK');await sleep(1000);await js("window.stang?.();document.querySelector('#blad').hidden||document.querySelector('#blad .stang').click();Telefon.valjJakt('[]')");await sleep(900);ok(await js("document.querySelector('#blad').hidden&&JSON.parse(Telefon.lage()).jakt.length===0"),'rutan stängd och hjärtana borta igen');
  await js("document.querySelector('[data-f=automater]').click()");ok(await until(()=>js("document.querySelectorAll('#automater .aplats').length>35"),30000),'automaterna visas: '+await js("document.querySelector('#automater .aom')?.innerText.replace(/\\n+/g,' ')"));await sleep(1800);pic('2v-automater');
  ok(await js("!!document.querySelector('#automater .anara h2')&&[...document.querySelectorAll('#automater .alank a')].every(a=>/^https:/.test(a.href))&&/maps\\/dir/.test(document.querySelector('#automater .alank a').href)"),'närmast ligger överst och alla länkar finns: '+await js("document.querySelector('#automater .anara')?.innerText.replace(/\\n+/g,' ').slice(0,110)"));
  await js("document.querySelector('#automater .akartknapp').click()");ok(await until(()=>js("(document.querySelector('#automater .akarta')?.getBoundingClientRect().height||0)>250&&/Dölj/.test(document.querySelector('#automater .akartknapp').textContent)"),8000),'kartan fälls ut');await sleep(3500);pic('2w-karta');await js("document.querySelector('#automater .apunkt.flera').click()");await sleep(1200);ok(await js("/automater (i|runt) /.test(document.querySelector('#automater .atraff h2')?.textContent)"),'kartan går att trycka på: '+await js("document.querySelector('#automater .atraff h2')?.textContent"));
  await js("[...document.querySelectorAll('#automater .alan button')].find(b=>/Hela/.test(b.textContent)).click();document.querySelector('#automater .afack')?.scrollIntoView({block:'center'})");ok(await until(()=>js("[...document.querySelectorAll('#automater .abild img')].filter(i=>i.naturalWidth>40).length>1"),20000),'innehållet i automaterna har riktiga bilder');pic('2x-innehall');
  // Tillbehör: egen lista, egen sökning, och samma korg som korten.
  await js("document.querySelector('[data-f=lager]').click();document.querySelectorAll('#hittaval button')[1].click()");
  ok(await until(()=>js("parseInt(document.querySelector('#tbantal').textContent.replace(/\\D/g,''))>3000"),30000),'tillbehören visas: '+await js("document.querySelector('#tbantal').textContent+'. '+document.querySelector('#tbkollat').textContent"));
  ok(await until(()=>js("[...document.querySelectorAll('#tbhylla img')].filter(i=>i.naturalWidth>40).length>3"),20000),'tillbehören har riktiga bilder');await sleep(1200);pic('2y-tillbehor');
  await js("[...document.querySelectorAll('#tbsorter button')].find(b=>b.textContent==='Akrylboxar').click()");await sleep(2500);pic('2z-akryl');ok(await js("document.querySelectorAll('#tbhylla .kort').length>20"),'akrylboxarna visas för sig: '+await js("document.querySelector('#tbantal').textContent"));
  await js("sokvara.value='toploader';sokvara.oninput()");await sleep(1500);ok(await js("/toploader/i.test(document.querySelector('#tbhylla .kort').innerText)"),'sökningen hittar tillbehör: '+await js("document.querySelector('#hittaval').innerText.replace(/\\n+/g,' ')"));
  await js("document.querySelector('#tbhylla .oppna').click()");await sleep(1800);pic('2za-toploader');ok(await js("document.querySelectorAll('#blad .hos a').length>5&&[...document.querySelectorAll('#blad .hos a')].every(a=>/^https:/.test(a.href))&&!/Jaga/.test(document.querySelector('#blad').textContent)"),'priset jämförs: '+await js("document.querySelector('#blad .kopa').innerText.replace(/\\n+/g,' ')"));
  adb('shell','input','keyevent','BACK');await sleep(600);adb('shell','input','keyevent','BACK');await sleep(600);ok(await js("sokvara.value===''"),'bakåt tömmer sökningen');
  // Korgen: två varor läggs i, summan ska vara varorna plus frakten.
  await js("document.querySelector('[data-f=lager]').click()");await sleep(900);
  for(const i of[0,3]){await js("document.querySelectorAll('#hylla .oppna')["+i+"].click()");await sleep(500);await js("document.querySelector('#blad .ikorg').click()");await sleep(300);if(!i){adb('shell','input','keyevent','BACK');await sleep(700)}}
  await js("document.querySelector('#blad .ikorg').click()");ok(await until(()=>js("!!document.querySelector('.ksumma')"),20000),'korgen räknar: '+await js("document.querySelector('.ksumma')?.innerText.replace(/\\n+/g,' ')"));await sleep(1200);pic('2r-korg');
  ok(await js("document.querySelectorAll('.krad').length===2&&document.querySelector('#korgantal').textContent==='2'&&(localStorage.korgfrakt||'').length>5000"),'båda varorna ligger i korgen och frakten är hämtad');
  await js("[...document.querySelectorAll('#korg button')].find(b=>b.textContent==='Börja handla').click()");await sleep(900);pic('2s-handla');ok(await js("document.querySelectorAll('.kruta .kvara').length===2&&[...document.querySelectorAll('.kvara a')].every(a=>/^https:/.test(a.href))"),'handla visar varorna butik för butik');
  adb('shell','input','keyevent','BACK');await sleep(700);ok(await js("!!document.querySelector('.kpaket')"),'bakåt går till korgen');await js("KORG.lista().forEach(x=>KORG.andra(x.id,0))");
  // Spana på riktigt, mot databasen. Telefonen ställs vid landets nordligaste butik, så att ingen annan störs, och tipset tas bort direkt efteråt.
  await js("document.querySelector('[data-f=spana]').click()");await sleep(3000);pic('2j-spana');
  ok(await js("!document.querySelector('#f-spana').hidden&&!/läses in/.test(document.querySelector('#spanakort').textContent)"),'Spana visas: '+await js("document.querySelector('#spanakort h1').textContent"));
  await js("document.querySelector('#tipsa').click()");ok(await until(()=>{fix();return js("/inte i en butik|Vad ser du/.test(document.querySelector('#blad').textContent)")},40000),'platsen kollas mot butikerna: '+await js("document.querySelector('#bladnamn')?.textContent"));pic('2k-plats');
  const nord=JSON.parse(await js("JSON.stringify(HYLLBUTIKER.split('\\n').map(r=>r.split('|')).sort((a,b)=>b[3]-a[3])[0])")),dit=()=>adb('emu','geo','fix',nord[4],nord[3]);
  for(let i=0;i<4;i++){dit();await sleep(700)}await js("document.querySelector('#blad .stang')?.click();document.querySelector('#tipsa').click()");
  ok(await until(()=>{dit();return js("!!document.querySelector('.hyllval')")},45000),'telefonen vet att den står i '+nord[1]);
  await js("document.querySelector('[data-k=finns]').click();[...document.querySelectorAll('#blad .chips button')].find(b=>b.textContent==='Booster').click()");await sleep(600);pic('2l-tipsa');
  await js("document.querySelector('#skickatips').click()");
  ok(await until(()=>js("JSON.parse(Telefon.tips()).tips.some(t=>t.m&&t.b==='"+nord[0]+"'&&t.l==='finns')"),30000),'tipset sparades och kom tillbaka från databasen: '+await js("document.querySelector('#notis')?.textContent"));await sleep(1500);pic('2m-tack');
  await js("Telefon.angraTips('"+nord[0]+"','pokemon')");
  ok(await until(()=>js("!JSON.parse(Telefon.tips()).tips.some(t=>t.m&&t.b==='"+nord[0]+"')"),30000),'tipset togs bort igen');
  // Samma sak med ett av de nyare kortspelen. Databasen tar emot högst ett tips var tionde sekund.
  await sleep(11000);await js("tipsSvar&&Telefon.tipsa('"+nord[0]+"','palworld','finns','[\"booster\"]')");
  ok(await until(()=>js("JSON.parse(Telefon.tips()).tips.some(t=>t.m&&t.b==='"+nord[0]+"'&&t.s==='palworld')"),30000),'Spana tar emot tips om Palworld');
  await js("Telefon.angraTips('"+nord[0]+"','palworld')");await until(()=>js("!JSON.parse(Telefon.tips()).tips.some(t=>t.m&&t.b==='"+nord[0]+"')"),30000);
  adb('shell','am','start','-n',P+'/.MainActivity','--es','flik','lager');ok(await until(()=>js("!document.querySelector('#f-lager').hidden"),8000),'en notis kan öppna rätt flik');
  await js("document.querySelector('[data-f=jakt]').click()");await sleep(500);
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
  // Prislarmen sätts här, för när provet blir root bryts kopplingen till sidan.
  adb('shell','am','start','-n',P+'/.MainActivity');await sleep(2500);await js("Telefon.valjJakt(JSON.stringify(['prov etb <1500','prov booster box <1500']))");await sleep(1500);adb('shell','input','keyevent','HOME');await sleep(1500);
  // Låtsas att servern väcker telefonen, med appen i bakgrunden. Bara systemet får göra det, därför root.
  const innan=antal();adb('root');await sleep(4000);adb('wait-for-device');adb('shell','input','keyevent','HOME');await sleep(1500);
  adb('shell','am','broadcast','-a','com.google.android.c2dm.intent.RECEIVE','-n',P+'/com.google.firebase.iid.FirebaseInstanceIdReceiver','--es','google.message_id','prov1','--es','nytt','1');
  ok(await until(()=>antal()>innan,20000),'servern kan väcka appen');await sleep(5000);
  ok(!adb('logcat','-d','-s','Packtown').includes('Kunde inte hämta larm'),'larmen hämtas när den väcks');
  // Prislarmet: fem påhittade sänkningar på grenen prov, bara den första ska plinga. De andra är för dyra, redan billigare någonstans, i fel spel eller i fel stad.
  adb('shell','am','broadcast','-a','com.google.android.c2dm.intent.RECEIVE','-n',P+'/com.google.firebase.iid.FirebaseInstanceIdReceiver','--es','google.message_id','prov2','--es','pris','1','--es','sha','0a59de4e0b813789d9390dc5e18664df9695ecf9');
  const prisnot=()=>[...new Set([...adb('shell','dumpsys','notification','--noredact').matchAll(/android\.title=String \((Prislarm[^)]*)\)/g)].map(m=>m[1].replace(/\s/g,' ')))];
  ok(await until(()=>prisnot().length,25000),'prislarmet plingar: '+prisnot());await sleep(2500);ok(prisnot().length===1&&prisnot()[0]==='Prislarm: nu 1 450 kr','bara den sänkning man väntar på larmar');
  adb('shell','cmd','statusbar','expand-notifications');await sleep(2000);pic('3b-prislarm');adb('shell','cmd','statusbar','collapse');
  // Ett enstaka nätfel i telefonen är inget fel i appen. Två i rad är det.
  const tf=()=>adb('logcat','-d','-s','Packtown').split('\n'),fel=()=>tf().filter(l=>/Kunde inte hämta tips/.test(l)).length,f0=fel();let gick=!f0;
  if(f0){console.log(tf().slice(-25).join('\n').slice(0,2500));adb('shell','am','start','-n',P+'/.MainActivity');await sleep(15000);gick=fel()===f0}ok(gick,'tipsen hämtas');
}catch(e){ok(false,String(e?.stack||e));try{pic('fel')}catch{}}
const rader=adb('logcat','-d').split('\n').filter(l=>/AndroidRuntime/.test(l)),vara=new Set(rader.filter(l=>/Process: com\.egmt\.packtown/.test(l)).map(l=>l.trim().split(/\s+/)[2]));
const crash=rader.filter(l=>vara.has(l.trim().split(/\s+/)[2])||/at com\.egmt/.test(l)).slice(0,15);
ok(!crash.length,'inga krascher'+(crash.length?'\n'+crash.join('\n'):''));
process.exit(bad?1:0);
