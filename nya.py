# (id, namn, typ, hem, url, extra)
S=lambda id,namn,d,**k:dict(id=id,namn=namn,typ='shopify',plats='Webblagret',stader=k.pop('stader',[]),nat=k.pop('nat',True),hem=f'https://{d}/',url=f'https://{d}/products.json?limit=250&page={{sida}}',sidor=k.pop('sidor',15),annons='',bara='pok[eé]mon',**k)
W=lambda id,namn,d,**k:dict(id=id,namn=namn,typ='woo',plats='Webblagret',stader=k.pop('stader',[]),nat=True,hem=f'https://{d}/',url=f'https://{d}/wp-json/wc/store/v1/products?per_page=100&page={{sida}}',sidor=15,annons='',bara='pok[eé]mon',**k)
H=lambda id,namn,hem,url,lank,sidor=1,**k:dict(id=id,namn=namn,typ='html',plats='Webblagret',stader=k.pop('stader',[]),nat=True,hem=hem,url=url,lank=lank,sidor=sidor,annons='',**k)
NYA=[dict(id='webhallen',namn='Webhallen',typ='webhallen',plats='Webblagret',stader=[],nat=True,hem='https://www.webhallen.com/se/category/4661-Pokemon',url='https://www.webhallen.com/api/productdiscovery/search/pokemon?page={sida}&touchpoint=DESKTOP&totalProductCount=0',sidor=12,annons=''),
 S('artstcg','Arts TCG','artstcg.se'),S('cardclub','Card Club','cardclub.se'),S('speloteket','Speloteket','speloteket.se'),S('truebinder','TrueBinder','truebinder.se'),S('ttvault','TT Vault','ttvault.se'),S('tinymisters','TinyMisters','tinymisters.com'),
 S('cardcave','Card Cave','cardcave.se'),S('swetcg','sweTCG','swetcg.se'),S('firegames','Firegames','firegames.se'),S('alaragames','Alara Games','alaragames.se',sidor=40,stader=['Trollhättan']),S('pokeboxsverige','Pokébox Sverige','pokeboxsverige.com'),
 S('lekiagavleborg','Lekia Gävleborg','www.lekiababyagavleborg.se',nat=False,stader=['Gävle','Valbo','Söderhamn','Hudiksvall']),
 W('tcgmarket','TCG Market','tcgmarket.se'),W('theswedishfish','The Swedish Fish','theswedishfish.se'),W('frogmedvanner','Frog med Vänner','frogmedvanner.se'),
 H('alphaspel','Alphaspel','https://alphaspel.se/1762-pokemon-tcg/','https://alphaspel.se/1762-pokemon-tcg/?page={sida}','^/1762-pokemon-tcg/[^/]+$',6,stader=['Stockholm'],koll=6),
 H('cardland','Cardland','https://www.cardland.se/pokemon','https://www.cardland.se/pokemon?page={sida}','^/pokemon/[^/]+$',6,koll=6),
 H('sweetnerds','Sweet Nerds','https://sweetnerds.se/sv/categories/pokemon-tcg','https://sweetnerds.se/sv/categories/{kol}?page={sida}','^/sv/products/[^/]+$',6,kollektioner=['pokemon-eng','pokemon-jpch','pokemon-30th-celebration'],koll=6),
 H('nordicpulls','Nordic Pulls','https://nordicpulls.se/produkter','https://nordicpulls.se/produkter?kategori={kol}','^/produkt/[^/]+$',kollektioner=['booster','booster-box','bundle','collection'],koll=6),
 H('linneelektronik','Linné Elektronik','https://www.linneelektronik.com/kategorier/samlarkort','https://www.linneelektronik.com/kategorier/samlarkort','^/butik/pokemon-[^/]+$',stader=['Göteborg'],koll=6),
 H('pokekort','Pokékort','https://pokekort.se/katalog','https://pokekort.se/katalog?typ={kol}','^/kort/[0-9a-f-]+$',kollektioner=['booster','box','etb'],tyst=True,koll=6),
 H('packdrop','PackDrop','https://packdrop.se/shop','https://packdrop.se/shop','^/produkt/[^/]+$',koll=2),
 H('skapamer','Skapamer','https://www.skapamer.se/samlarkort','https://www.skapamer.se/samlarkort','^/pokemon-[^/]+$',tyst=True,koll=6),
 H('playoteket','Playoteket','https://playoteket.com/80-pokemon','https://playoteket.com/80-pokemon?page={sida}',r'^/[^/]+/\d+-[^/]+\.html$',6,stader=['Malmö','Lund','Jönköping'],koll=6),
 H('netgrade','NetGrade','https://netgrade.se/kategori/pokemon','https://netgrade.se/kategori/pokemon?sida={sida}','^/shop/[^/]+$',3,stader=['Stockholm'],tyst=True,koll=2),
 H('dynastyvault','Dynasty Vault','https://dynastyvault.se/','https://dynastyvault.se/{kol}?page={sida}','^/(engelska-pokemonkort|japanska-booster-boxar|japanska-losa-booster)/[^/]+$',3,kollektioner=['engelska-pokemonkort','japanska-booster-boxar','japanska-losa-booster'],tyst=True,koll=2),
 H('racardshop','RA Cardshop','https://racardshop.com/','https://racardshop.com/welcome-to-ra-cardshop/pokemon-products/{kol}','^/welcome-to-ra-cardshop/pokemon-products/[^/]+/[^/]+$',kollektioner=['pokemon-booster-packs','pokemon-checklane-blister-pack','japanska-booster-boxar','pokemon-tins','collection-boxar','elite-trainer-box'],koll=6)]
