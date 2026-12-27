import sys,re,json
sys.path.insert(0,'vakt')
import vakt
from bs4 import BeautifulSoup
for u in('https://www.cardsbymalcolm.se/product/23007544/pokemon-scarlet-violet-151-booster-bundle','https://www.cardsbymalcolm.se/product/23007522/pokemon-scarlet-violet-151-booster-pack','https://www.cardsbymalcolm.se/produkter/booster-bundles'):
    h=vakt.hamta(u);s=BeautifulSoup(h,'html.parser')
    ld=[x.string for x in s.find_all('script',type='application/ld+json')]
    for t in s(['script','style']):t.decompose()
    print('##',u,vakt.fakta(h));print([x[:500] for x in ld][:3]);print(re.sub(r'\s+',' ',s.get_text(' ',strip=True))[:1500])
