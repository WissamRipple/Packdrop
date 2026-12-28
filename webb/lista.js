// Önskelistan: det man hjärtmärkt blir en länk att skicka till andra. Samma fil används på hemsidan och i appen.
// Hela listan ligger efter # i länken. Den delen skickar webbläsaren aldrig vidare, så inget sparas hos oss.
window.LISTA=(()=>{
const ADRESS='https://packtown.se/lista/#',MAX=40;
const el=(t,x,f,k)=>{const e=document.createElement(t);if(x!=null&&x!=='')e.textContent=x;if(k)e.className=k;f&&f.append(e);return e};
const minns=(k,v)=>{try{if(v===undefined)return JSON.parse(localStorage.getItem(k));localStorage.setItem(k,JSON.stringify(v))}catch{return null}};
// Bara bokstäver, siffror, _ . - % och ~ i länken, så att den överlever sms och chattar. Mellanslag blir _ och | blir punkt.
const koda=t=>encodeURIComponent(t.replace(/~/g,'-')).replace(/[!'()*._~]/g,c=>'%'+c.charCodeAt(0).toString(16).toUpperCase()).replace(/%20/g,'_').replace(/%7C/g,'.');
const avkoda=t=>{try{return decodeURIComponent(t.replace(/_/g,' ').replace(/\./g,'|'))}catch{return''}};
const namnet=t=>String(t||'').replace(/[^\p{L}\p{M}\p{N} .&-]/gu,'').replace(/\s+/g,' ').trim().slice(0,20).trim();
// Texten kommer från en länk som vem som helst kan ha skrivit. Adresser och telefonnummer hör inte hemma i ett varunamn.
const varunamn=t=>String(t||'').replace(/[\p{C}<>]/gu,' ').replace(/(https?:|www\.)\S*|\d{6,}/gi,'').replace(/\s+/g,' ').trim().slice(0,90);

// En sak är {t:'n',v:nyckel} när flera butiker har samma vara, {t:'v',id,v:namn} för en enda butiks vara, eller {t:'s',v:sökord}, till exempel ett helt set.
const lank=(vem,saker)=>{const n=namnet(vem);return ADRESS+(n?'namn='+koda(n)+'&':'')+'lista='+saker.slice(0,MAX).map(x=>x.t+(x.t==='v'?koda(x.id||'')+'.':'')+koda(x.v)).join('~')};
const las=hash=>{const q={};for(const d of String(hash||'').replace(/^#/,'').split('&')){const i=d.indexOf('=');if(i>0&&!(d.slice(0,i)in q))q[d.slice(0,i)]=d.slice(i+1)}
  if(!('lista'in q))return null;const saker=[],sett=new Set();
  for(const d of q.lista.split(/~|%7E/i).slice(0,MAX)){const t=d[0],r=avkoda(d.slice(1));let x=null;if(t==='n'){const v=r.slice(0,140);if(/^[^|]+\|[a-z]*\|/.test(v))x={t,v}}else if(t==='v'){const i=r.indexOf('|'),id=r.slice(0,i),v=varunamn(r.slice(i+1));if(i>=0&&/^[a-z0-9]{0,14}$/.test(id)&&(v||id))x={t,id,v}}else if(t==='s'){const v=varunamn(r);if(v)x={t,v}}
    const k=x&&JSON.stringify(x);if(x&&!sett.has(k)){sett.add(k);saker.push(x)}}
  return{namn:namnet(avkoda(q.namn||'')),saker}};
const rubrik=vem=>{const n=namnet(vem);return n?n+(/[sxz]$/i.test(n)?'':'s')+' önskelista':'Önskelista'};

const CSS=`.lruta{--yta:#1b1a17;--linje:#3a3832;--dov:#bdb8aa;--gul:#ffd500}.lruta label.lvem{display:block;font-weight:700}.lruta label.lvem span{font-weight:400;color:var(--dov)}
.lruta input[type=text]{display:block;width:100%;max-width:420px;min-height:52px;margin-top:8px;padding:0 14px;border:2px solid var(--linje);border-radius:12px;background:#000;color:#fff;font:inherit;font-size:17px;box-sizing:border-box}
.lsaker{list-style:none;margin:18px 0 0;padding:0}.lsaker label{display:grid;grid-template-columns:28px 56px minmax(0,1fr);gap:12px;align-items:center;min-height:72px;padding:8px 0;border-top:1px solid var(--linje);cursor:pointer}.lsaker li:last-child label{border-bottom:1px solid var(--linje)}
.lruta .lsaker input{appearance:none;-webkit-appearance:none;width:28px;height:28px;min-height:0;margin:0;padding:0;border:2px solid var(--dov);border-radius:8px;background:none;cursor:pointer}.lruta .lsaker input:checked{border-color:var(--gul);background:var(--gul) url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24'%3E%3Cpath d='M5 12.500l4.500 4.500L19 7.500' fill='none' stroke='%23000' stroke-width='3.500' stroke-linecap='round' stroke-linejoin='round'/%3E%3C/svg%3E") center/24px no-repeat}
.lruta :focus-visible{outline:3px solid #fff;outline-offset:3px}
.lsaker .lbild{width:56px;height:56px;border-radius:10px;overflow:hidden;display:grid;place-items:center;background:#2a2822;color:var(--dov);font:400 12px/1.1 Anton,"Arial Narrow",sans-serif;text-align:center;padding:0;aspect-ratio:auto;border:0}.lsaker .lbild img{width:100%;height:100%;object-fit:contain;padding:4px;box-sizing:border-box;background:#fff}
.lsaker b{display:block;font-weight:500;font-size:16px;line-height:1.3}.lsaker small{display:block;color:var(--dov);font-size:14px;margin-top:2px}
.lknappar{display:flex;flex-wrap:wrap;gap:10px;margin-top:20px}.lknappar button{flex:1 1 180px;max-width:340px;min-height:54px;padding:0 20px;border:2px solid var(--gul);border-radius:12px;background:var(--gul);color:#000;font:inherit;font-weight:700;text-align:center;cursor:pointer}.lknappar button+button{background:none;color:var(--gul)}.lknappar button:disabled{background:var(--linje);border-color:var(--linje);color:var(--dov);cursor:default}
.lruta .lfin{color:var(--dov);font-size:14px;line-height:1.5;margin:14px 0 0;max-width:44em}`;
const stil=()=>{if(!document.getElementById('listacss')){const s=el('style',CSS,document.head);s.id='listacss'}};
// Rutan där man väljer vad som ska vara med och skriver vems listan är. saker: [{sak,namn,under,bild(far)}]
const ruta=(far,{saker,dela,kopiera})=>{stil();const r=el('div','',far,'lruta'),l=el('label','Vems lista är det? ',r,'lvem');el('span','Förnamnet räcker, eller hoppa över.',l);const n=el('input','',l);n.type='text';n.maxLength=20;n.autocomplete='off';n.placeholder='Förnamn';n.value=namnet(minns('listnamn'));n.enterKeyHint='done';
  const u=el('ul','',r,'lsaker'),val=[];for(const x of saker.slice(0,60)){const b=el('label','',el('li','',u)),i=el('input','',b);i.type='checkbox';i.checked=val.length<MAX;x.bild(el('span','',b,'lbild'));const d=el('span','',b);el('b',x.namn,d);if(x.under)el('small',x.under,d);val.push([i,x.sak]);i.onchange=()=>rakna()}
  const k=el('div','',r,'lknappar'),a=el('button','',k),c=kopiera&&el('button','Kopiera länken',k);a.type='button';if(c)c.type='button';
  const valda=()=>val.filter(([i])=>i.checked).map(([,s])=>s),rakna=()=>{const m=valda().length;a.disabled=!m||m>MAX;if(c)c.disabled=a.disabled;a.textContent=m>MAX?`Välj högst ${MAX} saker`:m?`Dela listan (${m})`:'Välj något först'};rakna();
  const skicka=gor=>()=>{const vem=namnet(n.value);minns('listnamn',vem);gor({url:lank(vem,valda()),rubrik:rubrik(vem),text:`${rubrik(vem)}. Se var allt finns och vad som är billigast:`})};a.onclick=skicka(dela);if(c)c.onclick=skicka(kopiera);n.onkeydown=e=>{if(e.key==='Enter')n.blur()};
  el('p','Listan ligger i själva länken och sparas inte hos Packtown. Alla som får länken kan se den. Ändrar du dina hjärtan får du dela en ny länk.',r,'lfin');return r};
return{lank,las,rubrik,ruta,MAX}})();
