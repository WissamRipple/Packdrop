// Gör en kalenderfil för varje släpp med datum: node vakt/kalender.mjs <forbok.json> <docs/slapp>
// iPhone öppnar en färdig fil på hemsidan direkt i kalendern. Alla andra får sin fil gjord i webbläsaren, av samma kod i docs/forboka.js.
import{readFileSync,writeFileSync,mkdirSync,readdirSync,rmSync,existsSync}from'node:fs';
import vm from'node:vm';
const[,,data,ut]=process.argv,rot=new URL('../docs/',import.meta.url),las=f=>readFileSync(new URL(f,rot),'utf8');
globalThis.window=globalThis;vm.runInThisContext(las('forboka.js'));
const SPEL=JSON.parse(las('lager/lager.js').match(/const SPEL=(\{"pokemon".*?\})/)[1]),slapp=FORBOK.slappen(JSON.parse(readFileSync(data,'utf8')),SPEL);
if(!slapp.length)throw Error('inga släpp med datum, rör inget');
mkdirSync(ut,{recursive:true});const filer=slapp.map(s=>s.fil).sort();
for(const f of readdirSync(ut))if(f.endsWith('.ics')&&!filer.includes(f))rmSync(ut+'/'+f);
// Samma tidsstämpel varje gång, annars skulle varje fil ändras varje dag.
for(const s of slapp)writeFileSync(ut+'/'+s.fil,FORBOK.ics(s,Date.UTC(2026,11,28)));
writeFileSync(ut+'/index.json',JSON.stringify(filer)+'\n');console.log(filer.length+' släpp',filer.join(' '));
