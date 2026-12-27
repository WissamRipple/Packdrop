// Jämför korgens uträkning med att prova alla sätt att dela upp köpet. node tester/korg.cjs
global.window={};const path=require('path');const K=require(path.join(__dirname,'../docs/korg.js'));
let s=7;const R=()=>{s=s+0x6D2B79F5|0;let t=Math.imul(s^s>>>15,1|s);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296},hel=(a,b)=>a+Math.floor(R()*(b-a+1));
const vikt=(f,x)=>{const k=K.fraktFor(f,x);return k==null?149:k+(f.minst&&k?20:0)};
const alla=(rader,F)=>{let bast=Infinity;const val=[];const ga=(i,m)=>{if(i===rader.length){let t=0;for(const[b,x]of m)t+=x+vikt(F[b],x);if(t<bast)bast=t;return}for(const e of rader[i].erb){const n=new Map(m);n.set(e.butik,(n.get(e.butik)||0)+e.kr*rader[i].antal);ga(i+1,n)}};ga(0,new Map());return bast};
const varde=(b,F)=>b.paket.reduce((t,p)=>t+p.varor+vikt(F[p.butik],p.varor),0);
let fel=0,prov=0,sam=0;for(let t=0;t<4000;t++){const nb=hel(1,7),n=hel(1,6),F={};for(let b=0;b<nb;b++){const r=R();if(r<.1)continue;const k=hel(29,99),g=hel(5,30)*100;F['B'+b]=r<.2?{steg:[[0,null],[g,0]]}:r<.3?{steg:[[0,99],[500,79],[1000,59],[1500,39],[2000,0]]}:r<.4?{steg:[[0,k]],minst:true}:{steg:[[0,k],[g,0]]}}
 const rader=[];for(let i=0;i<n;i++){const bas=hel(3,120)*10,erb=[];for(let b=0;b<nb;b++)if(R()<.6)erb.push({butik:'B'+b,kr:Math.round(bas*(.9+R()*.4))});if(!erb.length)erb.push({butik:'B0',kr:bas});rader.push({id:i,antal:R()<.2?hel(2,4):1,erb})}
 const r=K.rakna(rader,F);prov++;const facit=alla(rader,F),v=r?varde(r.bast,F):Infinity;if(r&&r.bast.paket.reduce((a,p)=>a+p.rader.length,0)!==n){console.log('saknar varor',t);fel++}
 if(r&&Math.abs(r.bast.summa-r.bast.paket.reduce((a,p)=>a+p.varor+(p.frakt||0),0))>.01){console.log('summan fel',t);fel++}
 if(Math.abs(v-facit)>.01){sam++;if(v>facit*1.01+1||v<facit-.01){fel++;if(fel<6)console.log('sämre än facit',t,'n',n,v,facit)}}}
console.log(`${prov} köp provade, ${prov-sam} exakt billigast, ${sam} nästan (högst 1 % ifrån), ${fel} fel`);
// Fart med riktigt många butiker
const F={},rader=[];for(let b=0;b<110;b++)F['B'+b]={steg:[[0,hel(29,99)],[hel(5,30)*100,0]]};for(let i=0;i<12;i++){const bas=hel(5,150)*10;rader.push({id:i,antal:1,erb:[...Array(110)].map((_,b)=>({butik:'B'+b,kr:Math.round(bas*(.9+R()*.4))})).filter(()=>R()<.25)})}
const t0=process.hrtime.bigint();const r=K.rakna(rader,F);console.log('12 varor, 110 butiker:',Number(process.hrtime.bigint()-t0)/1e6|0,'ms,',r.bast.paket.length,'paket');process.exit(fel?1:0);
