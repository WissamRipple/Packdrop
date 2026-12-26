import json,re,sys,time,html,urllib.request,urllib.parse,concurrent.futures as cf
sys.path.insert(0,'vakt')
UA={'User-Agent':'Mozilla/5.0 (compatible; Packtown/1.0; +https://packtown.se)','Accept-Language':'sv-SE,sv','Cookie':'localization=SE; cart_currency=SEK'}
def get(u,t=14,n=1_500_000):
    with urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=t) as r: return r.status,r.geturl(),r.read(n).decode('utf-8','replace')
har={urllib.parse.urlsplit(b['url']).netloc.removeprefix('www.') for b in json.load(open('vakt/butiker.json'))}
KAND='''alphaspel.se playoteket.com webhallen.com sweetnerds.se netgrade.se spelexperten.com arcadedreams.se nordictcg.se alaragames.se legendspel.se legend.se tcgcenter.se spelochsant.se pokepow.com pokepow.se linneelektronik.com leksaksaffaren.com proshop.se kortlagret.se pokekort.se billiglek.se pokebutiken.se bestcollect.se gamedungeon.se play-e.com gimmick.se orionspel.se terratide.se hobbyshopen.se mindstagegames.se fantasiaweb.se fantasianorth.se prisfyndet.se collectorspoint.se gamesmania.se geekz.se frogmedvanner.se skapamer.se lekiababyagavleborg.se leksaker.se kidsdreamstore.se leksaksborgen.se nordicpulls.se packdrop.se kandyz.se hemmakvall.se akademibokhandeln.se bokus.com adlibris.com elgiganten.se netonnet.se inet.se komplett.se cdon.se dollarstore.se coop.se jollyroom.se partykungen.se br.se lekextra.se leklust.se lekmer.se extraleksaker.se litenleker.se spelbord.se coolstuff.se petdragon.se randomnerd.se spelbutiken.se spelochsaga.se pocketmonsters.se butiklyktan.se frimarken.se contenta.se gamestop.se game.se cardcenter.se kortcentralen.se tcgkort.se boosterfynd.se pokejakt.se pokefinders.com hurbra.se bradspelstoppen.se
pokestop.se pokestore.se pokeshop.se pokemonkort.se pokekungen.se pokehuset.se pokeville.se pokeworld.se pokedeal.se pokedeals.se pokeland.se pokeplanet.se pokeplaza.se pokemart.se pokecenter.se pokecards.se pokekortet.se pokelagret.se pokelandet.se pokepacks.se pokepack.se pokehub.se pokezone.se pokebox.se pokeboxen.se pokeheaven.se pokevault.se pokefynd.se pokeportalen.se pokejakten.se pokehouse.se pokebros.se pokeking.se pokekings.se pokestugan.se pokebunkern.se pokeverket.se pokecorner.se pokemania.se pokemonbutiken.se pokemonshop.se pokemonstore.se pokemoncenter.se
tcgsweden.se tcgshop.se tcgbutiken.se tcgnordic.se nordictcg.com tcghuset.se tcgkungen.se tcghouse.se tcgworld.se tcgzone.se tcglagret.se tcgplanet.se tcgplayer.se tcgmarket.se tcgkortet.se tcgboden.se tcgcards.se tcghub.se tcgking.se tcgkings.se tcgcollect.se tcgheaven.se tcgarena.se tcgland.se tcgcorner.se tcgexperten.se tcgsverige.se tcgonline.se svensktcg.se swedishtcg.se swetcg.se scanditcg.se scandinaviantcg.se vikingtcg.se vikingcards.se norrlandtcg.se gbgtcg.se goteborgtcg.se stockholmtcg.se malmotcg.se skanetcg.se smalandtcg.se dalatcg.se
kortladen.se kortladan.se kortkungen.se kortgiganten.se kortspel.se kortshopen.se kortboden.se korthuset.se kortexperten.se kortkompaniet.se kortkallaren.se kortkanalen.se kortsamlaren.se kortsamlarna.se kortjakten.se kortvalvet.se kortgrottan.se kortmastaren.se kortbox.se kortboxen.se samlarkort.se samlarkortet.se samlarkortsbutiken.se samlarkorten.se samlarbutiken.se samlarhuset.se samlarboden.se samlarvalvet.se samlarnas.se samlaren.se samlarshopen.se byteskort.se
cardstore.se cardshop.se cardhouse.se cardking.se cardkings.se cardvault.se cardzone.se cardworld.se cardverse.se cardkingdom.se cardcollector.se cardcollectors.se cardhub.se cardcorner.se cardmarket.se cardplanet.se cardheaven.se cardcave.se cardhunter.se cardhunters.se cardland.se cardmania.se cardbox.se cardlab.se cardlounge.se cardquest.se cardnation.se cardsociety.se cardsofsweden.se nordiccards.se nordiccardhouse.se nordiccollectibles.se scandicards.se scandinaviancards.se swedencards.se swedishcards.se swecards.se rarecards.se mintcards.se gemmint.se gemmintcards.se holocards.se holo.se foilcards.se slabbed.se slabs.se graded.se gradedcards.se mintcondition.se topdeck.se toploader.se firstedition.se vintagecards.se cardboard.se cardboardking.se cardshack.se cardden.se thecardshop.se thecardvault.se thecarddealer.se carddealer.se cardart.se cardalley.se
boosterbox.se boosterpack.se boosterpacks.se booster.se boosterbutiken.se boosterkungen.se boosterstore.se boostershop.se boosterhuset.se boosterjakten.se packhouse.se packstore.se packopening.se packattack.se packheaven.se packrippers.se ripandship.se ripnship.se openpacks.se luckypacks.se luckypack.se pullstore.se pullers.se mysterybox.se sealed.se sealedstore.se sealedcards.se etb.se
gottacatchemall.se catchemall.se charizard.se pikachu.se eevee.se kanto.se johto.se hoenn.se kantocards.se kantoshop.se pallettown.se rocketcards.se teamrocket.se mastercollector.se masterball.se ultraball.se greatball.se pokeball.se trainersclub.se elitetrainer.se elitecards.se
magickort.se magicsingles.se svenskamagic.com manakort.se mana.se manacards.se manastore.se onepiecekort.se onepiecetcg.se lorcana.se riftbound.se yugioh.se yugiohkort.se mtg.se mtgshop.se mtgstore.se mtgkort.se
spelhuset.se spelkallaren.se spelgrottan.se spelvalvet.se spelhornan.se spelborgen.se spelmagasinet.se spelkungen.se spelbutik.se spelhobby.se speljakten.se spelfynd.se spelstugan.se brädspel.se bradspel.se bradspelsbutiken.se hobbyhuset.se hobbybutiken.se hobbylandet.se hobbyworld.se hobbybox.se hobbykungen.se nerdstore.se nerdbutiken.se nordlek.se nordicgeek.se geekstore.se geekshop.se geekbutiken.se animebutiken.se animestore.se animeshop.se mangabutiken.se japanbutiken.se japanshopen.se otaku.se comicshop.se seriezonen.se seriebutiken.se serieborsen.se fandom.se popshop.se funkobutiken.se figurbutiken.se
prylhuset.se arkadhallen.se arkadbutiken.se retrospel.se retrospelbutiken.se tvspelsbutiken.se tvspelsborsen.se spelborsen.se gamezone.se gameshop.se gamestore.se gameoutlet.se gamecity.se gamerstore.se gamers.se levelup.se
lekplaneten.se leksakscity.se leksakshuset.se leksaksvaruhuset.se lekia.se lekolar.se lekakademin.se leksakskungen.se leksaksbutiken.se toys.se toysrus.se toystore.se kreativalekar.se teddy.se alltforbarn.se babyland.se babyv.se jultidningsforlaget.se
engelska-spel.se worldofcards.se cardsandmore.se cardsandgames.se cardsandcollectibles.se collectibles.se collectiblesweden.se collect.se collector.se collectorsden.se collectorsheaven.se collectorstore.se collectorsedge.se collecthub.se collectionhouse.se thecollector.se
pokepalatset.se pokemonpalatset.se kortpalatset.se tcgpalatset.se dittokort.se snorlax.se gengar.se mewtwo.se mew.se umbreon.se bulbasaur.se squirtle.se'''.split()
MONSTER=['%25tcg%25.se','%25pokemon%25.se','%25poke%25.se','%25booster%25.se','%25samlarkort%25.se','%25cards%25.se','%25cardshop%25.se','%25pokestore%25','%25tradingcard%25.se','%25packs%25.se']
fran=set();logg=[]
def ct(m):
    for i in range(3):
        try:
            _,_,t=get('https://crt.sh/?q='+m+'&output=json&exclude=expired',60,40_000_000)
            s=set()
            for x in json.loads(t):
                for d in x['name_value'].lower().split('\n'):
                    d=d.strip().removeprefix('*.');p=d.split('.')
                    if d.endswith('.se') and '@' not in d and len(p)>=2: s.add('.'.join(p[-2:]))
            return m,s
        except Exception as e: fel=str(e)[:90];time.sleep(6)
    return m,fel
with cf.ThreadPoolExecutor(3) as p:
    for m,s in p.map(ct,MONSTER):
        logg.append((m,len(s) if isinstance(s,set) else s))
        if isinstance(s,set): fran|=s
dom=sorted((set(KAND)|fran)-har)
POK=re.compile(r'pok[eé]mon|one piece|booster|\btcg\b|lorcana|yu-gi-oh|magic: ?the',re.I)
def plattform(t):
    for n,m in(('shopify','cdn.shopify.com|Shopify.theme'),('woo','woocommerce'),('quickbutik','quickbutik'),('abicart','abicart|textalk'),('wix','wixstatic|wix.com'),('prestashop','prestashop'),('starweb','starweb'),('squarespace','squarespace'),('ecwid','ecwid'),('wikinggruppen','wikinggruppen'),('vendre','vendre'),('askas','askas'),('jetshop|norce','jetshop'),('magento','magento|mage/'),('next','__NEXT_DATA__|/_next/'),('lovable','lovable')):
        if re.search(m,t,re.I): return n
    return ''
def prov(d):
    ut={'d':d}
    for bas in('https://'+d+'/','https://www.'+d+'/'):
        try:
            k,u,t=get(bas);ut.update(url=u,kod=k,titel=html.unescape((re.findall(r'<title[^>]*>([^<]{0,110})',t) or [''])[0]).strip(),pok=len(POK.findall(t)),pf=plattform(t),sek=bool(re.search(r'\bSEK\b|\d ?kr\b|:-',t)),langd=len(t));break
        except Exception as e: ut['fel']=str(e)[:80]
    if 'url' not in ut: return ut
    rot='https://'+urllib.parse.urlsplit(ut['url']).netloc
    if ut['pf']=='shopify' or ut['pok'] and not ut['pf']:
        try:
            _,_,t=get(rot+'/products.json?limit=250');ps=json.loads(t)['products'];ut['pf']='shopify';ut['n']=len(ps);h=[p for p in ps if POK.search(p['title']+' '+(p.get('vendor') or '')+' '+(p.get('product_type') or ''))];ut['kort']=len(h);ut['lager']=sum(any(v.get('available') for v in p['variants']) for p in h);ut['ex']=[p['title'][:60] for p in h if any(v.get('available') for v in p['variants'])][:4]
        except Exception as e: ut['sfel']=str(e)[:60]
    if ut['pf']=='woo':
        try:
            _,_,t=get(rot+'/wp-json/wc/store/v1/products?search=pokemon&per_page=100');ps=json.loads(t);ut['kort']=len(ps);ut['lager']=sum(bool(p.get('is_in_stock')) for p in ps);ut['valuta']=ps[0]['prices']['currency_code'] if ps else '';ut['ex']=[html.unescape(p['name'])[:60] for p in ps if p.get('is_in_stock')][:4]
        except Exception as e: ut['wfel']=str(e)[:60]
    if ut['pok']: 
        try:
            _,_,t=get(ut['url']);ut['lankar']=sorted({a for a in re.findall(r'href="([^"#]{3,120})"',t) if re.search(r'pok|tcg|samlarkort|kortspel|booster',a,re.I)})[:14]
        except Exception: pass
    return ut
with cf.ThreadPoolExecutor(32) as p: svar=list(p.map(prov,dom))
json.dump({'logg':logg,'fran':sorted(fran),'svar':svar},open('ut/dom.json','w'),ensure_ascii=False)
print(logg,len(dom),sum('url' in s for s in svar))
