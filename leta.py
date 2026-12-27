import sys,re,json,time,urllib.parse
sys.path.insert(0,'vakt')
import vakt
from bs4 import BeautifulSoup
from concurrent.futures import ThreadPoolExecutor
M=re.compile(r"förhand|forhand|förbok|forbok|förköp|forkop|förbeställ|forbestall|pre-?_? ?(order|sale|book)|förorder|kommande|upcoming|coming.?soon|släpps|slapps|snart|bokning|\bboka\b|nya släpp|releaser",re.I)
B=json.load(open('vakt/butiker.json'))
def h(u,n=3):
    for i in range(n):
        try:return vakt.hamta(u)
        except Exception as e:
            if getattr(e,'code',0) in(429,503,430) and i<n-1:time.sleep(20*(i+1));continue
            raise
def text(x):return re.sub(r'\s+',' ',BeautifulSoup(x or '','html.parser').get_text(' ',strip=True))
def shop(b):
    ut={'id':b['id'],'namn':b['namn'],'typ':b['typ']}
    try:
        p=urllib.parse.urlsplit(b['url']);rot=f'https://{p.netloc}'
        if b['typ']=='shopify':
            kol=[]
            for s in(1,2,3):
                c=json.loads(h(f'{rot}/collections.json?limit=250&page={s}'))['collections'];kol+=c;time.sleep(2)
                if len(c)<250:break
            ut['antal_kol']=len(kol)
            ut['kol']=[(c['handle'],c['title'],c.get('products_count')) for c in kol if M.search(c['handle']+' '+c['title'])]
            ut['varor']={}
            def in_(ps,var):
                for x in ps:
                    t=text(x.get('body_html'));tg=x.get('tags') or [];tg=tg if isinstance(tg,list) else tg.split(',')
                    traff=[w for w,s in(('titel',x['title']),('tagg','|'.join(tg)),('typ',x.get('product_type') or ''),('handle',x['handle']),('text',t),('variant',' '.join(str(v.get('title')) for v in x['variants']))) if M.search(s)]
                    if var or traff:
                        r=ut['varor'].setdefault(x['handle'],{'t':x['title'],'tg':tg[:15],'ty':x.get('product_type'),'v':x.get('vendor'),'pub':x.get('published_at'),'fin':any(v.get('available') for v in x['variants']),'pris':x['variants'][0]['price'] if x['variants'] else '','traff':traff,'var':[],'text':t[:200]+' … '+' | '.join(t[max(0,m.start()-60):m.end()+90] for m in list(M.finditer(t))[:3]),'vt':[v.get('title') for v in x['variants']][:4]})
                        if var:r['var'].append(var)
            for c in ut['kol'][:6]:
                try:
                    for s in(1,2):
                        ps=json.loads(h(f"{rot}/collections/{urllib.parse.quote(c[0])}/products.json?limit=250&page={s}"))['products'];in_(ps,c[0]);time.sleep(2)
                        if len(ps)<250:break
                except Exception as e:ut.setdefault('fel',[]).append(f'{c[0]}: {e}')
            # hela butiken eller Pokemonhyllan, markta varor
            for k in (b.get('kollektioner') or [''])[:3]:
                for s in range(1,min(b['sidor'],6)+1):
                    try:ps=json.loads(h(b['url'].replace('{kol}',k).replace('{sida}',str(s))))['products']
                    except Exception as e:ut.setdefault('fel',[]).append(f'{k}{s}: {e}');break
                    in_(ps,'');time.sleep(2)
                    if len(ps)<200:break
        elif b['typ']=='woo':
            c=[]
            for s in(1,2,3):
                x=json.loads(h(f'{rot}/wp-json/wc/store/v1/products/categories?per_page=100&page={s}'));c+=x;time.sleep(1)
                if len(x)<100:break
            ut['kol']=[(x['slug'],x['name'],x.get('count')) for x in c if M.search(x['slug']+' '+x['name'])]
            ut['varor']={}
            for s in range(1,7):
                x=json.loads(h(b['url'].replace('{sida}',str(s))));time.sleep(1.5)
                for v in x:
                    t=text(v.get('description'))+' '+text(v.get('short_description'));g='|'.join(y['name'] for n in('categories','tags') for y in v.get(n) or [])
                    if M.search(v['name']+g+t) or v.get('is_on_backorder'):ut['varor'][v['slug']]={'t':v['name'],'tg':g,'fin':v.get('is_purchasable') and v.get('is_in_stock'),'back':v.get('is_on_backorder'),'lt':v.get('stock_availability'),'text':t[:300]}
                if len(x)<80:break
        elif b['typ'] in('html','sf','ahlens'):
            hem=h(rot+'/');time.sleep(2)
            sida=h(b['hem']);L={}
            for x,bas in((hem,rot+'/'),(sida,b['hem'])):
                for a in BeautifulSoup(x,'html.parser').find_all('a',href=True):
                    t=a.get_text(' ',strip=True)[:80]
                    if M.search(a['href']+' '+t):L[urllib.parse.urljoin(bas,a['href'])]=t
            ut['lankar']=list(L.items())[:40]
            tt=text(re.sub(r'(?s)<(script|style).*?</\1>','',sida));ut['ord']=[tt[max(0,m.start()-80):m.end()+60] for m in list(M.finditer(tt))[:8]]
    except Exception as e:ut['fel']=str(e)
    json.dump(ut,open(f"ut/{b['id']}.json",'w'),ensure_ascii=False)
    print(b['id'],b['typ'],ut.get('kol'),len(ut.get('varor',[])),ut.get('fel',''),flush=True)
with ThreadPoolExecutor(12) as p:list(p.map(shop,B))
