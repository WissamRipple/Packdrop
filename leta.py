import sys,re,json,time,urllib.parse,urllib.request
sys.path.insert(0,'vakt')
import vakt
from concurrent.futures import ThreadPoolExecutor
S={'alphaspel':['https://alphaspel.se/robots.txt','https://alphaspel.se/','https://alphaspel.se/1762-pokemon-tcg/','https://alphaspel.se/1762-pokemon-tcg/?page=2'],
'playoteket':['https://playoteket.com/robots.txt','https://playoteket.com/80-pokemon','https://playoteket.com/'],
'bangerpack':['https://bangerpack.se/kommer-snart','https://bangerpack.se/forbokningar'],
'cardsbymalcolm':['https://www.cardsbymalcolm.se/mer/foerbestaellningar'],
'coolcard':['https://www.coolcard.se/category/forkopsprodukter'],
'monmon':['https://monmon.se/forbestall'],
'mtgbutiken':['https://mtgbutiken.quickbutik.com/forbestallningar'],
'mysteryshack':['https://mysteryshack.se/products/forbokning','https://mysteryshack.se/products/kommande'],
'netgrade':['https://netgrade.se/kategori/pokemon'],
'nordicpulls':['https://nordicpulls.se/releaser'],
'sfbok':['https://www.sfbok.se/sv/nyheter/kommande','https://www.sfbok.se/sv/spel/samlarkortspel-tcg-ccg'],
'shinycards':['https://www.shinycards.se/forhandsboka'],
'swepoke':['https://www.swepoke.se/pre-order-pokemon'],
'wobg':['https://www.worldofboardgames.com/kommande/','https://www.worldofboardgames.com/sallskapsspel/pokemon_tcg/'],
'sweetnerds':['https://sweetnerds.se/sv/page/forbestallning','https://sweetnerds.se/sv/categories/pokemon-tcg'],
'linneelektronik':['https://www.linneelektronik.com/kategorier/samlarkort','https://www.linneelektronik.com/guider/japanska-pokemonkort-slapp-2027'],
'cardland':['https://www.cardland.se/forbokningar'],
'samlargrottan':['https://www.samlargrottan.se/'],'cardvalley':['https://cardvalley.se/'],'packsonpacks':['https://packsonpacks.se/'],'dynastyvault':['https://dynastyvault.se/'],'cardgame':['https://cardgame.se/'],
'gameshop':['https://gameshop.se/'],'aaspel':['https://aaspel.se/'],'magicmick':['https://magicmick.se/'],'kortlabbet':['https://www.kortlabbet.se/'],'packdrop':['https://packdrop.se/shop'],'holuxa':['https://holuxa.se/'],
'webhallen':['https://www.webhallen.com/api/productdiscovery/search/pokemon?page=1&touchpoint=DESKTOP&totalProductCountSet=true'],
'maxgaming':['https://www.maxgaming.se/sv/hem-fritid/samlarkortsspel/pokemon'],
# varors egna sidor hos Shopify: vad ser kunden?
'p-aquitaz':['https://aquitaz.se/collections/forbestallning'],'p-spelgalaxen':['https://spelgalaxen.se/collections/forhandsboka'],'p-hobbykort':['https://hobbykort.se/collections/forkop-tcg'],'p-manatorsk':['https://manatorsk.com/collections/kommande'],
'p-rgbkingz':['https://rgbkingz.com/collections/forhandsboka-kortspel'],'p-nerdbutiken':['https://nerdbutiken.se/collections/trading-card-game'],'p-firegames':['https://firegames.se/collections/forbokning'],'p-auroradex':['https://auroradex.se/collections/nyttokommande'],
}
def en(x):
    id,us=x
    for i,u in enumerate(us):
        try:
            t=vakt.hamta(u);open(f'ut/{id}_{i}.html','w').write(t);print(id,i,len(t),u,flush=True)
        except Exception as e:print(id,i,'FEL',e,u,flush=True)
        time.sleep(2.5)
with ThreadPoolExecutor(10) as p:list(p.map(en,S.items()))
