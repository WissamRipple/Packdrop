// Provar Play-versionen, som inte går att styra inifrån, och annonserna med Googles egna provannonser.
import{execFileSync as x}from'node:child_process';
import{existsSync,mkdirSync,writeFileSync}from'node:fs';
const P='com.egmt.packtown',sleep=t=>new Promise(r=>setTimeout(r,t));
const adb=(...a)=>x('adb',a,{encoding:'utf8',maxBuffer:5e7});
mkdirSync('bilder',{recursive:true});let bad=0;const logg=[];
const pic=n=>writeFileSync(`bilder/${n}.png`,x('adb',['exec-out','screencap','-p'],{maxBuffer:5e7}));
const ok=(b,t)=>{const r=(b?'OK   ':'FEL  ')+t;console.log(r);logg.push(r);writeFileSync('bilder/prov-play.txt',logg.join('\n'));if(!b)bad++};
const until=async(f,ms)=>{for(const e=Date.now()+ms;Date.now()<e;await sleep(1500)){try{const v=await f();if(v)return v}catch{}}return null};
const skarm=()=>{adb('shell','uiautomator','dump','/sdcard/u.xml');return adb('shell','cat','/sdcard/u.xml')};
const tryck=async(re,ms=40000)=>{const m=await until(()=>[...skarm().matchAll(/<node [^>]*>/g)].map(n=>n[0]).filter(n=>re.test((n.match(/ text="([^"]*)"/)||[])[1]||'')||re.test((n.match(/content-desc="([^"]*)"/)||[])[1]||'')).at(-1)?.match(/bounds="\[(\d+),(\d+)\]\[(\d+),(\d+)\]"/),ms);
  if(!m)return false;adb('shell','input','tap',String((+m[1]+ +m[3])>>1),String((+m[2]+ +m[4])>>1));return true};
// Bara krascher i vår app. Emulatorns eget verktyg för att läsa skärmen (uiautomator) kan också krascha.
const krasch=()=>{const l=adb('logcat','-d').split('\n').filter(l=>/AndroidRuntime/.test(l)),vara=new Set(l.filter(x=>/Process: com\.egmt\.packtown/.test(x)).map(x=>x.trim().split(/\s+/)[2]));return l.filter(x=>vara.has(x.trim().split(/\s+/)[2])||/at com\.egmt/.test(x)).slice(0,12)};
const ny=async apk=>{try{adb('uninstall',P)}catch{}adb('install','-r',apk);adb('shell','pm','grant',P,'android.permission.POST_NOTIFICATIONS');adb('logcat','-c');adb('shell','am','start','-W','-n',P+'/.MainActivity');await sleep(4000)};
try{
  if(existsSync('play.apk')){
    await ny('play.apk');ok(await tryck(/^Göteborg/),'Play-versionen startar och en stad går att välja');
    ok(await until(()=>/Senaste drops/.test(skarm()),40000),'Play-versionen visar larmen');await sleep(5000);pic('5-play');
    ok(!/Ny version av Packtown/.test(skarm()),'Play-versionen ber ingen ladda ner från nätet');
    const k=krasch();ok(!k.length,'Play-versionen kraschar inte'+(k.length?'\n'+k.join('\n'):''));
  }
  await ny('prov.apk');await tryck(/^Göteborg/);await sleep(6000);
  adb('shell','input','keyevent','HOME');await sleep(1500);adb('shell','am','start','-W','-n',P+'/.MainActivity');
  const fragan=await until(()=>/onsent|amtycke/.test(skarm()),45000);await sleep(2500);pic('6-samtycke');
  ok(fragan,'samtyckesfrågan visas i EU');
  ok(!adb('logcat','-d','-s','Packtown').includes('Annonsen visas'),'ingen annons innan man svarat');
  ok(await tryck(/^(Consent|Samtyck|Godkänn|Tillåt)/i,15000),'det går att svara');
  ok(await until(()=>adb('logcat','-d','-s','Packtown').includes('Annonsen visas'),90000),'annonsen visas efter svaret');await sleep(4000);pic('7-annons');
  await tryck(/^Min jakt$/,8000);await sleep(1500);adb('shell','input','swipe','500','1700','500','200','250');adb('shell','input','swipe','500','1700','500','200','250');await sleep(500);
  for(let i=0;i<8;i++)adb('shell','input','swipe','500','1600','500','200','120');await sleep(1500);pic('8-annonsval');ok(/Annonsval/.test(skarm()),'annonsvalet går att ändra');
}catch(e){ok(false,String(e?.stack||e));try{pic('fel-play')}catch{}}
writeFileSync('bilder/play-logg.txt',adb('logcat','-d').split('\n').filter(l=>/ Packtown|Ads  |UserMessaging|AndroidRuntime/.test(l)).slice(-150).join('\n'));
const k=krasch();ok(!k.length,'inga krascher'+(k.length?'\n'+k.join('\n'):''));
process.exit(bad?1:0);
