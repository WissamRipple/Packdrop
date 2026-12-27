import json,re,sys,time
sys.path.insert(0,'vakt');import vakt
ut={}
for c in 'boosters-c816 displayer-c817 fardiga-lekar-c811 fardiga-lekar-c818 fardiga-lekar-c836 fardiga-lekar-c838 displayer-c839 special-boxar-c819 special-boxar-c824 boosters-displayer boosters-displayer-c822 samlarkort altered-c1528 displayer-c600 displayer-c589 boosters-c588 boosters-c599 special-boxes-c601 fler-samlarkortspel vampire-the-eternal-struggle'.split():
    try:p=json.loads(vakt.hamta(f'https://dragonslair.se/collections/{c}/products.json?limit=250'))['products'];ut[c]=[len(p),[x['title'][:60] for x in p if re.search('cyberpunk|altered',x['title'],re.I) and any(v.get('available') for v in x['variants'])][:6],[x['title'][:40] for x in p[:3]]]
    except Exception as e:ut[c]=str(e)
    time.sleep(2)
json.dump(ut,open('ut/dl.json','w'),ensure_ascii=False,indent=0)
