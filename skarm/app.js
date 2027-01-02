const TYPER=[['booster','Booster'],['etb','Elite Trainer Box'],['display','Booster box'],['ovrigt','Boxar och lekar']];
const SPEL={pokemon:'Pokémon',onepiece:'One Piece',weiss:'Weiss Schwarz',magic:'Magic',lorcana:'Lorcana',yugioh:'Yu-Gi-Oh!',riftbound:'Riftbound',starwars:'Star Wars Unlimited',digimon:'Digimon',dragonball:'Dragon Ball',gundam:'Gundam',fab:'Flesh and Blood',finalfantasy:'Final Fantasy',unionarena:'Union Arena',palworld:'Palworld',naruto:'Naruto',cyberpunk:'Cyberpunk',ovriga:'Fler kortspel',hockey:'Hockeykort',fotboll:'Fotbollskort',sport:'Andra sportkort'},TIPSSPEL=Object.keys(SPEL);
const SPRAK={en:'Engelska',ja:'Japanska',zh:'Kinesiska',ko:'Koreanska'};
const FORM={upc:'Ultra-Premium Collection',pack:'Booster',etb:'Elite Trainer Box',pcetb:'Pokémon Center Elite Trainer Box',bundle:'Booster Bundle',box:'Booster Box',case:'Booster Box Case',halva:'Half Booster Box',trepack:'3-pack',check:'Checklane',slim:'Slim Booster',sleeved:'Sleeved Booster'};
const SERIER=['Mega Evolution','Scarlet & Violet','Sword & Shield','Sun & Moon'];
const FORSLAG={pokemon:['Prismatic Evolutions','151','30th Celebration','Delta Reign','Pitch Black','Destined Rivals'],onepiece:["OP-17 The World's Strongest Warriors",'OP-18 The Dominance of God','OP-16 The Time of Battle']};
const $=i=>document.getElementById(i);
const el=(t,text,far,klass)=>{const e=document.createElement(t);if(text)e.textContent=text;if(klass)e.className=klass;far?.append(e);return e};
const tusen=k=>String(Math.round(k)).replace(/\B(?=(\d{3})+$)/g,'\u00a0'),kronor=k=>tusen(k)+'\u00a0kr';
const st=(n,en,fl)=>`${n} ${n===1?en:fl}`;
const minne=(k,v)=>{if(window.Telefon?.webb)k='app.'+k;try{if(v===undefined)return JSON.parse(localStorage.getItem(k));localStorage.setItem(k,JSON.stringify(v))}catch{return null}};
// Samma korta id som på packtown.se, så att en länk härifrån öppnar rätt vara där.
const hemsideid=t=>{let a=3735928559,b=1103547991;for(let i=0;i<t.length;i++){const c=t.charCodeAt(i);a=Math.imul(a^c,2654435761);b=Math.imul(b^c,1597334677)}return(4294967296*(2097151&b)+(a>>>0)).toString(36)};
// Samma jämförelse som telefonen gör (Larm.java): alla ord ska finnas i namnet, stora bokstäver och accenter spelar ingen roll.
const enkel=t=>t.normalize('NFD').replace(/[\p{M}'’‘´`]/gu,'').toLowerCase();
// Butikerna skriver ut hela namnet, vi andra säger UPC och ETB. Samma lista finns i Jakt.java och på hemsidan.
const ALIAS=[[/\bnba\b|basketball/,'basket nba'],[/\bnfl\b|topps.* football/,'nfl amerikansk'],[/formula ?(1|one)|\bf1\b/,'f1 formel 1 formula 1'],[/ultra[ -]?premium/,'upc'],[/\bupc\b/,'ultra premium ultra-premium collection'],[/elite trainer/,'etb'],[/\betb\b/,'elite trainer box'],[/super[ -]?premium/,'spc'],[/booster (box|display)/,'booster box display'],[/30th celebration/,'30th anniversary 30 ar jubileum'],[/^celebrations|25th anniversary/,'25th anniversary celebrations'],
  [/(?=.*30th)(?=.*(ultra|upc)).*espeon/,'day'],[/(?=.*30th)(?=.*(ultra|upc)).*umbreon/,'night'],[/(?=.*30th)(?=.*(ultra|upc)).*\bday\b/,'espeon'],[/(?=.*30th)(?=.*(ultra|upc)).*\bnight\b/,'umbreon']];
const SPORTORD={hockey:' sportkort ishockey nhl shl',fotboll:' sportkort soccer',sport:' sportkort'};
const medAlias=n=>ALIAS.reduce((s,[m,ord])=>m.test(n)?s+' '+ord:s,n);
const passar=(namn,ord)=>{const n=medAlias(enkel(namn));return enkel(ord).trim().split(/\s+/).every(o=>n.includes(o))};
const krFor=v=>v.kr||+String(v.pris||'').replace(/[.,]\d{1,2}(?!\d)/,'').replace(/\D/g,'')||0;
// En jakt är ord, "@set" eller "=exakt vara", med eller utan högsta pris: "prismatic <1500"
const delaJakt=j=>{const m=/^(.*?)\s*<\s*(\d+)$/.exec(j);return m?{vad:m[1],tak:+m[2]}:{vad:j,tak:0}};
const jagarV=(v,j)=>{const{vad,tak}=delaJakt(j),kr=krFor(v);if(tak&&kr>tak)return false;
  return vad[0]==='='?v.nyckel===vad.slice(1):vad[0]==='@'?v.set===vad.slice(1)||passar(v.namn,vad.slice(1)):passar(v.namn,vad)};
const nyckelnamn=n=>{const[set,,form,...rest]=n.split('|');return`${set} ${FORM[form]||''}${rest.length?' '+rest.join(' '):''}`.trim()};
const jaktnamn=vad=>{if(vad[0]==='@')return vad.slice(1);if(vad[0]!=='=')return vad;const n=vad.slice(1);return nyckelnamn(n)+', '+(SPRAK[n.split('|')[1]]||'').toLowerCase()};

//RIT
// Loggan: svart boosterpaket med namnet i gult, samma som på TikTok. Ordbilden används där namnet står på en rad.
const PASE='<svg viewBox="196 116 688 848" aria-hidden="true"><path d="M210 148.8L232 129L254 148.8L276 129L298 148.8L320 129L342 148.8L364 129L386 148.8L408 129L430 148.8L452 129L474 148.8L496 129L518 148.8L540 129L562 148.8L584 129L606 148.8L628 129L650 148.8L672 129L694 148.8L716 129L738 148.8L760 129L782 148.8L804 129L826 148.8L848 129L870 148.8Q881.88 540 870 931.2L848 951L826 931.2L804 951L782 931.2L760 951L738 931.2L716 951L694 931.2L672 951L650 931.2L628 951L606 931.2L584 951L562 931.2L540 951L518 931.2L496 951L474 931.2L452 951L430 931.2L408 951L386 931.2L364 951L342 931.2L320 951L298 931.2L276 951L254 931.2L232 951L210 931.2Q198.12 540 210 148.8z" fill="#0b0a08"/><path d="M404 578h52v222h-52z" fill="#e3170a"/><path d="M254 529.48V252.52H323.83Q345.75 252.52 358.59 262.75Q371.43 272.98 376.99 291.86Q382.55 310.74 382.55 336.87Q382.55 362.04 377.89 380.69Q373.24 399.34 361.3 409.57Q349.36 419.8 327.43 419.8H305.96V529.48ZM305.96 370.07H308.96Q323.68 370.07 326.98 361.42Q330.29 352.76 330.29 335.92Q330.29 320.19 327.06 311.61Q323.83 303.03 311.82 303.03H305.96ZM387.5 529.48 413.03 252.52H502.68L527.76 529.48H477.75L474 484.79H442.16L438.86 529.48ZM445.92 440.57H469.95L458.38 299.73H455.98ZM605.55 532Q576.87 532 559.37 513.27Q541.88 494.55 541.88 460.87V333.09Q541.88 292.8 557.12 271.4Q572.36 250 606.75 250Q625.52 250 640.16 257.24Q654.81 264.48 663.22 278.88Q671.62 293.28 671.62 315.15V362.99H619.06V322.07Q619.06 309.64 616.06 305.31Q613.06 300.99 606.75 300.99Q599.39 300.99 596.84 306.57Q594.29 312.16 594.29 321.44V460.08Q594.29 471.57 597.52 476.29Q600.74 481.01 606.75 481.01Q613.51 481.01 616.29 475.19Q619.06 469.37 619.06 460.08V410.2H672.23V462.6Q672.23 499.11 654.66 515.56Q637.09 532 605.55 532ZM689.8 529.48V252.52H742.05V363.46L766.68 252.52H819.84L790.26 379.35L826 529.48H771.19L742.35 395.41V529.48ZM282.56 827.48V603.71H254V550.52H359.22V603.71H330.66V827.48ZM430 830Q401.17 830 385.93 809.94Q370.7 789.87 370.7 751.95V620.39Q370.7 584.82 385.8 566.41Q400.9 548 430 548Q459.11 548 474.21 566.41Q489.3 584.82 489.3 620.39V751.95Q489.3 789.87 474.07 809.94Q458.83 830 430 830ZM430.41 779.01Q441.34 779.01 441.34 754.62V619.44Q441.34 598.99 430.68 598.99Q418.66 598.99 418.66 619.92V754.94Q418.66 767.84 421.39 773.43Q424.12 779.01 430.41 779.01ZM527.57 827.48 501.74 550.52H548.75L562 725.35L575.53 550.52H620.35L633.19 725.35L646.04 550.52H693.59L667.36 827.48H609.69L597.67 694.19L586.19 827.48ZM707.94 827.48V550.52H757.4L779.54 683.18V550.52H826V827.48H778.99L754.94 689V827.48Z" fill="#ffd500"/><path d="M210 189h660v4h-660zM210 887h660v4h-660z" fill="#8f7a10"/></svg>';
const ordbild=f=>`<svg viewBox="0 0 860 200" role="img" aria-label="Packtown"><path d="M536.31 20h24.08v160h-24.08z" fill="#e3170a"/><path d="M0 198.21V1.79H50.01Q65.71 1.79 74.9 9.04Q84.1 16.29 88.08 29.69Q92.05 43.08 92.05 61.61Q92.05 79.46 88.72 92.69Q85.39 105.92 76.84 113.17Q68.29 120.42 52.59 120.42H37.21V198.21ZM37.21 85.16H39.36Q49.9 85.16 52.26 79.02Q54.63 72.88 54.63 60.94Q54.63 49.78 52.32 43.69Q50.01 37.61 41.4 37.61H37.21ZM95.6 198.21 113.89 1.79H178.09L196.05 198.21H160.24L157.55 166.52H134.75L132.38 198.21ZM137.44 135.16H154.64L146.36 35.27H144.64ZM251.75 200Q231.21 200 218.68 186.72Q206.15 173.44 206.15 149.55V58.93Q206.15 30.36 217.07 15.18Q227.99 0 252.61 0Q266.05 0 276.54 5.13Q287.02 10.27 293.05 20.48Q299.07 30.69 299.07 46.21V80.13H261.43V51.12Q261.43 42.3 259.28 39.23Q257.13 36.16 252.61 36.16Q247.34 36.16 245.51 40.12Q243.69 44.08 243.69 50.67V149Q243.69 157.14 246 160.49Q248.31 163.84 252.61 163.84Q257.45 163.84 259.44 159.71Q261.43 155.58 261.43 149V113.62H299.5V150.78Q299.5 176.67 286.92 188.34Q274.34 200 251.75 200ZM312.08 198.21V1.79H349.51V80.47L367.14 1.79H405.21L384.03 91.74L409.62 198.21H370.37L349.72 103.12V198.21ZM432.31 198.21V39.51H409.84V1.79H492.64V39.51H470.17V198.21ZM548.35 200Q525.66 200 513.67 185.77Q501.68 171.54 501.68 144.64V51.34Q501.68 26.12 513.56 13.06Q525.44 0 548.35 0Q571.25 0 583.14 13.06Q595.02 26.12 595.02 51.34V144.64Q595.02 171.54 583.03 185.77Q571.04 200 548.35 200ZM548.67 163.84Q557.27 163.84 557.27 146.54V50.67Q557.27 36.16 548.89 36.16Q539.42 36.16 539.42 51V146.76Q539.42 155.92 541.57 159.88Q543.72 163.84 548.67 163.84ZM625.13 198.21 604.81 1.79H641.8L652.23 125.78L662.88 1.79H698.15L708.26 125.78L718.37 1.79H755.79L735.15 198.21H689.76L680.3 103.68L671.27 198.21ZM767.09 198.21V1.79H806.01L823.44 95.87V1.79H860V198.21H823.01L804.08 100V198.21Z" fill="${f}"/></svg>`;
for(const e of document.querySelectorAll('[data-marke]'))e.innerHTML=ordbild(e.dataset.marke);
// Bara butikernas riktiga produktbilder. Laddar inte en bild provas nästa butiks bild på samma vara, annars står namnet där.
const bilder=x=>[...new Set((x?.alla||[x]).map(v=>v?.bild).filter(b=>/^https:/.test(b||'')))].sort((a,b)=>/shopify/.test(b)-/shopify/.test(a));
const TEXT={etb:'ETB',display:'Booster box',booster:'Booster',ovrigt:'Box'};
const foto=(x,far,slut)=>{const kvar=bilder(x),prova=()=>{const u=kvar.shift();far.textContent='';if(!u){el('div',x?.set&&!SERIER.includes(x.set)?x.set:TEXT[x?.typ||x?.v?.typ]||'',far,'ord');return slut?.()}
  const i=new Image();i.className='foto';i.alt='';i.loading='lazy';i.decoding='async';i.onload=()=>i.naturalWidth>40?i.classList.add('klar'):prova();i.onerror=prova;i.src=u;far.append(i)};prova();return far};
// Tre varor i en hög, den viktigaste överst
const hog=(far,x,sidor)=>{far.textContent='';sidor.slice(0,2).forEach((p,i)=>{const y=el('div','',far,'yta '+'vh'[i]);foto(p,y,()=>y.remove())});foto(x,el('div','',far,'yta m'))};

// ---- I appen svarar telefonen. I webbläsaren visas exempel. ----
const T=window.Telefon||(()=>{
  const nu=Date.now(),m=6e4,stat={stad:'',typer:'',spel:'pokemon,onepiece',spana:true,tips:true,nat:true,jakt:[],jaktBara:false,tyst:true};
  const NAT=['Coolcard','MTGbutiken',"Dragon's Lair",'Tcgstore','Mystery Shack','Speltrollet','Shinycards','MaxGaming','Kortarkivet','PokeTalk'];
  const v=(namn,typ,kr,butik,nyckel='')=>({namn,typ,kr,pris:kronor(kr),butik,url:'https://example.com/'+encodeURIComponent(butik+namn),nat:butik!=='Åhléns',stader:butik==='Åhléns'?['Göteborg','Malmö','Stockholm']:FINNS[butik]||[],set:nyckel.split('|')[0],sprak:nyckel.split('|')[1]||'',nyckel,jfr:nyckel?1:0});
  const varor=[];for(const[set,sp,form,typ,kr]of[['Delta Reign','en','pack','booster',84],['Pitch Black','en','pack','booster',86],['Destined Rivals','en','pack','booster',139],['Prismatic Evolutions','en','pack','booster',209],['Journey Together','en','pack','booster',89],['Storm Emeralda','ja','pack','booster',49],['Delta Reign','en','etb','etb',999],['Destined Rivals','en','etb','etb',1449],['30th Celebration','en','etb','etb',1749],['Prismatic Evolutions','en','etb','etb',1999],['Pitch Black','en','bundle','booster',549],['Ascended Heroes','en','bundle','booster',1249],['Storm Emeralda','ja','box','display',1299],['Mega Brave','ja','box','display',1090],['Delta Reign','en','box','display',2599]]){
    const key=set+'|'+sp+'|'+form;NAT.forEach((b,i)=>{const h=tal(b+key);if(h%5>1||i<4)varor.push(v(nyckelnamn(key),typ,Math.round(kr*(.82+(h>>>4)%40/100)/5)*5-1,b,key))})}
  varor.push(v('Mega Zygarde ex Premium Collection','ovrigt',699,'Speltrollet'),v('Lumiose City Mini Tin','ovrigt',179,'Shinycards'),v('First Partner Illustration Collection','ovrigt',375,'Coolcard'),{...v('ME05 booster','booster',89,'Åhléns','Pitch Black|en|pack'),hus:{'Göteborg Kungsgatan':2,'Malmö City':2,'Stockholm Skärholmen':1}},{...v('ME04 Chaos Rising booster','booster',89,'Åhléns','Chaos Rising|en|pack'),hus:{'Göteborg City':1,'Eskilstuna':2}});
  for(const[namn,kr,butik,set]of[['OP16 - The Time of Battle Booster Box (JPN)',1090,'Tcgstore','OP-16 The Time of Battle'],['The Time of Battle [OP-16] Booster Box (Japansk)',1190,'Speltrollet','OP-16 The Time of Battle'],['OP17 The World\'s Strongest Warriors Booster Pack',119,'Shinycards',"OP-17 The World's Strongest Warriors"]])varor.unshift({...v(namn,/Pack/.test(namn)?'booster':'display',kr,butik,/Pack/.test(namn)?'':set+'|ja|box'),set,spel:'onepiece'});
  const l=(id,min,butik,vad,plats,nat,stader,...w)=>({id,tid:nu-min*m,butik,rubrik:butik+' '+vad,plats,nat,stader,varor:w});
  const hos=(b,k)=>varor.find(x=>x.butik===b&&x.nyckel===k)||varor.find(x=>x.nyckel===k);
  const larm=[l('a',4,'Coolcard','har fyllt på','Webblagret',true,FINNS['Coolcard'],hos('Coolcard','Destined Rivals|en|etb')),l('f',22,'Åhléns','har fyllt på','I varuhuset: Göteborg Kungsgatan',false,['Göteborg'],varor.at(-1)),l('b',95,'Mystery Shack','har fyllt på','Webblagret',true,['Göteborg'],v('Shrouded Fable Elite Trainer Box','etb',1299,'Mystery Shack','Shrouded Fable|en|etb')),l('e',300,'MTGbutiken','har fyllt på','Webblagret',true,['Örebro'],hos('MTGbutiken','Delta Reign|en|etb'))];
  const butiker=[...NAT,'Åhléns'].map(namn=>({namn,url:'https://example.com/',ok:true,nat:namn!=='Åhléns',stader:namn==='Åhléns'?STADER:FINNS[namn]||[],lager:namn==='Åhléns'?-1:varor.filter(x=>x.butik===namn).length,plats:namn==='Åhléns'?'Lagret i varje varuhus':'Webblagret',...(namn==='Åhléns'?{lagerStad:{'Göteborg':1,'Malmö':1,'Stockholm':1}}:{})}));
  let exTips=[['nr88y4i','pokemon','finns',['booster','etb'],6,'a'],['nr88y4i','pokemon','finns',['booster'],25,'b'],['nr88y4i','pokemon','lite',['booster'],50,'c'],['nmd76ie','pokemon','lite',['booster','display'],41,'d'],['wmd76ie','onepiece','finns',['booster','lek'],41,'d'],['n4whpae1','pokemon','slut',[],22,'e'],['n4whpae1','pokemon','finns',['booster'],130,'f'],['n9tmvju','pokemon','finns',['ovrigt'],250,'g']].map(([b,s,l,v,m2,h])=>({b,s,l,v,t:nu-m2*m,h}));
  const har=x=>stat.nat&&x.nat||x.stader.some(s=>(stat.orter||[stat.stad]).includes(s)),satt=k=>x=>{stat[k]=x;rita()};
  return{exempel:true,lage:()=>JSON.stringify({...stat,notiser:true,kollat:nu-3*m,oppet:{dag:dagens(),hus:{'Göteborg Kungsgatan':'10:00-19:00','Göteborg City':'10:00-20:00','Göteborg Partille':'10:00-20:00'}},larm:larm.filter(har),butiker:butiker.filter(har)}),varor:()=>JSON.stringify(varor),
    valjOrt(s,o){stat.orter=o.split('|');stat.stad=s;rita()},valjTyper:satt('typer'),valjSpel:satt('spel'),valjTips:satt('tips'),startflik:()=>'',tips:()=>JSON.stringify({kollat:nu,tips:exTips.map(t=>({...t}))}),hamtaTips(){setTimeout(()=>nyaTips(),200)},platsExakt(){setTimeout(()=>nyExakt(...(window.exPlats||[57.7097,11.7722,25,''])),500)},appInstallning(){},
    tipsa(b,s,l,v){setTimeout(()=>{exTips=[{b,s,l,v:JSON.parse(v),t:Date.now(),h:'jag',m:1},...exTips.filter(t=>!(t.m&&t.b===b&&t.s===s))];nyaTips();tipsSvar('')},500)},angraTips(b,s){exTips=exTips.filter(t=>!(t.m&&t.b===b&&t.s===s));nyaTips();angratSvar('')},valjNat:satt('nat'),valjJaktBara:satt('jaktBara'),valjTyst:satt('tyst'),valjJakt(j){stat.jakt=JSON.parse(j);rita()},tillat(){},plats(){setTimeout(()=>nyPlats(57.6996,11.9560),600)},uppdatera(){setTimeout(()=>nyaVaror(),900)},
    dela(t){sagTill('Så här blir tipset',t)},kalender(t){sagTill('I appen öppnas kalendern här',t)},tyck(){sagTill('Tyck till','I appen öppnas ett mejl här')},testa(){sagTill('Coolcard har fyllt på','Destined Rivals Elite Trainer Box')}};
})();
let notisTid;const sagTill=(rubrik,text)=>{const n=$('notis');n.onclick=null;n.innerHTML=PASE;const d=el('div','',n);el('b',rubrik,d);el('span',text,d);n.hidden=true;n.offsetWidth;n.hidden=false;clearTimeout(notisTid);notisTid=setTimeout(()=>n.hidden=true,4500)};

const klocka=t=>new Date(t).toLocaleTimeString('sv-SE',{hour:'2-digit',minute:'2-digit'});
const nar=t=>{const min=Math.max(0,Math.round((Date.now()-t)/6e4));if(min<60)return min<1?'nyss':min+' min sedan';
  const d=new Date(t),i=new Date();if(d.toDateString()===i.toDateString())return klocka(t);
  i.setDate(i.getDate()-1);return d.toDateString()===i.toDateString()?'i går '+klocka(t):d.toLocaleDateString('sv-SE',{day:'numeric',month:'short'})};
const lank=(a,url)=>{if(/^https:/.test(url))a.href=url;a.target='_blank';a.rel='noopener';if(T.webb)T.lank(a,url);else if(!T.exempel)a.onclick=e=>{e.preventDefault();T.oppna(url)};return a};
const ny=t=>Date.now()-t<36e5;
const chip=(far,text,pa,gor)=>{const b=el('button',text,far);if(pa!==null)b.setAttribute('aria-pressed',pa);b.onclick=gor;return b};

let byter=false,flik='drops',L={jakt:[],orter:[],spelen:['pokemon']},varor=[],lagertyp='',lagersprak='',lagerset='',visat=48,allaDrops=false;
let lagerspel='';
let lagervagg=null,P=[],viaUrl=new Map(),viaNyckel=new Map(),fynd=[];
// Äldre val saknar närliggande orter, då gäller bara staden själv.
const las=()=>{const l={jakt:[],larm:[],butiker:[],...JSON.parse(T.lage())};l.orter=l.orter?.length?l.orter:[l.stad];l.larm=l.larm.filter(x=>!/^besked-uppdatera/.test(x.id));l.spelen=(l.spel||'pokemon').split(',').filter(k=>SPEL[k]);if(!l.spelen.length)l.spelen=['pokemon'];return l}
const mitt=v=>L.spelen.includes(v.spel||'pokemon');
const spelord=v=>L.spelen.length>1?SPEL[v.spel||'pokemon']:'';;
// Webhallens nätlager och Webhallens hyllor är två rader i listan men en och samma butik. Samma sak för Lekia och SF Bokhandeln.
const kedja=b=>(b||'').replace(/ butik$/,''),HYLLOR=new Set(['Åhléns','Webhallen butik','Lekia butik','SF Bokhandeln butik']),husnamn=h=>h.replace(/ \([^)]*\)$/,'');
const HUSLAGE=new Map(PLATSER.map(p=>[p[0]+'|'+p[1],[p[3],p[4]]]));
// Var varan står i hyllan i närheten, närmaste butiken först.
const husNara=v=>{const fran=utgang(),km=h=>{const p=HUSLAGE.get(v.butik+'|'+h);return fran&&p?avstand(fran,p):L.orter.some(o=>h===o||h.startsWith(o+' '))?0:1e9};return Object.keys(v.hus||{}).map(h=>[km(h),h]).filter(x=>x[0]<=45).sort((a,b)=>a[0]-b[0]).map(x=>husnamn(x[1]))};
const jagad=v=>(L.jakt||[]).some(j=>jagarV(v,j));
let matFran='drops';const till=f=>{hjartTid=0;if(f==='centrera'&&flik!==f)matFran=flik;flik=f;sokFran='';if(f==='drops')$('sokvara').value='';if(f==='lager'&&sokord().length){hamtaAndra();hamtaTill()}if(f==='tillbehor')hamtaTill();stang();rita();scrollTo(0,0);if(f==='nara'&&!plats&&T.harPlats?.())fragaPlats();if(f==='spana'){laddaButiker().then(()=>rita());T.hamtaTips?.()}};

// ---- Samma vara i flera butiker blir en produkt. Butikerna paras ihop av vakt/sortera.py, aldrig på en gissning här. ----
const SORT=window.TILLBEHOR?.SORTER||{},vadnamn=g=>SPEL[g]||SORT[g]||'';
const iNarheten=x=>x.stader.some(s=>L.orter.includes(s));
const gruppera=lista=>{
  const g=new Map(),P=[],viaUrl=new Map(),viaNyckel=new Map();
  for(const v of lista){let p=v.jfr?g.get(v.nyckel):viaUrl.get(v.url);if(!p){p={alla:[],spel:v.spel||'pokemon',typ:v.typ,set:v.set||'',sprak:v.sprak||'',nyckel:v.nyckel||''};P.push(p);if(v.jfr){g.set(v.nyckel,p);viaNyckel.set(v.nyckel,p)}}p.alla.push(v);viaUrl.set(v.url,p)}
  for(const p of P){p.alla.sort((a,b)=>(a.kr||1e9)-(b.kr||1e9));p.v=p.alla[0];p.kr=p.v.kr||0;p.butiker=new Set(p.alla.map(v=>kedja(v.butik))).size;p.fler=p.alla.length===1&&p.v.fler||0;
    const rest=p.nyckel.split('|').slice(3);p.namn=p.nyckel&&p.alla.length>1&&!rest.length?nyckelnamn(p.nyckel):p.v.titel||p.v.namn;p.bild=bilder(p)[0]||'';
    const k=p.alla.map(v=>v.kr).filter(Boolean),m=k.length>>1;p.mitt=k.length?k.length%2?k[m]:(k[m-1]+k[m])/2:0;p.max=k.at(-1)||0;p.vad=enkel(vadnamn(p.spel)+(SPORTORD[p.spel]||'')+' '+p.set+' '+p.set.replace('-','')+' '+p.namn+' '+p.alla.map(v=>medAlias(enkel(v.namn))).join(' '));p.sok=p.vad+' '+enkel(p.alla.map(v=>v.butik).join(' '))}
  return{P,viaUrl,viaNyckel}};
// Fynd: minst fyra butiker har varan och den billigaste ligger en bra bit under mitten.
const arFynd=p=>p.butiker>=4&&p.mitt-p.kr>=30&&p.kr<=p.mitt*.88;
// Har ingen läst butikerna på två dygn visas inget lager. Gamla priser är värre än inga.
const forGammalt=()=>!T.exempel&&!!L.kollat&&Date.now()-L.kollat>1728e5;
const rakna=()=>{({P,viaUrl,viaNyckel}=gruppera((forGammalt()?[]:varor).filter(v=>mitt(v)&&(L.nat!==false&&v.nat||iNarheten(v)))));fynd=P.filter(arFynd).sort((a,b)=>a.kr/a.mitt-b.kr/b.mitt);S=null;vagg=lagervagg=null};

// ---- Sök: allt som finns i lager, även kortspel man inte följer. Samma regler som på packtown.se. ----
let S=null,ORDBOK=null,sokFran='',andra=[],andraFil='',andraTid=0,andraFel=0,andraHamtar=false;
const RENT=/[^a-z0-9]+/,sokord=()=>enkel($('sokvara').value).trim().split(/\s+/).filter(Boolean);
// Telefonen hämtar bara spelen man följer. Resten hämtas när man söker första gången.
const saknas=()=>{const p=L.spelen.includes('pokemon'),a=L.spelen.some(k=>k!=='pokemon');return p&&a||T.exempel&&!window.provaAllt?'':p?'spelvaror.json':'varor.json'};
const hamtaAndra=()=>{const f=saknas();if(!f||andraHamtar||f===andraFil&&Date.now()-andraTid<6e5||Date.now()-andraFel<5e3)return;
  andraHamtar=true;fetch('https://raw.githubusercontent.com/WissamRipple/Packdrop/data/'+f).then(r=>r.ok?r.json():Promise.reject()).then(l=>{andra=l;andraFil=f;andraTid=Date.now();andraFel=0;S=null},()=>{andraFel=Date.now()}).then(()=>{andraHamtar=false;if(flik==='lager'&&sokord().length)ritaLager();if(flik==='korg')KORG.rita()})};
const sokbart=()=>{if(!S){ORDBOK=null;S=gruppera([...varor,...saknas()&&saknas()===andraFil?andra:[]].filter(v=>v.nat||iNarheten(v))).P;for(const p of S)p.rent=' '+p.sok.replace(/[^a-z0-9]+/g,' ')+' '}return S};
// Stavar man fel byts ordet mot det närmaste som finns i lagret: en bokstavs skillnad, två i långa ord.
const langd=(a,b,max)=>{if(Math.abs(a.length-b.length)>max)return 9;let f=Array.from({length:b.length+1},(_,i)=>i),ff=null;for(let i=1;i<=a.length;i++){const r=[i];for(let j=1;j<=b.length;j++){r[j]=Math.min(f[j]+1,r[j-1]+1,f[j-1]+(a[i-1]!==b[j-1]));if(ff&&a[i-1]===b[j-2]&&a[i-2]===b[j-1])r[j]=Math.min(r[j],ff[j-2]+1)}ff=f;f=r}return f[b.length]};
const ratta=o=>{if(o.length<4||/\d/.test(o))return o;if(!ORDBOK){ORDBOK=new Map();for(const p of S)for(const w of new Set(p.sok.split(RENT)))if(w.length>3&&!/\d/.test(w))ORDBOK.set(w,(ORDBOK.get(w)||0)+p.butiker)}
  let b=o,bast=99;const max=o.length>7?2:1,prova=(w,n,d)=>{if(d<=max){const v=d-Math.min(n,400)/1000+(w[0]===o[0]?0:.5);if(v<bast){bast=v;b=w}}};for(const[w,n]of ORDBOK)prova(w,n,langd(o,w,max));
  // Inget ord ligger nära: då är ordet kanske inte färdigskrivet. Jämför med början av längre ord.
  if(bast===99&&o.length>4)for(const[w,n]of ORDBOK)if(w.length>o.length+1)prova(w,n,langd(o,w.slice(0,o.length+1),max));return b};
// Hela ord väger tyngre än bitar av ord, sedan det som flest butiker har.
// Varan går före butiken: den som söker magic ska få Magic, inte allt som säljs hos Magic Mick. Butikens namn räknas när ingen vara passar.
const traffar=(l,ord)=>{const a=l.filter(p=>ord.every(o=>p.vad.includes(o)));return a.length?a:l.filter(p=>ord.every(o=>p.sok.includes(o)))};
const poang=(p,ord)=>ord.reduce((s,o)=>s+(p.rent.includes(' '+o+' ')?2:p.rent.includes(' '+o)?1:0),0);
const sokEfter=ord=>{const alla=sokbart(),med=o=>traffar(alla,o);let bas=med(ord),bytt='';
  if(!bas.length){const nya=ord.map(o=>alla.some(p=>p.sok.includes(o))?o:ratta(o));if(nya.join()!==ord.join()){const t=med(nya);if(t.length){bas=t;ord=nya;bytt=nya.join(' ')}}}
  return{bas,bytt,vikt:new Map(bas.map(p=>[p,poang(p,ord)]))}};
// ---- Tillbehör: egen lista, hämtas först när man öppnar den eller söker. Samma fil och samma regler som på packtown.se. ----
let TB=null,TBO=null,tbkarta=new Map(),tbkollat=0,tbTid=0,tbFel=0,tbHamtar=false,tbsort='',tbvisat=48,tblista=[];
const hamtaTill=()=>{if(!window.TILLBEHOR||tbHamtar||TB&&Date.now()-tbTid<18e5||Date.now()-tbFel<5e3)return;
  tbHamtar=true;fetch(TILLBEHOR.FIL).then(r=>r.ok?r.json():Promise.reject()).then(d=>{const l=gruppera(TILLBEHOR.las(d).map(v=>({...v,pris:kronor(v.kr),annons:!!T.webb&&!!T.annons(v.url)}))).P;for(const p of l)p.rent=' '+p.sok.replace(/[^a-z0-9]+/g,' ')+' ';TB=l;TBO=null;tbkarta=new Map(l.map(p=>[korgid(p),p]));tbkollat=d.kollat;tbTid=Date.now();tbFel=0},()=>{tbFel=Date.now()}).then(()=>{tbHamtar=false;if(flik==='tillbehor')ritaTill();if(flik==='lager'&&sokord().length)ritaLager();if(flik==='korg')KORG.rita()})};
// Samma sökning som för korten, men i tillbehörens lista och med tillbehörens ordbok.
const sokTill=ord=>{if(!TB)return{bas:[],bytt:'',vikt:new Map()};const s=S,o=ORDBOK;S=TB;ORDBOK=TBO;const r=sokEfter(ord);TBO=ORDBOK;S=s;ORDBOK=o;return r};
const hitta=(f,sort)=>{if(sort!==undefined)tbsort=sort;flik=f;visat=tbvisat=48;if(f==='tillbehor')hamtaTill();else if(sokord().length)hamtaAndra();stang();rita();scrollTo(0,0)};
// Kort eller tillbehör. När man söker står det hur många som träffar på varje sida.
const ritaHittaval=(kort,till)=>{const r=$('hittaval');r.textContent='';for(const[f,text,n]of[['lager','Kort',kort],['tillbehor','Tillbehör',till],...kort===undefined?[['centrera','Mät kort']]:[]]){const b=el('button',text,r);if(n!==undefined)el('span',tusen(n),b);b.setAttribute('aria-pressed',(flik===f)+'');b.onclick=()=>f==='centrera'?till('centrera'):hitta(f)}};
const merTill=()=>{const f=tbvisat;tbvisat+=48;for(const p of tblista.slice(f,tbvisat))vaggkort(p,$('tbhylla'));$('mertill').hidden=tblista.length<=tbvisat};
const ritaTill=()=>{hamtaTill();const ord=sokord(),soker=ord.length>0,{bas,bytt,vikt}=soker?sokTill(ord):{bas:TB||[]},finns=new Set(bas.map(p=>p.spel)),c=$('tbsorter');if(soker&&TB&&!finns.has(tbsort))tbsort='';
  ritaHittaval(soker?sokEfter(ord).bas.length:undefined,soker&&TB?bas.length:undefined);
  const x=c.scrollLeft;c.textContent='';for(const[k,text]of[['','Allt'],...Object.entries(SORT)])if(!soker||!k||finns.has(k))chip(c,text,tbsort===k,()=>{tbsort=k;tbvisat=48;ritaTill()});c.scrollLeft=x;
  const m=$('tbmenade');m.textContent='';if(bytt){m.append('Visar träffar för ');el('b',bytt,m)}m.hidden=!bytt;
  const o=$('tbordning').value,kr=(a,b)=>(a.kr||1e9)-(b.kr||1e9),l=bas.filter(p=>!tbsort||p.spel===tbsort);
  l.sort((a,b)=>soker&&o==='butiker'?vikt.get(b)-vikt.get(a)||popularast(a,b):o==='kr'?kr(a,b):o==='dyr'?b.kr-a.kr:popularast(a,b));
  // Utan val blandas sorterna, så att man ser vad som finns i stället för sleeves i all evighet.
  tblista=l;if(!soker&&!tbsort&&o==='butiker'){const g=Object.keys(SORT).map(k=>l.filter(p=>p.spel===k&&p.bild));tblista=[];for(let i=0;i<40;i++)for(const k of g)if(k[i])tblista.push(k[i]);const s=new Set(tblista);tblista.push(...l.filter(p=>!s.has(p)))}
  $('tbantal').textContent=!TB?(tbFel?'':'Hämtar tillbehören'):tusen(l.length)+' tillbehör i lager';const h=$('tbhylla');h.textContent='';for(const p of tblista.slice(0,tbvisat))vaggkort(p,h);$('mertill').hidden=tblista.length<=tbvisat;
  if(!TB&&tbFel){const d=el('div','Tillbehören gick inte att hämta. ',h,'tomt');el('button','Prova igen',d,'lank').onclick=()=>{tbFel=0;ritaTill()}}
  else if(TB&&!l.length){const d=el('div','Inga tillbehör matchar. Prova ett annat ord, till exempel sleeves, etb eller 9-pocket.',h,'tomt');el('button','Visa alla tillbehör',d,'lank').onclick=()=>{$('sokvara').value='';sokFran='';hitta('tillbehor','')}}
  $('tbkollat').textContent=TB?`Läst ${nar(tbkollat)} hos ${new Set(TB.flatMap(p=>p.alla.map(v=>v.butik))).size} svenska butiker.`:''};
const spar=p=>'−'+Math.round(100-100*p.kr/p.mitt)+'\u00a0%';
const allvar=()=>P.filter(p=>p.kr);

// Finns det som droppade kvar? Bara för butiker där vi ser lagret, och först när en ny koll hunnit göras.
const status=(v,x)=>{const b=(L.butiker||[]).find(b=>b.namn===x.butik);if(!b||!b.ok||!(b.lager>=0||b.lagerStad)||!varor.length)return'';
  if(viaUrl.has(v.url))return'kvar';if(!varor.some(w=>(w.spel||'pokemon')===(v.spel||'pokemon')))return'';return Date.now()-x.tid>12e5&&L.kollat-x.tid>6e5?'slut':''};

const bildruta=(x,far,slut)=>foto(x,el('div','',far,'yta'),slut);
// Hjärtat är samma sak som Jaga den här: varan sparas i telefonen, ligger överst och larmar när den fylls på.
const HJARTA='<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 20.500S3 15 3 8.800A4.800 4.800 0 0 1 12 6.600 4.800 4.800 0 0 1 21 8.800C21 15 12 20.500 12 20.500z"/></svg>';
const jaktord=v=>v.nyckel?'='+v.nyckel:enkel(v.namn).replace(/[^\p{L}\p{N}.']+/gu,' ').trim();
const harHjarta=vad=>L.jakt.some(j=>delaJakt(j).vad===vad);
let hjartTid=0;
const hjarta=(v,far)=>{const h=el('button','',far,'hjarta'),vad=jaktord(v);h.innerHTML=HJARTA;h.visa=()=>{const pa=harHjarta(vad);h.setAttribute('aria-pressed',pa);h.setAttribute('aria-label',(pa?'Sluta jaga ':'Jaga ')+v.namn)};h.visa();
  h.onclick=()=>{const pa=harHjarta(vad);hjartTid=Date.now();if(pa)slappJakt(vad);else laggTill(vad,v);L=las();nyaHjartan();if(!pa&&h.isConnected){h.classList.remove('slar');h.offsetWidth;h.classList.add('slar')}}};
// Bara hjärtana och hyllan med det man jagar ritas om, så att man står kvar där man bläddrade.
const nyaHjartan=()=>{for(const h of document.querySelectorAll('.hjarta'))h.visa?.();for(const k of document.querySelectorAll('.kort'))k.classList.toggle('j',!!k.varor?.some(jagad));if(flik==='drops')ritaJagade()};
// En vara: stor bild, namn, pris och hur många butiker som har den.
const kortet=(p,far,{lapp,rod,under,pris,slut,visa,foton,hylla}={})=>{const a=el('article','',far,'kort'+(slut?' slut':'')),k=el('button','',a,'oppna'),v=foton||p;a.varor=p.alla||[];if(a.varor.some(jagad))a.classList.add('j');
  bildruta(v,k,()=>{if(hylla&&!T.exempel&&!slut)a.remove()});if(lapp)el('i',lapp,k,'lapp'+(rod?' rod':slut?' slut':' svart'));el('b',v.namn||p.namn,k);
  if(pris!==''&&(pris||p.kr))el('div',pris||kronor(p.kr),k,'siffra');el('span',under||[/^(pokemon|ovriga)$/.test(p.spel)||L.spelen.length<2&&L.spelen.includes(p.spel)||tbsort&&tbsort===p.spel?'':vadnamn(p.spel),p.fler?p.fler+' varianter':'',p.butiker>1?p.butiker+' butiker':kedja(p.v.butik),p.sprak&&p.sprak!=='en'?SPRAK[p.sprak].toLowerCase():''].filter(Boolean).join(', '),k);
  k.onclick=visa||(()=>visaBlad(p));if(!SORT[p.spel])hjarta(v.alla?v.v:v,a);return a};
// Bildväggen: blandad, så att man får se olika set och olika kortspel i stället för samma booster tio gånger.
const blanda=l=>{const kvar=l.filter(p=>p.bild),sist=l.filter(p=>!p.bild),pok=kvar.filter(p=>p.spel==='pokemon'),andra=kvar.filter(p=>p.spel!=='pokemon'),ut=[],nyligen=[];
  const lagg=p=>{nyligen.push(p);if(nyligen.length>7)nyligen.shift();ut.push(p)},ta=k=>{const i=Math.max(0,k.slice(0,90).findIndex(p=>!nyligen.some(q=>q.set===p.set&&(p.set||q.namn===p.namn))&&(k!==pok||p.typ!==nyligen.at(-1)?.typ)));lagg(k.splice(i,1)[0])};
  let spelnu='';const spelko=()=>{const g=[...new Set(andra.map(p=>p.spel))];spelnu=g[(g.indexOf(spelnu)+1)%g.length];lagg(andra.splice(andra.findIndex(p=>p.spel===spelnu),1)[0])};
  while(ut.length<240&&(pok.length||andra.length))ut.length%4===2&&andra.length?spelko():pok.length?ta(pok):spelko();
  return[...ut,...[...pok,...andra].sort((a,b)=>b.butiker-a.butiker),...sist]};
const popularast=(a,b)=>b.butiker-a.butiker||(a.kr||1e9)-(b.kr||1e9);
const vaggkort=(p,far)=>{const bra=PRIS.dom(p)?.typ==='bra',a=kortet(p,far,arFynd(p)?{lapp:spar(p),rod:true}:bra?{lapp:'Bra pris'}:{});if(bra)a.querySelector('.lapp')?.classList.add('bra');return a};
const rubrik=(far,namn,under,visa,text='Visa alla')=>{const h=el('div','',far,'rhuvud'),d=el('div','',h);el('h2',namn,d);if(under)el('p',under,d);if(visa)el('button',text,h,'lank').onclick=visa};
const hyllrad=(far,namn,under,lista,visa,hur)=>{if(!lista.length)return;rubrik(far,namn,under,visa);const r=el('div','',far,'rad2');for(const p of lista.slice(0,18))kortet(p,r,{hylla:true,...hur?.(p)});return r};
const visaLager=(o={})=>()=>{lagertyp=o.typ||'';lagerspel=L.spelen.includes(o.spel)?o.spel:'';lagersprak='';lagerset=o.set||'';$('sokvara').value=o.ord||'';$('ordning').value=o.ordning||'butiker';visat=48;till('lager')};

const setten=()=>{const m=new Map();for(const p of allvar())if(p.set&&!SERIER.includes(p.set)){const s=m.get(p.set)||{namn:p.set,spel:p.spel,antal:0,kr:1e9,tyngd:0,p:[]};s.antal++;if(p.bild)s.p.push(p);s.tyngd+=p.butiker;s.kr=Math.min(s.kr,p.kr);m.set(p.set,s)}
  return[...m.values()].filter(s=>s.antal>2).sort((a,b)=>b.tyngd-a.tyngd)};
const PAKET=[['#e3170a','#8d0c04','#ff6a4a','#ffd500'],['#2c2922','#0c0b09','#5d5749','#ffd500'],['#f4efe0','#bdb49c','#fff','#c9130a'],['#ffd500','#c79300','#fff0a0','#000']];
const settkort=(s,far,i)=>{const[a,b,l,c]=PAKET[i%4],k=el('button','',far,'sett');k.style.cssText=`--a:${a};--b:${b};--l:${l};--c:${c}`;
  // Setets mest sålda booster visar bäst vilket set det är.
  const vikt=p=>(p.typ==='booster'?100:p.typ==='etb'?50:0)+p.butiker;foto(s.p.sort((a,b)=>vikt(b)-vikt(a))[0]||{set:s.namn},el('div','',k,'yta'));el('b',s.namn,k);el('span',`${st(s.antal,'vara','varor')}, från ${kronor(s.kr)}`,k);k.onclick=visaLager({set:s.namn,ordning:'butiker'})};

// Det man jagar: först det som finns, sedan det vi håller utkik efter. Namn och bild sparas när man trycker på hjärtat.
const ritaJagade=()=>{const f=$('jagade'),upp=f.querySelector('.rad2')?.scrollLeft||0;f.textContent='';if(!L.jakt.length)return;const m=minne('mina')||{},egna=new Map(L.jakt.map(j=>[delaJakt(j).vad,delaJakt(j).tak])),egen=p=>egna.has(jaktord(p.v))||!!p.nyckel&&egna.has('='+p.nyckel),alla=allvar().filter(p=>p.alla.some(jagad)||egen(p)),tak=p=>egna.get(jaktord(p.v))||p.nyckel&&egna.get('='+p.nyckel)||0;
  const under=p=>tak(p)>0&&p.kr>0&&p.kr<=tak(p);alla.sort((a,b)=>under(b)-under(a)||egen(b)-egen(a)||b.butiker-a.butiker);
  const borta=varor.length?L.jakt.map(j=>delaJakt(j).vad).filter(vad=>vad[0]==='='&&!alla.some(p=>p.nyckel===vad.slice(1))):[];if(!alla.length&&!borta.length)return;
  const r=hyllrad(f,'Du jagar',alla.length?st(alla.length,'vara','varor')+' i lager nu':'Inget i lager just nu, vi håller utkik',alla.length?alla:[],null,p=>{const forr=m[jaktord(p.v)]?.kr;if(under(p))return{lapp:'Under ditt pris',rod:true,under:'Du valde högst '+kronor(tak(p))};if(tak(p))return{under:'Larm på '+kronor(tak(p))};return forr&&p.kr<forr?{lapp:'−'+kronor(forr-p.kr),rod:true,under:'Billigare än när du sparade'}:arFynd(p)?{lapp:spar(p),rod:true}:{}})||(rubrik(f,'Du jagar','Inget i lager just nu, vi håller utkik'),el('div','',f,'rad2'));
  el('button','Dela listan',f.querySelector('.rhuvud'),'lank').onclick=delaLista;
  for(const vad of borta){const n=vad.slice(1),x=m[vad]||{},v={namn:x.namn||jaktnamn(vad),bild:x.bild||'',set:n.split('|')[0],typ:x.typ||'',spel:x.spel||'pokemon',nyckel:n};kortet({...v,alla:[],butiker:0,kr:0,v},r,{lapp:'Inte i lager',slut:true,pris:'',under:'Vi håller utkik',visa:()=>till('jakt')})}r.scrollLeft=upp};
const ritaHyllor=()=>{
  const f=$('forsta'),u=$('hyllor'),lagen=new Map();for(const r of document.querySelectorAll('#f-drops .rad2'))lagen.set(r.previousElementSibling?.querySelector('h2')?.textContent,r.scrollLeft);
  f.textContent=u.textContent='';const alla=allvar();ritaJagade();
  // Dagens fynd byts vid midnatt. Resten är det som är tydligt billigare än hos de andra.
  const fy=fynd.filter(p=>p.bild);if(fy.length>2){const dag=dagens(),topp=fy.slice(0,14).sort((a,b)=>hemsideid(dag+(a.nyckel||a.v.url))<hemsideid(dag+(b.nyckel||b.v.url))?-1:1)[0];
    hyllrad(f,'Billigare än vanligt','Jämfört med vad de andra butikerna tar just nu',[topp,...fy.filter(p=>p!==topp)],null,p=>({lapp:(p===topp?'Dagens fynd ':'')+spar(p),rod:true,under:'Oftast runt '+kronor(p.mitt)}))?.firstElementChild.classList.add('dagens')}
  const s=setten();if(s.length){rubrik(u,'Bläddra i seten','Tryck på ett set för att se allt som finns i lager');const r=el('div','',u,'rad2');s.slice(0,24).forEach((x,i)=>settkort(x,r,i))}
  hyllrad(u,NARA[L.stad]?'På hyllan nära dig':'På hyllan i '+L.stad,'I butiken'+(NARA[L.stad]?' i '+NARA[L.stad].split('|').join(' eller '):'')+', enligt butikens eget lager',alla.filter(p=>p.alla.some(v=>v.hus&&husNara(v).length)).sort(popularast),null,p=>{const v=p.alla.find(v=>v.hus&&husNara(v).length),h=husNara(v);return{visa:()=>visaBlad(p),pris:v.pris,under:kedja(v.butik)+' '+h[0]+(h.length>1?` och ${h.length-1} till`:'')}});
  if(window.TILLBEHOR){rubrik(u,'Skydda korten','Jämför pris på tillbehör hos svenska butiker',()=>hitta('tillbehor',''));const r=el('div','',u,'chips svep');for(const k in SORT)chip(r,SORT[k],null,()=>hitta('tillbehor',k))}
  ritaVagg();
  if(L.spelen.length<2){const a=el('button','',$('fler'),'tips'),d=el('div','',a);el('b','Jagar du andra kort också?',d);el('div','One Piece, Weiss Schwarz, Magic, Lorcana och fler finns nu. Välj dina under Min jakt.',d);a.onclick=()=>till('jakt')}
  for(const r of document.querySelectorAll('#f-drops .rad2'))r.scrollLeft=lagen.get(r.previousElementSibling?.querySelector('h2')?.textContent)||0;
};
// Hela lagret i bilder, längst ner på startskärmen. Fylls på av sig själv när man bläddrar.
let vagg=null,vaggVisat=24;
const ritaVagg=()=>{const mina=(L.typer||'').split(',').filter(Boolean),h=$('vagg'),r=$('vaggrubrik'),c=$('vaggtyper');if(!vagg)vagg=blanda(allvar().filter(p=>!mina.length||mina.includes(p.typ)).sort(popularast));h.textContent=r.textContent=c.textContent=$('fler').textContent='';
  $('vaggdel').hidden=!vagg.length;if(!vagg.length)return;rubrik(r,'Allt i lager',tusen(vagg.length)+(vagg.length===1?' vara':' varor')+(L.nat===false?'':' i svenska butiker'),visaLager({}),'Sortera');
  for(const[k,text]of TYPER)if(!mina.length||mina.includes(k))chip(c,text,null,visaLager({typ:k}));for(const p of vagg.slice(0,vaggVisat))vaggkort(p,h);$('mervagg').hidden=vagg.length<=vaggVisat};
const merVagg=()=>{if(!vagg)return;const f=vaggVisat;vaggVisat+=24;for(const p of vagg.slice(f,vaggVisat))vaggkort(p,$('vagg'));$('mervagg').hidden=vagg.length<=vaggVisat};

const drops=()=>{const mina=(L.typer||'').split(',').filter(Boolean),bara=L.jaktBara&&L.jakt.length,ut=[];
  for(const x of forGammalt()?[]:L.larm)for(const v of x.varor)if(!mitt(v))continue;else if(jagad(v)||!bara&&(!mina.length||mina.includes(v.typ)))ut.push({v,x,status:status(v,x)});return ut};
const lappar=(d,far)=>{if(d.x.forbok)el('i','Förbokning',far,'lapp gul').style.fontStyle='normal';if(jagad(d.v))el('i','Du jagar den',far,'lapp rod').style.fontStyle='normal';if(d.status)el('i',d.status==='kvar'?'Finns kvar':'Slut nu',far,'lapp '+(d.status==='kvar'?'gul':'slut')).style.fontStyle='normal'};
const ritaDrops=()=>{
  const alla=drops(),s=$('senast');s.textContent='';
  // Det viktigaste först: en färsk drop som finns kvar, helst något man jagar. Annars det bästa som går att köpa nu.
  const farska=alla.filter(d=>d.status!=='slut'&&Date.now()-d.x.tid<864e5),d=farska.find(d=>jagad(d.v))||farska[0];
  const jp=allvar().filter(p=>p.alla.some(jagad)),snygga=allvar().filter(p=>p.bild&&p.typ!=='booster'&&p.kr<2000).sort((a,b)=>b.butiker-a.butiker).slice(0,20);
  const val=jp.length?jp:fynd.filter(p=>p.bild).length?fynd.filter(p=>p.bild).slice(0,8):snygga.length?snygga:allvar(),p=d?viaUrl.get(d.v.url)||viaNyckel.get(d.v.nyckel):val[Math.floor(Date.now()/144e5)%val.length],v=d?d.v:p?.v;
  const oppna=()=>visaBlad(p,d);const bild=el('button','',s,'bild hog');bild.setAttribute('aria-label','Visa varan');if(v)hog(bild,d&&v.bild?v:p||v,snygga.filter(q=>q!==p&&q.set!==(v.set||'-')).slice(0,2));
  const o=el('div','',s,'ord');
  if(v){bild.onclick=oppna;const q=el('p','',o);
    if(d){el('span',nar(d.x.tid),q,'lapp '+(ny(d.x.tid)?'rod':'svart'));q.append(d.x.rubrik)}else{if(jagad(v))el('span','Du jagar den',q,'lapp rod');q.append(jagad(v)?'Finns i lager nu':fynd.includes(p)?'Billigare än vanligt':'Finns att köpa just nu')}
    el('h1',d?v.namn:p.namn,o);const under=el('p','',o);if(d){lappar(d,under);
      if(p&&p.butiker>1&&p.kr)under.append(krFor(v)>p.kr?`Finns för ${kronor(p.kr)} hos ${p.v.butik}`:'Billigast av '+p.butiker+' butiker');else if(d.x.plats!=='Webblagret')under.append(d.x.plats)}
    else under.append(fynd.includes(p)?`Oftast runt ${kronor(p.mitt)}. Billigast hos ${v.butik}`:(p.butiker>1?`Billigast av ${p.butiker} butiker, hos ${v.butik}`:v.butik));
    const r=el('div','',o,'rad');el('span',v.pris,r,'siffra');lank(el('a','Till butiken',r,'knapp'),v.url);if(d?.x.annons||v.annons)el('p','Annonslänk',o)}
  else{const mina=L.typer,bara=L.jaktBara&&L.jakt.length;el('h1',bara?'Inget du jagar har droppat än':mina?'Inget av det du valt har droppat':'Vi håller koll åt dig',o);el('p',T.webb?L.kollat?'Titta in igen om en stund.':'Hämtar lagret från butikerna.':'Det plingar när något kommer in.',o)}
  ritaSett();ritaNarmast();const t=$('tips');t.hidden=!!L.jakt.length;t.innerHTML='<svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="8"/><circle cx="12" cy="12" r="2.5"/><path d="M12 2v4M12 18v4M2 12h4M18 12h4"/></svg>';const td=el('div','',t);el('b','Jagar du något särskilt?',td);el('div',T.webb?'Lägg till det, så ser du direkt när det finns i lager.':'Lägg till det, med ett högsta pris om du vill. Då larmar vi extra tydligt.',td);

  // Bilderna först. Vill man se allt på rad trycker man på Visa alla.
  const u=$('lista'),h=$('dropphylla'),resten=alla.filter(x=>x!==d),nya=forra?alla.filter(x=>x.x.tid>forra).length:0,plats2=h.querySelector('.rad2')?.scrollLeft||0,vid=x=>viaUrl.get(x.v.url)||viaNyckel.get(x.v.nyckel);u.textContent=h.textContent='';
  if(resten.length){rubrik(h,'Senast påfyllt',nya?st(nya,'påfyllning','påfyllningar')+' sedan du var här sist':'',resten.length>4?()=>{allaDrops=!allaDrops;ritaDrops()}:null,allaDrops?'Visa bilder':'Visa alla');
    if(!allaDrops){const r=el('div','',h,'rad2');for(const x of[...resten].sort((a,b)=>(a.status==='slut')-(b.status==='slut')).slice(0,18)){const p=vid(x),slut=x.status==='slut',nytt=forra&&x.x.tid>forra;
      kortet(p||{alla:[x.v],v:x.v,spel:x.v.spel||'pokemon',butiker:1},r,{foton:x.v.bild?x.v:{...x.v,bild:p?.bild||''},pris:x.v.pris||'',slut,lapp:slut?'Slut igen':jagad(x.v)?'Du jagar den':x.x.forbok?'Förboka':nytt?'Nytt för dig':'',rod:!slut,under:x.x.butik+', '+nar(x.x.tid),visa:()=>visaBlad(p,x)})}r.scrollLeft=plats2}}
  if(allaDrops)for(const x of resten.slice(0,60)){const a=el('button','',u,'vara'+(x.status==='slut'?' borta':''));bildruta(x.v.bild?x.v:vid(x)||x.v,a);const m=el('div','',a);el('b',x.v.namn,m);el('span',[spelord(x.v),x.x.butik,nar(x.x.tid)].filter(Boolean).join(', '),m);lappar(x,m);
    el('div',x.v.pris||'',el('div','',a,'hoger'),'siffra');a.onclick=()=>visaBlad(vid(x),x)}
  $('nyversion').hidden=!L.nyVersion;ritaHyllor();
  const k=$('kollat'),n=new Set((L.butiker||[]).map(b=>kedja(b.namn))).size;k.textContent='';if(n){el('b',st(n,'butik','butiker'),k);k.append(' ')}if(forGammalt()){k.textContent=`Butikerna har inte gått att läsa sedan ${new Date(L.kollat).toLocaleDateString('sv-SE',{day:'numeric',month:'long'})}. Därför visas inget lager just nu.`}else k.append(T.exempel?'Exempel, inte riktiga larm':L.kollat?(n===1?'kollad ':'kollade ')+nar(L.kollat):T.webb?'Hämtar lagret från butikerna':'Ingen kontakt med butikerna, försöker igen');
  $('puls').classList.toggle('gammal',!L.kollat||Date.now()-L.kollat>54e5);
};

let lagerlista=[];const merLager=()=>{const f=visat;visat+=48;for(const p of lagerlista.slice(f,visat))vaggkort(p,$('hylla'));$('merhylla').hidden=lagerlista.length<=visat};
const ritaLager=()=>{
  const ord=sokord(),soker=ord.length>0,{bas,bytt,vikt}=soker?sokEfter(ord):{bas:P},val=$('ordning'),basta=val.querySelector('[value=bast]');
  if(soker&&!basta){val.prepend(new Option('Bästa träff','bast'));val.value='bast'}else if(!soker&&basta){const forr=val.value;basta.remove();if(forr==='bast')val.value='butiker'}
  const tt=soker?sokTill(ord).bas.length:0;ritaHittaval(soker?bas.length:undefined,soker&&TB?tt:undefined);
  const t=$('lagertyper'),sp=$('lagersprak'),ls=$('lagerspel'),om=()=>{visat=48;ritaLager()};t.textContent=sp.textContent=ls.textContent='';
  // När man söker räcker det att kunna välja varutyp, och bara bland dem som finns i träffarna.
  const finns=new Set(bas.map(p=>p.typ));if(soker&&!finns.has(lagertyp))lagertyp='';t.hidden=soker&&finns.size<2;sp.hidden=soker;ls.hidden=soker||L.spelen.length<2||!!lagerset;if(!L.spelen.includes(lagerspel))lagerspel='';
  if(!ls.hidden)for(const k of['',...L.spelen])chip(ls,k?SPEL[k]:'Alla spel',lagerspel===k,()=>{lagerspel=k;om()});
  for(const[k,text]of[['','Allt'],...TYPER])if(!soker||!k||finns.has(k))chip(t,text,lagertyp===k,()=>{lagertyp=k;om()});
  if(!soker)for(const[k,text]of[['','Alla språk'],...Object.entries(SPRAK)])chip(sp,text,lagersprak===k,()=>{lagersprak=k;om()});
  const sv=$('settval');sv.hidden=soker||!lagerset;$('lagerrubrik').hidden=soker||!!lagerset;sv.textContent='';
  if(!sv.hidden){const x=setten().find(s=>s.namn===lagerset);el('h2',lagerset,sv);el('p',x?`${st(x.antal,'vara','varor')} i lager, från ${kronor(x.kr)}`:'Inget i lager just nu',sv);
    const b=el('button','×',sv,'bort');b.setAttribute('aria-label','Visa alla set');b.onclick=()=>{lagerset='';om()};
    const pa=L.jakt.some(j=>delaJakt(j).vad==='@'+lagerset);el('button',pa?'Du jagar setet':'Jaga hela setet',sv,'knapp'+(pa?' ihalig':'')).onclick=()=>pa?slappJakt('@'+lagerset):laggTill('@'+lagerset)}
  const m=$('menade');m.textContent='';if(bytt){m.append('Visar träffar för ');el('b',bytt,m)}else if(soker&&andraFel&&saknas()&&saknas()!==andraFil)m.textContent='De andra kortspelen gick inte att hämta. Du ser bara '+L.spelen.map(k=>SPEL[k]).join(', ')+'.';m.hidden=!m.textContent;
  const o=val.value,traff=bas.filter(p=>(!lagertyp||p.typ===lagertyp)&&(soker||(!lagerspel||p.spel===lagerspel)&&(!lagersprak||p.sprak===lagersprak)&&(!lagerset||p.set===lagerset)));
  // Varor utan bekräftat pris hamnar sist.
  const kr=(a,b)=>(a.kr||1e9)-(b.kr||1e9),rabatt=p=>arFynd(p)?1-p.kr/p.mitt:0;let visas=traff;lagerlista=[];
  // Utan val visas samma blandade bildvägg som på startskärmen.
  if(o==='butiker'&&!soker&&!lagertyp&&!lagersprak&&!lagerset&&!lagerspel)visas=lagervagg||=blanda(traff.sort(popularast));
  else traff.sort((a,b)=>o==='bast'?vikt.get(b)-vikt.get(a)||b.butiker-a.butiker||kr(a,b):o==='namn'?a.namn.localeCompare(b.namn,'sv'):o==='dyr'?b.kr-a.kr:o==='rabatt'?rabatt(b)-rabatt(a)||popularast(a,b):o==='butiker'?popularast(a,b):kr(a,b));
  const tomt=!P.length&&!bas.length;$('antal').textContent=tomt?'Varorna visas så fort appen fått kontakt.':tusen(traff.length)+(traff.length===1?' vara':' varor')+' i lager';
  const h=$('hylla');h.textContent='';lagerlista=visas;for(const p of visas.slice(0,visat))vaggkort(p,h);
  if(!tomt&&!traff.length){if(soker&&andraHamtar){$('antal').textContent='Söker';el('div','Letar i alla kortspel.',h,'tomt')}
    else if(tt){const d=el('div','Inga kort matchar, men tillbehören gör det.',h,'tomt');el('button',`Visa ${tusen(tt)} tillbehör`,d,'knapp').onclick=()=>hitta('tillbehor','')}
    else{const d=el('div','Finns inte i lager just nu. ',h,'tomt'),x=$('sokvara').value.trim();if(x)el('button',`Jaga ${x}`,d,'lank').onclick=()=>{laggTill(x);till('jakt')}}}
  $('merhylla').hidden=traff.length<=visat;
};

// ---- Nära: butikerna efter avstånd. Lagret i hyllan kommer från varje varuhus, resten är kortbutiker med eget webblager. ----
let plats=null,ungefar=false,platslage='',nartyp='',narvisas=12;
const RAD=Math.PI/180,avstand=(a,b)=>{const x=Math.sin((b[0]-a[0])*RAD/2)**2+Math.cos(a[0]*RAD)*Math.cos(b[0]*RAD)*Math.sin((b[1]-a[1])*RAD/2)**2;return 12742*Math.asin(Math.sqrt(x))};
const kmText=k=>plats&&ungefar?(k<1.5?'1\u00a0km':Math.round(k)+'\u00a0km'):k<.95?Math.max(1,Math.round(k*10))*100+'\u00a0m':k<9.95?k.toFixed(1).replace('.',',')+'\u00a0km':Math.round(k)+'\u00a0km';
const bort=k=>(plats?(ungefar?'Cirka ':'')+kmText(k)+' bort':kmText(k)+(k<30?' från centrum':' från '+L.stad));
const utgang=()=>plats||ORTLAGE[L.stad]||null;
const dagens=()=>{const d=new Date();return`${d.getFullYear()}-${String(d.getMonth()+1).padStart(2,'0')}-${String(d.getDate()).padStart(2,'0')}`};
// Dagens tider visas bara om de är lästa i dag, annars står ingenting.
const oppet=hus=>{const o=L.oppet,t=o&&o.dag===dagens()&&o.hus?.[hus];if(!t)return'';if(t==='stängt')return'Stängt i dag';
  const[a,z]=t.split('-'),d=new Date(),nu=String(d.getHours()).padStart(2,'0')+':'+String(d.getMinutes()).padStart(2,'0');return nu<a?'Öppnar '+a:nu<z?'Öppet till '+z:'Stängt för i dag'};
const naraButiker=()=>{const fran=utgang(),hyllor=new Map(),web=new Map(),vet=new Set();
  for(const v of varor){if(!mitt(v))continue;if(v.hus){vet.add(v.butik);for(const h in v.hus){const k=v.butik+'|'+h;if(!hyllor.has(k))hyllor.set(k,[]);hyllor.get(k).push({v,fa:v.hus[h]===1})}}web.set(v.butik,(web.get(v.butik)||0)+1)}
  return PLATSER.map(([butik,ort,adress,la,lo,url])=>{const varuhus=HYLLOR.has(butik),h=varuhus?hyllor.get(butik+'|'+ort)||[]:[];
    return{butik,ort,adress,la,lo,url,varuhus,namn:kedja(butik)+' '+husnamn(ort),hyllan:h.sort((a,b)=>(a.v.kr||1e9)-(b.v.kr||1e9)),vet:varuhus&&(vet.has(butik)||(L.butiker||[]).some(b=>b.namn===butik&&b.ok)),web:varuhus?0:web.get(butik)||0,km:fran?avstand(fran,[la,lo]):null}}).sort((a,b)=>a.km-b.km)};
const vagen=b=>'https://www.google.com/maps/dir/?api=1&destination='+encodeURIComponent(kedja(b.butik)+', '+b.adress);
const enVara=v=>viaUrl.get(v.url)||{alla:[v],v,kr:v.kr||0,max:v.kr||0,mitt:v.kr||0,butiker:1,typ:v.typ,set:v.set||'',sprak:v.sprak||'',nyckel:v.nyckel||'',namn:v.namn,bild:v.bild};
const hyllvaror=(b,far,antal)=>{const w=el('div','',far,'varor');for(const{v,fa}of b.hyllan.slice(0,antal)){const a=el('button','',w,'vara');bildruta(v,a);const m=el('div','',a);el('b',v.namn,m);el('span',fa?'Få kvar':'I lager',m);el('div',v.pris||'',a,'siffra');a.onclick=()=>visaBlad(enVara(v))}
  if(b.hyllan.length>antal)el('button',`Och ${st(b.hyllan.length-antal,'vara','varor')} till`,w,'lank').onclick=()=>visaButik(b)};
const fragaPlats=()=>{if(platslage==='hamtar')return;platslage='hamtar';if(flik==='automater')AUTOMAT.rita();else ritaNara();T.plats?T.plats():nyPlats()};
// Lite noggrannhet räcker långt, men då ska det inte se exakt ut.
window.nyPlats=(la,lo,nej,meter)=>{if(la&&lo){plats=[la,lo];ungefar=meter>400;platslage=''}else platslage=nej?'nej':'miss';if(flik==='nara')ritaNara();else if(flik==='automater')AUTOMAT.rita();else rita()};
const ritaNara=()=>{const alla=naraButiker(),k=$('narkort'),f=$('franvar'),p=$('platsknapp'),har=alla.filter(b=>b.hyllan.length),b=har[0];
  f.textContent='';f.append(platslage==='hamtar'?'Letar efter din plats':plats?(ungefar?'Från din ungefärliga plats':'Från din plats'):platslage==='nej'?utgang()?(T.webb?'Webbläsaren':'Appen')+' får inte se din plats. Räknat från ':(T.webb?'Webbläsaren':'Appen')+' får inte se din plats':platslage==='miss'?utgang()?'Hittade inte din plats. Räknat från ':'Hittade inte din plats':'Räknat från ');if(!utgang()&&platslage==='')f.textContent='Vi behöver veta ungefär var du är';else if(!plats&&platslage!=='hamtar'&&utgang())el('b','centrala '+L.stad,f);
  p.textContent=platslage==='nej'&&T.platsInstallning?'Inställningar':platslage==='nej'?'Prova igen':plats?'Uppdatera':'Använd min plats';p.disabled=platslage==='hamtar';p.className='knapp'+(plats?' ihalig':'');p.onclick=()=>platslage==='nej'&&T.platsInstallning?T.platsInstallning():fragaPlats();
  k.textContent='';
  if(!utgang()&&!plats){el('h1','Var är du?',k);el('p',platslage==='nej'&&T.platshjalp?T.platshjalp():'Tryck på Använd min plats, så visar vi närmaste butik.',k);if(T.webb)el('button','Välj ort i stället',el('div','',k,'rad'),'knapp').onclick=()=>$('namn').click()}
  else if(!b){el('h1',!L.spelen.includes('pokemon')?'Kortbutiker nära dig':varor.some(v=>v.hus)?'Slut i alla hyllor just nu':'Hyllorna läses in',k);el('p',L.spelen.includes('pokemon')?'Kortbutikerna nedan har kort i webblagret.':'Åhléns hyllor visar vi bara för Pokémon. Titta i Spana om någon sett dina kort.',k)}
  else{el('p','Närmast med kort i hyllan',k);el('h1',b.namn,k);el('p',[bort(b.km),oppet(b.ort)].filter(Boolean).join('. ')+'.',k);el('p',b.adress,k).style.fontWeight=400;hyllvaror(b,k,3);
    const r=el('div','',k,'rad');lank(el('a','Visa vägen',r,'knapp'),vagen(b));el('button','Om butiken',r,'knapp ihalig').onclick=()=>visaButik(b)}
  const t=$('nartyper');t.textContent='';for(const[v,text]of[['','Alla'],['har','Har i hyllan'],['kort','Kortbutiker']])chip(t,text,nartyp===v,()=>{nartyp=v;narvisas=12;ritaNara()});
  const lista=(utgang()?alla:[]).filter(x=>!nartyp||(nartyp==='har'?x.hyllan.length:!x.varuhus)),u=$('narlista');u.textContent='';
  for(const x of lista.slice(0,narvisas)){const a=el('button','',u,'butik'),[tal,enhet]=kmText(x.km).split('\u00a0'),d=el('div',tal,a,'km');el('small',enhet,d);const m=el('div','',a);el('b',x.namn,m);el('span',x.adress,m);const o=x.varuhus?oppet(x.ort):'Kortbutik';if(o)el('span',o,m);
    if(x.hyllan.length)el('i',st(x.hyllan.length,'vara','varor'),a,'har');else el('i',x.varuhus?x.vet?'Slut':'':'',a);a.onclick=()=>visaButik(x)}
  $('mernara').hidden=lista.length<=narvisas;
  $('narhjalp').textContent=(L.kollat&&!T.exempel?`Hyllorna lästes ${nar(L.kollat)}. `:'')+'Åhléns, Lekia, SF Bokhandeln och Webhallen visar lagret för varje butik. Kortbutikernas hyllor ser vi inte, så kolla med dem innan du åker. Din plats används bara i '+(T.webb?'din egen webbläsare.':'telefonen.');
};
const visaButik=x=>{oppen=[x];const b=$('blad');b.textContent='';const topp=el('div','',b,'topp gulyta enkel'),k=el('button','×',b,'bort stang');k.setAttribute('aria-label','Stäng');k.onclick=stang;
  const o=el('div','',topp);el('h2',x.namn,o).id='bladnamn';el('p',[x.km==null?'':bort(x.km),x.varuhus?oppet(x.ort):''].filter(Boolean).join('. '),o);el('p',x.adress,o);
  const val=el('div','',b,'val');lank(el('a','Visa vägen',val,'knapp'),vagen(x));lank(el('a',x.varuhus?'Telefon och tider':'Öppettider',val,'knapp ihalig'),x.url);
  if(x.hyllan.length){el('h3','I hyllan just nu',b);hyllvaror(x,b,20)}else if(x.butik==='Gekås'){el('p','Gekås visar inte sitt lager på nätet. '+(T.webb?'Fråga varuhuset innan du åker.':'Vi larmar när de skriver om kort, och när någon i varuhuset tipsar.'),b,'hjalp');if(L.spana)el('button','Ser du kort här? Tipsa',el('div','',b,'val ett'),'knapp').onclick=()=>oppnaTips()}else el('p',x.varuhus?x.vet?T.webb?'Inga kort i hyllan just nu.':'Inga kort i hyllan just nu. Du får larm när de fyller på, om du valt orten.':'Vi har inte fått kontakt med butiken ännu.':x.web?`Butiken säljer samlarkort och har ${st(x.web,'vara','varor')} i sitt webblager. Vi ser inte vad som står i hyllan, så kolla med dem innan du åker.`:'Butiken säljer samlarkort. Vi ser inte vad som står i hyllan, så kolla med dem innan du åker.',b,'hjalp');
  if(x.web)el('div','',b,'val').append((()=>{const n=el('button','Se webblagret',null,'knapp ihalig');n.onclick=visaLager({ord:x.butik});return n})());
  b.hidden=$('skugga').hidden=false;b.scrollTop=0;document.body.classList.add('last')};
// Raden på första fliken: närmaste butik med kort i hyllan
const ritaNarmast=()=>{const n=$('narmast'),b=utgang()&&naraButiker().find(b=>b.hyllan.length);n.hidden=!b||b.km>150;if(n.hidden)return;
  n.innerHTML='<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 21.5s-7-6.6-7-12a7 7 0 0 1 14 0c0 5.4-7 12-7 12z"/><path d="M12 6.5l2.2 3-2.2 3-2.2-3z"/></svg>';const d=el('div','',n);el('b','Närmast med kort i hyllan',d);el('span',[b.namn,oppet(b.ort)].filter(Boolean).join('. '),d);el('div',kmText(b.km),n,'siffra');n.onclick=()=>till('nara')};


// ---- Spana: jägare tipsar varandra om kort i hyllan. Bara val ur fasta listor, och bara den som står i butiken kan tipsa. ----
const TIPSLIV=216e5,VAD=[['booster','Booster'],['etb','Elite Trainer Box'],['display','Booster box'],['lek','Startlek'],['ovrigt','Tins och boxar']];
let HB=null,raTips=[],tipsLast=0;
const laddaButiker=()=>HB?Promise.resolve():new Promise(klar=>{const s=document.createElement('script');s.src='butiker.js';s.onload=()=>{HB=new Map(HYLLBUTIKER.split('\n').map(r=>{const[id,namn,adress,la,lo]=r.split('|');return[id,{id,namn,adress,la:+la,lo:+lo}]}));klar()};s.onerror=()=>klar();document.head.append(s)});
const alder=t=>{const m=Math.max(0,Math.round((Date.now()-t)/6e4));return m<1?'nyss':m<60?`för ${m}\u00a0min sedan`:`för ${Math.floor(m/60)}\u00a0tim sedan`};
// En rad per butik och kortspel. Det senaste tipset gäller, och de som sett samma sak räknas ihop.
const sedda=()=>{const nu=Date.now(),g=new Map(),fran=utgang();if(!HB)return[];
  for(const t of raTips){if(nu-t.t>TIPSLIV||!L.spelen.includes(t.s)||!HB.has(t.b))continue;const k=t.b+'|'+t.s;g.has(k)?g.get(k).push(t):g.set(k,[t])}
  return[...g.values()].map(l=>{l.sort((a,b)=>b.t-a.t);const n=l[0],finns=n.l!=='slut',lika=l.filter(t=>(t.l!=='slut')===finns),b=HB.get(n.b);
    const osaker=finns&&(nu-n.t>108e5||l.some(t=>t.l==='slut'&&n.t-t.t<36e5));
    return{b,spel:n.s,t:n.t,finns,osaker,lite:n.l==='lite',antal:lika.length,varor:VAD.filter(([k])=>lika.some(t=>t.v.includes(k))).map(x=>x[1]),mitt:l.find(t=>t.m),km:fran?avstand(fran,[b.la,b.lo]):null}})
    .sort((a,b)=>b.finns-a.finns||(a.km+(nu-a.t)/36e5*8)-(b.km+(nu-b.t)/36e5*8))};
const vadSett=t=>[SPEL[t.spel],t.varor.join(', ')].filter(Boolean).join(': ');
const jagareText=n=>n===1?'En jägare har sett det':n+' jägare har sett det';
const lage=t=>!t.finns?['Tomt','slut']:t.osaker?['Osäkert','slut']:t.lite?['Få kvar','gul']:['Finns','gul'];
const seddRad=(t,u)=>{const a=el('button','',u,'butik'),[tal,enhet]=t.km==null?['','']:kmText(t.km).split('\u00a0'),d=el('div',tal,a,'km');el('small',enhet,d);
  const m=el('div','',a);el('b',t.b.namn,m);el('span',vadSett(t),m);el('span',(t.antal>1?t.antal+' jägare, ':'')+alder(t.t),m);const[text,k]=lage(t);el('i',text,a,k==='gul'?'har':'');a.onclick=()=>visaTips(t)};
const ritaSpana=()=>{const alla=sedda(),nara=alla.filter(t=>t.km==null||t.km<=40),b=nara.find(t=>t.finns&&!t.osaker)||nara.find(t=>t.finns),k=$('spanakort'),u=$('spanalista');k.textContent=u.textContent='';
  if(b){const q=el('p','',k);el('span','Sett '+alder(b.t),q,'lapp '+(Date.now()-b.t<18e5?'rod':'svart'));if(b.osaker)el('span','Osäkert',q,'lapp slut');el('h1',b.b.namn,k);el('p',[jagareText(b.antal),b.km==null?'':bort(b.km)].filter(Boolean).join('. ')+'.',k);el('p',vadSett(b)+(b.lite?'. Nästan slut.':''),k).style.fontWeight=400;
    const r=el('div','',k,'rad');lank(el('a','Visa vägen',r,'knapp'),vagenTill(b.b));el('button','Om tipset',r,'knapp ihalig').onclick=()=>visaTips(b)}
  else{el('h1',HB?'Bli först med att tipsa':'Tipsen läses in',k);el('p',HB?`Ingen har sett kort nära ${plats?'dig':L.stad} de senaste timmarna. Ser du något i hyllan? Berätta, så hinner fler dit.`:'Ett ögonblick.',k)}
  const rest=nara.filter(t=>t!==b),langt=alla.filter(t=>!nara.includes(t));
  $('spanarubrik').hidden=!rest.length;for(const t of rest.slice(0,30))seddRad(t,u);
  const v=$('spanalangt');v.textContent='';if(langt.length){el('h2','Längre bort',v);for(const t of langt.slice(0,15))seddRad(t,v)}
  $('spananytt').firstChild.textContent=tipsLast?'Hämtat '+(Date.now()-tipsLast<6e4?'nyss':alder(tipsLast)):'Hämtar tips'};
const vagenTill=b=>'https://www.google.com/maps/dir/?api=1&destination='+b.la+','+b.lo;
window.nyaTips=()=>{try{const d=JSON.parse(T.tips?.()||'{}');raTips=d.tips||[];tipsLast=d.kollat||0}catch{raTips=[]}$('spananytt').classList.remove('hamtar');if(raTips.length&&!HB)laddaButiker().then(()=>rita());else if(L.stad&&!byter&&(flik==='spana'||flik==='drops'))rita()};
// Raden på första fliken: senaste säkra tipset i närheten
const ritaSett=()=>{const n=$('settrad'),b=L.spana&&sedda().find(t=>t.finns&&!t.osaker&&t.km!=null&&t.km<=40);n.hidden=!b;if(!b)return;n.innerHTML=OGA;const d=el('div','',n);el('b','Sett i hyllan '+alder(b.t),d);el('span',b.b.namn+(b.antal>1?`, ${b.antal} jägare`:''),d);el('div',kmText(b.km),n,'siffra');n.onclick=()=>till('spana')};
const OGA='<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M2 12s3.600-6.500 10-6.500S22 12 22 12s-3.600 6.500-10 6.500S2 12 2 12z"/><circle cx="12" cy="12" r="2.800"/></svg>';

const oppnaBlad=(rubriken,...rader)=>{const b=$('blad');b.textContent='';const topp=el('div','',b,'topp gulyta enkel'),k=el('button','×',b,'bort stang');k.setAttribute('aria-label','Stäng');k.onclick=stang;const o=el('div','',topp);el('h2',rubriken,o).id='bladnamn';for(const r of rader)if(r)el('p',r,o);b.hidden=$('skugga').hidden=false;document.body.classList.add('last');return b};
const visaTips=t=>{oppen=[t];const b=oppnaBlad(t.b.namn,[t.km==null?'':bort(t.km),t.b.adress].filter(Boolean).join('. '));b.scrollTop=0;
  for(const x of sedda().filter(x=>x.b===t.b)){const r=el('div','',b,'settrad'),[text,k]=lage(x);el('span',text,r,'lapp '+k);const d=el('div','',r);el('b',vadSett(x),d);el('span',(x.finns?jagareText(x.antal):x.antal===1?'En jägare såg tom hylla':x.antal+' jägare såg tom hylla')+', senast '+alder(x.t)+'.'+(x.osaker?' Det kan ha hunnit ta slut.':''),d);
    if(x.mitt)el('button','Ta bort mitt tips',d,'lank').onclick=e=>{e.target.disabled=true;T.angraTips(x.b.id,x.spel)}}
  const v=el('div','',b,'val');lank(el('a','Visa vägen',v,'knapp'),vagenTill(t.b));el('button','Jag är här nu',v,'knapp ihalig').onclick=()=>oppnaTips({butik:t.b.id,spel:t.spel});
  el('p','Tipsen kommer från andra jägare och försvinner efter 6 timmar. Hyllan kan ha hunnit ändras.',b,'fin')};
window.angratSvar=fel=>{if(fel)return sagTill('Tipset finns kvar',fel);stang();sagTill('Tipset är borttaget','Andra jägare ser det inte längre.')};

let tp=null;
// Tipset når dem som valt en ort inom 25 km från butiken.
const trakt=b=>{const o=ORTLAGE[L.stad];return o&&avstand(o,[b.la,b.lo])<=25?'i '+L.stad:'i närheten'};
const oppnaTips=(forval={})=>{tp={steg:'letar',butiker:[],butik:'',hylla:'',spel:L.spelen.find(k=>TIPSSPEL.includes(k))||'pokemon',varor:new Set(),onskad:forval.butik||'',...TIPSSPEL.includes(forval.spel)?{spel:forval.spel}:{}};oppen=[tp];ritaTips();laddaButiker().then(()=>T.platsExakt())};
// Står man inom 200 meter från butiken, med hänsyn till hur säker platsen är, räknas man som på plats.
window.nyExakt=(la,lo,meter,fel)=>{if(!tp||oppen?.[0]!==tp)return;if(fel||!HB){tp.steg=fel||'miss';return ritaTips()}
  if(meter>250){tp.steg='grov';return ritaTips()}
  const l=[...HB.values()].map(b=>({b,km:avstand([la,lo],[b.la,b.lo])})).sort((a,b)=>a.km-b.km).slice(0,12),har=l.filter(x=>x.km<=.2+Math.min(meter,150)/1000).slice(0,6);
  tp.narmast=l[0];tp.butiker=har.map(x=>x.b);tp.steg=har.length?'klar':'borta';tp.butik=(tp.butiker.find(b=>b.id===tp.onskad)||tp.butiker[0])?.id||'';ritaTips()};
const TIPSFEL={nej:['Appen behöver se var du är','Bara den som står i butiken kan tipsa. Platsen används i telefonen och skickas aldrig vidare.','Inställningar',()=>T.appInstallning()],oexakt:['Slå på exakt plats','Med ungefärlig plats vet appen inte vilken butik du står i. Platsen stannar i telefonen.','Inställningar',()=>T.appInstallning()],
  miss:['Hittar inte din plats','Kolla att plats är påslaget i telefonen och prova igen. Nära dörren går det ofta bättre.','Prova igen'],grov:['Platsen är för osäker','Gå närmare dörren eller ett fönster och prova igen.','Prova igen'],lats:['Platsen går inte att lita på','En app i telefonen hittar på platser. Stäng av den och prova igen.','Prova igen']};
const ritaTips=()=>{const t=tp,s=t.steg;
  if(s==='letar'){const b=oppnaBlad('Vilken butik står du i?','Letar efter butiken.');el('div','',b,'letar');return}
  if(s==='borta'){const n=t.narmast,b=oppnaBlad('Du är inte i en butik','Bara den som står vid hyllan kan tipsa. Det är därför man kan lita på tipsen.');el('p',n?`Närmast är ${n.b.namn}, ${n.km<.95?Math.max(1,Math.round(n.km*10))*100+' m':n.km.toFixed(1).replace('.',',')+' km'} bort.`:'',b,'hjalp');const v=el('div','',b,'val');el('button','Prova igen',v,'knapp').onclick=()=>oppnaTips({butik:t.onskad,spel:t.spel});el('button','Butiken saknas',v,'knapp ihalig').onclick=()=>T.tyck?.();return}
  if(TIPSFEL[s]){const[h,p,knapp,gor]=TIPSFEL[s],b=oppnaBlad(h,p);el('div','',b,'val');el('button',knapp,b.lastChild,'knapp').onclick=gor||(()=>oppnaTips({butik:t.onskad,spel:t.spel}));return}
  const upp=$('blad').scrollTop,butik=t.butiker.find(b=>b.id===t.butik),b=oppnaBlad('Vad ser du i hyllan?',butik.namn+(butik.adress?', '+butik.adress:''));
  const rad=(rubrik,klass)=>{if(rubrik)el('h3',rubrik,b);return el('div','',b,'chips '+(klass||''))};
  if(t.butiker.length>1){const r=rad('Rätt butik?');for(const x of t.butiker)chip(r,x.namn,x.id===t.butik,()=>{t.butik=x.id;ritaTips()})}
  const h=el('div','',b,'hyllval');for(const[k,text,under]of[['finns','Det finns kort',''],['lite','Nästan slut',''],['slut','Tomt','']]){const x=el('button',text,h);x.setAttribute('aria-pressed',t.hylla===k);x.dataset.k=k;x.onclick=()=>{t.hylla=k;ritaTips()}}
  const g=rad('Vilket kortspel?','svep');for(const k of[...L.spelen.filter(k=>TIPSSPEL.includes(k)),...TIPSSPEL.filter(k=>!L.spelen.includes(k))])chip(g,SPEL[k],t.spel===k,()=>{t.spel=k;if(k!=='pokemon')t.varor.delete('etb');const x=g.scrollLeft;ritaTips();$('blad').querySelector('.svep').scrollLeft=x});
  if(t.hylla!=='slut'){const r=rad('Vad finns? Välj det du ser.');for(const[k,text]of VAD)if(k!=='etb'||t.spel==='pokemon')chip(r,text,t.varor.has(k),()=>{t.varor.has(k)?t.varor.delete(k):t.varor.add(k);ritaTips()})}
  const v=el('div','',b,'val ett'),k=el('button',t.skickar?'Skickar':t.hylla?'Tipsa jägarna '+trakt(butik):'Välj vad du ser först',v,'knapp');k.id='skickatips';k.disabled=!t.hylla||t.skickar;k.onclick=()=>{t.skickar=true;ritaTips();T.tipsa(t.butik,t.spel,t.hylla,JSON.stringify(t.hylla==='slut'?[]:[...t.varor]))};
  el('p','Andra ser butiken, kortspelet och tiden, aldrig vem du är. Tipset försvinner efter 6 timmar.',b,'fin');b.scrollTop=upp};
window.tipsSvar=fel=>{if(!tp)return;tp.skickar=false;if(fel){sagTill('Tipset gick inte iväg',fel);if(oppen?.[0]===tp)ritaTips();return}const b=HB.get(tp.butik);stang();tp=null;if(flik!=='spana')till('spana');sagTill('Tack för tipset','Nu ser jägarna '+trakt(b)+' det.')};

// ---- Varan i detalj: alla butiker som har den, billigast först ----
let oppen=null;
const stang=()=>{T.efter?.();oppen=null;$('blad').hidden=$('skugga').hidden=true;document.body.classList.remove('last')};
// ---- Korgen: hela köpet, billigast med frakten inräknad. Uträkningen finns i korg.js, samma fil som på packtown.se. ----
const korgid=p=>hemsideid(p.alla[0].jfr?p.nyckel:p.alla[0].url);
let korgS=null,korgkarta=null,korgigang=false;
const korghitta=id=>{const l=sokbart();if(l!==korgS){korgS=l;korgkarta=new Map(l.map(p=>[korgid(p),p]))}return korgkarta.get(id)||tbkarta.get(id)};
const korgval=(p,far)=>{const id=korgid(p),i=KORG.har(id),k=el('button',i?'Ligger i korgen. Visa den':'Lägg i korgen',far,'knapp ikorg'+(i?'':' ihalig'));k.onclick=()=>{if(KORG.har(id))return till('korg');KORG.lagg({id,namn:p.namn,bilder:bilder(p),set:p.set,typ:p.typ,spel:p.spel});const ny=korgval(p,far);k.replaceWith(ny)};return k};
const tillIKorg=()=>KORG.lista().some(x=>SORT[x.spel]);
const ritaKorg=()=>{if(KORG.lista().some(x=>!SORT[x.spel]&&!korghitta(x.id)))hamtaAndra();if(tillIKorg())hamtaTill();if(korgigang)return KORG.rita();korgigang=true;
  KORG.starta({rot:()=>flik==='korg'?$('korg'):null,hitta:korghitta,erbjudanden:p=>p.alla.filter(v=>v.nat!==false&&v.kr).map(v=>({butik:kedja(v.butik),kr:v.kr,url:v.url,namn:v.namn,vid:v.vid})),
    bild:(x,far)=>{far.classList.add('yta');foto(x.alla?x:{alla:(x.bilder||[]).map(bild=>({bild})),set:x.set,typ:x.typ},far)},lank,annons:T.webb?T.annons:null,visa:p=>visaBlad(p),klar:()=>(varor.length>0||T.exempel)&&(!!TB||!!tbFel||!tillIKorg()),kollat:()=>L.kollat?nar(L.kollat).replace(/ sedan$/,''):'',
    saga:(text,gor)=>{const[a,b]=text.split('. ');sagTill(a,b?'Tryck här för att ångra':'');$('notis').onclick=gor?()=>{$('notis').hidden=true;$('notis').onclick=null;gor()}:null},upp:()=>scrollTo(0,0),bladdra:()=>till('drops'),bred:matchMedia('(min-width:900px)').matches,
    dela:t=>T.dela(t),fel:t=>T.felpris?T.felpris(t):T.tyck(),frakt:async()=>{const r=await fetch('https://raw.githubusercontent.com/WissamRipple/Packdrop/frakt/frakt.json');if(!r.ok)throw r.status;return r.json()}})};
// Förboka: samma lista och samma vy som på hemsidan. Kortspelen man valt i appen styr inte här, för det som är på gång vill man se.
let forbokTid=0;
const ritaForboka=()=>{if(forbokTid){if(Date.now()-forbokTid>3e5){forbokTid=Date.now();FORBOK.ladda()}return FORBOK.rita()}forbokTid=Date.now();
  FORBOK.starta({rot:()=>flik==='forboka'?$('forbok'):null,spel:SPEL,lank,annons:T.webb?T.annons:null,kalender:(s,k)=>T.webb?T.kalender(s,k):T.kalender?T.kalender(s.titel,s.text,s.start,FORBOK.google(s)):T.oppna(FORBOK.google(s)),bild:(v,far)=>{far.classList.add('yta');foto({alla:[v],set:v.set,typ:v.typ},far)},
    hamta:async()=>{const r=await fetch('https://raw.githubusercontent.com/WissamRipple/Packdrop/data/forbok.json');if(!r.ok)throw r.status;return r.json()}})};
// ---- Önskelistan: det man jagar blir en länk till packtown.se/lista. Rutan och länken är samma som på hemsidan. ----
const onskesaker=()=>{const m=minne('mina')||{},alla=sokbart(),laget=(p,x)=>p?.kr?`${kronor(p.kr)} hos ${kedja(p.v.butik)}`:varor.length?'Slut just nu':'';
  return[...L.jakt].reverse().map(j=>{const{vad}=delaJakt(j),x=m[vad];
    if(vad[0]==='='){const n=vad.slice(1),p=alla.filter(p=>p.nyckel===n).sort((a,b)=>(a.kr||1e9)-(b.kr||1e9))[0];return{namn:p?.namn||x?.namn||nyckelnamn(n),under:laget(p),visa:p||x,set:n.split('|')[0],sak:{t:'n',v:n}}}
    const p=vad[0]!=='@'&&alla.find(p=>p.alla.some(v=>jaktord(v)===vad));if(p||x&&vad[0]!=='@')return{namn:p?.namn||x.namn,under:laget(p),visa:p||x,set:p?.set||'',sak:{t:'v',id:p?korgid(p):x.id||'',v:p?p.v.namn:x.namn}};
    const ord=vad.replace(/^@/,''),t=alla.filter(p=>p.kr&&p.alla.some(v=>jagarV(v,vad))).sort(popularast);return{namn:(vad[0]==='@'?'Allt från ':'Allt med ')+ord,under:t.length?`${st(t.length,'vara','varor')} i lager, från ${kronor(Math.min(...t.map(p=>p.kr)))}`:varor.length?'Slut just nu':'',visa:t.find(p=>p.bild),set:ord,sak:{t:'s',v:ord}}})};
const delaLista=()=>{const b=oppnaBlad('Dela din önskelista','Den som får länken ser var allt finns i Sverige och vilken butik som är billigast.');oppen=['lista'];b.scrollTop=0;const r=el('div','',b,'onskeruta');
  LISTA.ruta(r,{saker:onskesaker().map(x=>({...x,bild:f=>foto({...(x.visa||{}),set:x.set},f)})),dela:d=>T.dela(d.text+' '+d.url)})};
// Automater: samma lista och karta som på hemsidan. Utan din plats räknas avståndet från orten du valt.
// Mätaren ritas bara en gång, så att en mätning ligger kvar när något annat på sidan ändras.
$('matrad').firstChild.innerHTML=CENTRERA.TECKNING;$('matrad').onclick=()=>till('centrera');
const ritaCentrera=()=>{ritaHittaval();if(!$('centrera').firstChild)CENTRERA.starta({rot:()=>$('centrera'),upp:()=>scrollTo(0,0)})};
let automatTid=0;
const ritaAutomater=()=>{if(automatTid){if(Date.now()-automatTid>6e5){automatTid=Date.now();AUTOMAT.ladda()}return AUTOMAT.rita()}automatTid=Date.now();
  AUTOMAT.starta({rot:()=>flik==='automater'?$('automater'):null,lank,tipsa:()=>T.tipsaAutomat?T.tipsaAutomat():T.tyck(),
    plats:()=>({ll:utgang(),exakt:!!plats,cirka:!plats||ungefar,namn:plats||!utgang()?'dig':'centrala '+L.stad,letar:platslage==='hamtar',fel:platslage==='nej'?T.webb?T.platshjalp():'Appen får inte se din plats. Tryck igen för att öppna inställningarna.':platslage==='miss'?'Hittade inte din plats just nu. Prova igen om en stund.':''}),
    fraga:()=>platslage==='nej'&&T.platsInstallning?T.platsInstallning():fragaPlats(),
    hamta:async()=>{const r=await fetch('https://raw.githubusercontent.com/WissamRipple/Packdrop/automater/automater.json');if(!r.ok)throw r.status;return r.json()}})};
const korgantal=()=>{const n=KORG.antal(),e=$('korgantal');e.textContent=n;e.hidden=!n;$('korgknapp').setAttribute('aria-label',n?`Korgen, ${n} varor`:'Korgen')};KORG.lyssna(korgantal);korgantal();$('korgknapp').onclick=()=>till(flik==='korg'?'drops':'korg');
const visaBlad=(p,d)=>{HEM.ladda(()=>{if(oppen&&oppen[0]===p&&oppen[1]===d&&!$('blad').hidden){const y=$('blad').scrollTop;visaBlad(p,d);$('blad').scrollTop=y}});oppen=[p,d];const v=d?d.v:p.v,b=$('blad');b.textContent='';
  const topp=el('div','',b,'topp gulyta');bildruta(d&&d.v.bild?d.v:p||v,topp);const x=el('button','×',b,'bort stang');x.setAttribute('aria-label','Stäng');x.onclick=stang;
  const o=el('div','',topp);el('h2',d?v.namn:p.namn,o).id='bladnamn';el('p',[v.spel==='ovriga'?'':vadnamn(v.spel),SPRAK[v.sprak],p?.fler?p.fler+' varianter':'',p&&p.butiker>1?p.butiker+' butiker':''].filter(Boolean).join(', '),o);
  const slut=d?.status==='slut',visas=slut&&p?p.v:v;
  if(!slut||p){const k=el('div','',b,'kopa'),pris=el('div','',k);el('div',visas.pris||'Se priset hos butiken',pris,'siffra');el('span',(p&&p.kr&&krFor(visas)<=p.kr&&p.butiker>1?'Billigast hos ':'Hos ')+kedja(visas.butik)+(visas.nat===false&&visas.hus?', i hyllan':''),pris);if(HEM.text(visas)&&visas.kr)el('span',HEM.text(visas),pris).style.display='block';const kt=el('div','',k,'ktill');lank(el('a','Till butiken',kt,'knapp'),visas.url);if(visas.annons)el('small','Annonslänk',kt);KOD.las(L.butiker);KOD.ruta(visas.butik,b);if(p&&visas.url===p.v.url)PRIS.ruta(p,b);if(p)HEM.ruta(p,b,(a,u,w)=>{lank(a,u);return!!w.annons});if(p&&p.kr&&!SORT[v.spel]){const ord=jaktord(p.v),tak=takFor(ord);PRISLARM.ruta({pris:p.kr,tak,satt:n=>{sattTak(ord,p.v,n,p);visaBlad(p,d)},bort:()=>{sattTak(ord,p.v,0,p);visaBlad(p,d)},text:T.webb?'Här ser du det nästa gång du öppnar Packtown. Appen för Android säger till direkt.':'Telefonen plingar när någon butik går under priset. Bara du vet vad du väntar på.'},b)}}
  if(d){const i=el('p','',b,'hjalp');lappar(d,i);i.append(slut?`Slut hos ${d.x.butik} igen. ${p?'Här är den billigaste som finns.':T.webb?'':'Jaga den, så säger vi till nästa gång.'}`:`${d.x.rubrik} ${nar(d.x.tid)}`)}
  const vad=jaktord(v),pa=L.jakt.some(j=>delaJakt(j).vad===vad),val=el('div','',b,'val');
  if(p?.alla.some(w=>w.nat!==false&&w.kr))korgval(p,val);
  if(!SORT[v.spel])el('button',pa?'Du jagar den':'Jaga den här',val,'knapp ihalig'+(pa?' pa':'')).onclick=()=>{pa?slappJakt(vad):laggTill(vad,v);visaBlad(p,d)};
  el('button','Tipsa en vän',val,'knapp ihalig').onclick=()=>{const w=p?.alla.find(w=>w.kr);T.dela(`${SORT[v.spel]?p.namn:v.namn}${visas.pris?' för '+visas.pris:''} hos ${kedja(visas.butik||d?.x.butik)}! Kolla Packtown: ${w?'https://packtown.se/?vara='+hemsideid(w.jfr?p.nyckel:w.url):visas.url}`)};
  if(SORT[v.spel])val.lastChild.classList.add('hel');
  const sk=p&&window.TILLBEHOR?.skydd(p);if(sk)el('button',sk.text,b,'skydd').onclick=()=>{$('sokvara').value=sk.sok;sokFran='';hitta('tillbehor',sk.sort)};
  const k=p?p.alla.filter(w=>w.kr):[];
  if(k.length>2&&p.max>p.kr){el('h3','Vad butikerna tar just nu',b);const w=el('div','',b,'linje'),X=n=>(n-p.kr)/(p.max-p.kr)*1000;
    w.innerHTML=`<svg viewBox="0 0 1000 80" preserveAspectRatio="none" aria-hidden="true"><path d="M0 20H1000" stroke="#4a473f" stroke-width="6" vector-effect="non-scaling-stroke" stroke-linecap="round"/></svg>`;
    w.style.position='relative';for(const y of[...k].reverse()){const i=el('i','',w);i.style.cssText=`position:absolute;top:39px;left:calc(30px + (100% - 60px)*${X(y.kr)/1000});width:${y===k[0]?20:13}px;height:${y===k[0]?20:13}px;border-radius:99px;background:${y===k[0]?'#ffd500':'#8d8776'};border:2px solid var(--yta);transform:translate(-50%,-50%)`}
    const tx=(kr,l,t)=>{const i=el('span',t,w);i.style.cssText=`position:absolute;top:54px;font-size:14px;color:var(--dov);${l}`};tx(p.kr,'left:20px',kronor(p.kr));tx(p.max,'right:20px',kronor(p.max))}
  if(k.length>1){el('h3',st(p.butiker,'butik','butiker')+' har den',b);const h=el('div','',b,'hos');for(const w of k){const a=lank(el('a','',h),w.url),q=el('div','',a);q.append(kedja(w.butik));if(KOD.lapp(w.butik))el('span',KOD.lapp(w.butik),q);if(w.annons)el('span','Annonslänk',q);else if(!w.nat)el('span',w.hus?'I hyllan: '+(husNara(w).slice(0,3).join(', ')||'en bit bort')+(husNara(w).length>3?` och ${husNara(w).length-3} till`:''):'Hämtas i butiken',q);HEM.rad(w,el('div',w.pris,a,'siffra'))}}
  el('p',(SORT[v.spel]?tbkollat?'Läst '+nar(tbkollat)+'. ':'':L.kollat&&!T.exempel?'Läst '+nar(L.kollat)+'. ':'')+'Frakten är den butiken skriver på sin sida. Står det plus frakt vet vi inte vad den kostar.'+(T.webb&&(k.length?k:[visas]).some(w=>w.annons)?' Handlar du via en annonslänk kan butiken ge Packtown en liten del. Du betalar samma pris, och det påverkar inte ordningen här.':''),b,'fin');
  b.hidden=$('skugga').hidden=false;b.scrollTop=0;document.body.classList.add('last');T.efter?.()};
$('skugga').onclick=stang;

const sparaJakt=l=>T.valjJakt(JSON.stringify(l.slice(-60)));
const laggTill=(vad,v)=>{vad=vad.trim().replace(/\s+/g,' ').replace(/</g,'');if(!vad||L.jakt.some(j=>enkel(delaJakt(j).vad)===enkel(vad)))return;const g=v?.spel||'pokemon',nytt=v&&!L.spelen.includes(g),utan=v?.nat&&L.nat===false&&!iNarheten(v);sparaJakt([...L.jakt,vad]);if(v){const m=minne('mina')||{};m[vad]={namn:v.namn,bild:v.bild||'',kr:krFor(v),typ:v.typ||'',spel:g,...v.url?{id:hemsideid(v.jfr?v.nyckel:v.url)}:{}};minne('mina',Object.fromEntries(Object.entries(m).slice(-120)))}
  // Utan kortspelet bland ens egna skulle det aldrig larma.
  if(nytt)T.valjSpel(Object.keys(SPEL).filter(k=>k===g||L.spelen.includes(k)).join(','));L=las();sagTill('Du jagar '+jaktnamn(vad),T.webb?'Den ligger under Min jakt och överst när den finns i lager.':utan?'Slå på Nätbutiker under Min jakt, annars larmar den inte.':nytt?`Du följer ${SPEL[g]} nu också. Det plingar när den fylls på.`:'Det plingar när den fylls på.')};
const takFor=vad=>{const j=L.jakt.find(j=>delaJakt(j).vad===vad);return j?delaJakt(j).tak:0};
// Prislarmet är en jakt med ett högsta pris. Tar man bort priset ligger jakten kvar.
const sattTak=(vad,v,tak,p)=>{if(!harHjarta(vad))laggTill(vad,v);sparaJakt(L.jakt.map(j=>delaJakt(j).vad===vad?vad+(tak?' <'+tak:''):j));L=las();nyaHjartan();
  if(!tak)sagTill('Prislarmet är borta','Du jagar varan fortfarande.');else sagTill('Prislarm på '+kronor(tak),T.webb?'Du ser det överst när priset gått ner.':L.nat===false&&p?.alla.every(w=>w.nat&&!iNarheten(w))?'Slå på Nätbutiker under Min jakt, annars larmar den inte.':L.notiser===false?'Slå på notiser för Packtown, annars hörs den inte.':'Det plingar när den blir så billig.')};
const slappJakt=vad=>{sparaJakt(L.jakt.filter(j=>delaJakt(j).vad!==vad));L=las()};
// Minst ett kortspel måste vara valt. Pokémon står först, sedan i samma ordning som i listan.
const ritaSpelval=far=>{const x=far.scrollLeft;far.textContent='';for(const k in SPEL){const pa=L.spelen.includes(k);chip(far,SPEL[k],pa,()=>{const ny=pa?L.spelen.filter(x=>x!==k):Object.keys(SPEL).filter(x=>x===k||L.spelen.includes(x));if(ny.length)T.valjSpel(ny.join(','));else sagTill('Minst ett kortspel','Välj ett annat först, så kan du ta bort det här.')})}far.scrollLeft=x};
const ritaJakt=()=>{
  const j=$('jakter');j.textContent='';
  for(const hel of L.jakt){const{vad,tak}=delaJakt(hel),rad=el('div','',j,'jakt'),n=P.filter(p=>p.alla.some(v=>jagarV(v,hel))),b=el('button','',rad),kr=n.map(p=>Math.min(...p.alla.filter(v=>jagarV(v,hel)).map(v=>v.kr||1e9))).sort((a,b)=>a-b)[0];
    el('b',jaktnamn(vad),b);const dyr=tak&&!n.length?P.filter(p=>p.kr&&p.alla.some(v=>jagarV(v,vad))).map(p=>p.kr).sort((a,b)=>a-b)[0]:0;
    el('span',n.length?`${tak?'Under ditt pris nu':st(n.length,'vara','varor')+' i lager'}${kr<1e9?', från '+kronor(kr):''}`:dyr?`Från ${kronor(dyr)} nu, vi vaktar priset`:'Inget i lager, vi vaktar',b,n.length?'finns':'');
    b.onclick=()=>vad[0]==='='&&n.length?visaBlad(n[0]):visaLager(vad[0]==='@'?{set:vad.slice(1)}:{ord:vad[0]==='='?'':vad})();
    const x=el('button','×',rad,'bort');x.setAttribute('aria-label','Sluta jaga '+jaktnamn(vad));x.onclick=()=>slappJakt(vad);
    const f=el('label','Högst',rad,'tak'),i=el('input','',f);i.inputMode='numeric';i.placeholder='valfritt';i.value=tak||'';i.maxLength=6;f.append('kr');i.onchange=()=>{const k=+i.value.replace(/\D/g,'');sparaJakt(L.jakt.map(o=>o===hel?vad+(k?' <'+k:''):o))}}
  $('delalista').hidden=!L.jakt.length;const f=$('forslag');f.textContent='';for(const o of L.spelen.flatMap(k=>FORSLAG[k]||[]).filter(o=>!L.jakt.some(k=>enkel(jaktnamn(delaJakt(k).vad))===enkel(o))).slice(0,L.jakt.length?3:6))chip(f,'+ '+o,null,()=>laggTill('@'+o));
  $('jaktbara').setAttribute('aria-checked',!!L.jaktBara);$('jaktbara').hidden=!L.jakt.length;$('tyst').setAttribute('aria-checked',L.tyst!==false);

  ritaSpelval($('spelval'));$('tipsval').hidden=!L.spana;$('tipsval').setAttribute('aria-checked',!!L.tips);$('tipstext').textContent='Notis när någon ser kort nära '+(L.stad||'dig')+(ORTLAGE[L.stad]&&avstand(ORTLAGE[L.stad],ORTLAGE.Ullared)<=80&&L.stad!=='Ullared'?' eller på Gekås i Ullared':'');
  const mina=(L.typer||'').split(',').filter(Boolean),t=$('typer');t.textContent='';
  chip(t,'Allt',!mina.length,()=>T.valjTyper(''));
  for(const[k,text]of TYPER){const pa=mina.includes(k);chip(t,text,pa,()=>T.valjTyper((pa?mina.filter(m=>m!==k):[...mina,k]).join(',')))}
  const nat=L.nat!==false,annan=!harButik(L.stad),hit=NARA[L.stad]?.split('|').join(' och ')||L.stad,vr=$('var');vr.textContent='';
  if(!annan)chip(vr,'Butiker i '+hit,true,null).disabled=true;
  chip(vr,'Nätbutiker',nat,()=>T.valjNat(!nat));
  $('typhjalp').textContent=T.webb?'Nätbutikerna skickar till hela landet.':nat?'Nätbutikerna skickar till hela landet, så de larmar var du än bor.':annan?'Slå på nätbutikerna för att få larm.':'Du får bara larm från butiker i '+hit+'.';

  const but=(L.butiker||[]).map(b=>({...b,har:iNarheten(b),lager:b.lagerStad?Math.max(-1,...L.orter.map(s=>b.lagerStad[s]??-1)):b.lager})).sort((a,b)=>b.har-a.har||b.lager-a.lager);
  $('butikrubrik').textContent=but.length?`Vi vaktar ${st(new Set(but.map(b=>kedja(b.namn))).size,'butik','butiker')} åt dig`:'Butiker';
  const bu=$('butiker');bu.textContent='';
  for(const b of but){const a=lank(el('a','',bu),b.url),d=el('div','',a);el('b',b.namn,d);el('span',[b.har&&b.nat?'Finns i '+L.orter.filter(s=>b.stader.includes(s)).join(' och '):'',b.plats==='Webblagret'?'':b.plats].filter(Boolean).join('. '),d);
    if(!b.ok)el('i','Svarade inte',a,'fel');else if(b.lager>=0){const i=el('i','',a);el('div',String(b.lager),i,'siffra');i.append('i lager')}}
  if(!but.length)el('p','Butikerna visas så fort appen fått kontakt.',bu,'tomt');
  $('testa').hidden=!L.notiser;$('annonsval').hidden=!L.annonsval;
};

// När var man här sist? Det som fyllts på sedan dess märks Nytt för dig.
let forra=0,vilar=false;const besok=()=>{const nu=Date.now(),b=minne('besok')||{};forra=b.nu&&nu-b.nu>18e5?b.nu:b.forra||0;minne('besok',{nu,forra})};
document.addEventListener('visibilitychange',()=>{if(document.hidden){vilar=true;minne('besok',{nu:Date.now(),forra})}else if(vilar){vilar=false;const f=forra;besok();if(f!==forra){vaggVisat=24;if(flik==='drops'&&!oppen&&!byter&&L.stad)ritaDrops()}}});
window.rita=()=>{
  // Hjärtat har redan ritat om det som ändrats.
  if(Date.now()-hjartTid<700&&!byter){const fore=L.orter+'|'+L.nat+'|'+L.spelen;L=las();if(fore===L.orter+'|'+L.nat+'|'+L.spelen)return nyaHjartan()}
  const fore=L.orter+'|'+L.nat+'|'+L.spelen;L=las();if(fore!==L.orter+'|'+L.nat+'|'+L.spelen)rakna();const val=byter||!L.stad;
  $('val').hidden=!val;$('hem').hidden=val;if(val){ritaSpelval($('valspel'));return stang()}
  $('namn').textContent=L.stad;$('pa').hidden=L.notiser;
  $('n-spana').hidden=!L.spana;document.querySelector('nav div').classList.toggle('fem',!!L.spana);if(flik==='spana'&&!L.spana)flik='drops';
  $('sokrad').hidden=!['drops','lager','tillbehor'].includes(flik);$('sokvara').placeholder=flik==='tillbehor'?'Sök tillbehör':'Sök kort och packs';$('hittaval').hidden=!['lager','tillbehor','centrera'].includes(flik);document.body.classList.toggle('soker',(flik==='lager'||flik==='tillbehor')&&sokord().length>0);
  for(const f of['drops','spana','forboka','nara','automater','lager','tillbehor','jakt','korg','centrera'])$('f-'+f).hidden=f!==flik;$('korgknapp').setAttribute('aria-pressed',(flik==='korg')+'');
  for(const b of document.querySelectorAll('nav button'))b.dataset.f===(flik==='tillbehor'||flik==='centrera'?'lager':flik)?b.setAttribute('aria-current','page'):b.removeAttribute('aria-current');
  ({drops:ritaDrops,spana:ritaSpana,nara:ritaNara,lager:ritaLager,jakt:ritaJakt,korg:ritaKorg,forboka:ritaForboka,automater:ritaAutomater,tillbehor:ritaTill,centrera:ritaCentrera})[flik]();T.efter?.();
};
window.nyaVaror=()=>{try{const v=T.varor();varor=typeof v==='string'?JSON.parse(v):v}catch{varor=[]}rakna();$('puls').classList.remove('hamtar');rita();ritaVal()};
// Första skärmen: märket tills varorna hämtats, sedan riktiga varor som finns i lager.
let valklar=false;const ritaVal=()=>{const f=$('valbild');if(valklar)return;const s=new Set(),dag=Math.floor(Date.now()/864e5),l=varor.filter(v=>v.jfr&&v.typ!=='booster'&&/shopify/.test(v.bild||'')).sort((a,b)=>tal(b.set+dag)-tal(a.set+dag)).filter(v=>!s.has(v.set)&&s.add(v.set));const l1=f.previousElementSibling;l1.hidden=l.length<3;if(l1.hidden){f.innerHTML=PASE;return}l1.hidden=true;f.innerHTML=PASE;valklar=true;
  Promise.all(l.slice(0,3).map(v=>new Promise(k=>{const i=new Image();i.onload=()=>k(i.naturalWidth>40);i.onerror=()=>k(false);i.src=v.bild}))).then(ok=>{if(ok.every(Boolean)){l1.hidden=false;hog(f,l[0],l.slice(1))}})};
window.bakat=()=>{if(oppen)return stang(),true;if(flik==='korg'&&KORG.tillbaka())return true;if(flik==='centrera'){if(!CENTRERA.bakat()){flik=matFran;rita()}scrollTo(0,0);return true}if(byter)byter=false;else if((flik==='lager'||flik==='tillbehor')&&sokord().length){$('sokvara').value='';if(sokFran){flik=sokFran;sokFran=''}}else if(flik==='lager'&&lagerset)lagerset='';else if(flik!=='drops')flik='drops';else return false;rita();return true};
const visaStader=()=>{const q=enkel($('sok').value).trim(),u=$('stader');u.textContent='';
  const alla=[...STADER,...Object.keys(NARA),...OVRIGA],traff=q?alla.filter(s=>enkel(s).includes(q)).sort((a,b)=>enkel(b).startsWith(q)-enkel(a).startsWith(q)||a.localeCompare(b,'sv')).slice(0,30):STORA;
  for(const s of[...traff,'Annan stad']){const b=el('button','',u,'stad');el('b',s,b);el('span',s==='Annan stad'?'Larm från alla nätbutiker':s==='Ullared'?'Tips från Gekås och larm från alla nätbutiker':vadFinns(s),b);
    b.onclick=()=>{byter=false;$('sok').value='';visaStader();if(!harButik(s))T.valjNat(true);T.valjOrt(s,orterFor(s).join('|'));rita();scrollTo(0,0)}}};
$('sok').oninput=visaStader;visaStader();
// En enda ruta, som på Google: så fort man skriver kommer träffarna, och när den är tom är man tillbaka där man var.
let sokVanta;const sokNu=()=>{clearTimeout(sokVanta);visat=tbvisat=48;if(sokord().length){lagerset='';if(flik!=='lager'&&flik!=='tillbehor'){sokFran=flik;flik='lager';lagertyp=''}}else if(sokFran){flik=sokFran;sokFran=''}rita();scrollTo(0,0)};
$('sokvara').oninput=()=>{hamtaAndra();hamtaTill();clearTimeout(sokVanta);sokVanta=setTimeout(sokNu,90)};$('sokrad').onsubmit=e=>{e.preventDefault();sokNu();$('sokvara').blur()};
$('ordning').onchange=()=>{visat=48;ritaLager()};$('merhylla').onclick=merLager;$('tbordning').onchange=()=>{tbvisat=48;ritaTill()};$('mertill').onclick=merTill;$('mervagg').onclick=merVagg;
// De första sidorna fylls på av sig själva när man bläddrar. Sedan får man trycka, så att man når botten.
new IntersectionObserver(e=>{if(!e[0].isIntersecting||flik!=='drops'||vaggVisat>=168)return;merVagg()},{rootMargin:'900px'}).observe($('mervagg'));
new IntersectionObserver(e=>{if(!e[0].isIntersecting||flik!=='lager'||visat>=192)return;merLager()},{rootMargin:'900px'}).observe($('merhylla'));
new IntersectionObserver(e=>{if(!e[0].isIntersecting||flik!=='tillbehor'||tbvisat>=192)return;merTill()},{rootMargin:'900px'}).observe($('mertill'));$('mernara').onclick=()=>{narvisas+=20;ritaNara()};
$('nyjakt').onsubmit=e=>{e.preventDefault();laggTill($('jaktord').value);$('jaktord').value='';$('jaktord').blur()};
for(const b of document.querySelectorAll('nav button'))b.onclick=()=>till(b.dataset.f);
$('nyversion').onclick=()=>T.oppna(L.play?'https://play.google.com/store/apps/details?id=com.egmt.packtown':'https://github.com/WissamRipple/Packdrop/releases/latest/download/Packtown.apk');
$('policy').onclick=()=>T.webb?location.href='/appen/#integritet':T.oppna('https://github.com/WissamRipple/Packdrop/blob/main/play/integritetspolicy.md');$('annonsval').onclick=()=>T.annonsval();
$('tips').onclick=()=>till('jakt');
$('puls').onclick=()=>{if(!T.uppdatera)return;$('puls').classList.add('hamtar');T.uppdatera();setTimeout(()=>$('puls').classList.remove('hamtar'),15e3)};
$('tipsval').onclick=()=>T.valjTips(!L.tips);$('tipsa').onclick=()=>oppnaTips();$('spananytt').onclick=()=>{$('spananytt').classList.add('hamtar');T.hamtaTips();setTimeout(()=>$('spananytt').classList.remove('hamtar'),8e3)};$('bosseval').onclick=()=>{window.bosse?.satt(!window.bosse.arPa())};
$('matkort').onclick=()=>till('centrera');$('delalista').onclick=delaLista;$('jaktbara').onclick=()=>T.valjJaktBara(!L.jaktBara);$('tyst').onclick=()=>T.valjTyst(L.tyst===false);
$('namn').onclick=()=>{byter=true;rita();scrollTo(0,0)};
$('pa').onclick=()=>T.tillat();$('testa').onclick=()=>T.testa();$('tyck').onclick=()=>T.tyck?.();$('rarefinds').onclick=()=>T.exempel||T.webb?window.open('https://rarefinds.se/'):T.oppna('https://play.google.com/store/apps/details?id=se.rarefinds.app');$('bjud').onclick=()=>T.dela('Jag testar Packtown, appen som säger till när samlarkort fylls på i svenska butiker. Vill du testa med? https://packtown.se');
besok();nyaVaror();nyaTips();{const f=T.startflik?.();if(f)till(f)}
window.oppnaFlik=f=>till(f);T.redo?.({flik:()=>flik,djup:()=>!!oppen||byter||flik!=='drops'||sokord().length>0,till,hitta,visaLager,visaBlad,sagTill,orterFor,ORTLAGE,PLATSER,avstand,vara:id=>korghitta(id),soker:t=>{$('sokvara').value=t;$('sokvara').oninput()}});setInterval(()=>{if(flik==='spana'&&!document.hidden&&!oppen)T.hamtaTips?.()},9e4);

// ---- Bosse. Samma figur som på packtown.se, i egen fil. Han står bara på sådant som alltid finns på skärmen, och aldrig framför text eller knappar. ----
window.BOSSE={z:1,bredd:50,golv:'#topp',ytor:'h1,#hem h2:not(.korgen h2,.fbok h2),#val h2,section.gulyta,#tipsa,#settrad,#narmast,.reglage,#sok,.fot,.om',
  andrad:pa=>$('bosseval').setAttribute('aria-checked',pa),
  repliker:['Tjena! Bosse heter jag. Jag hoppar tills hyllorna är fulla.',
    ()=>{const x=L.larm.find(x=>x.varor.some(mitt)),v=x?.varor.find(mitt);return v?`${v.namn} fylldes på ${alder(x.tid)}. ${x.butik}.`:null},
    ()=>L.jakt.length?'Jag håller utkik efter det du jagar.':T.webb?'Skriv vad du jagar under Min jakt, så lägger jag det överst.':'Skriv vad du jagar under Min jakt, så plingar det när det kommer in.',
    ()=>L.spana?'På väg till Gekås? Säg till i Spana om du ser kort.':null,
    'Ja, jag är öppnad. Nej, du får inte se vad jag drog.',
    'Pokémon, One Piece, Magic. Jag är inte kräsen.']};
{const s=document.createElement('script');s.src='maskot.js';s.onload=()=>$('bosseval').setAttribute('aria-checked',window.bosse.arPa());document.head.append(s)}
// Tappade telefonen nätet när appen öppnades försöker den själv igen, tills butikernas varor är här.
{let n=0;const igen=()=>{if(T.exempel||!T.uppdatera||n>=20||L?.kollat&&varor.length)return;if(document.visibilityState==='visible'){n++;T.uppdatera()}setTimeout(igen,Math.min(60,8+4*n)*1e3)};setTimeout(igen,1e4)}
