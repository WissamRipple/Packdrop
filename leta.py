# Alla .se- och .nu-adresser är offentliga (zonedata.iis.se, CC BY). Plockar ut dem som låter som en kortbutik och tittar en gång på varje förstasida.
import subprocess,re,json,sys,time,collections
from concurrent.futures import ThreadPoolExecutor
import urllib.request,ssl
def spara(n,t): open('ut/'+n,'w',encoding='utf-8').write(t)
logg=[]
def zon(z):
    r=subprocess.run(f'dig @zonedata.iis.se {z}. AXFR +onesoa +noall +answer +time=120',shell=True,capture_output=True,text=True,timeout=400)
    s={l.split()[0].rstrip('.').lower() for l in r.stdout.splitlines() if '\tNS\t' in l or ' NS ' in l};logg.append(f'{z}: {len(s)} adresser {r.stderr[:200]} {r.stdout[:200] if len(s)<10 else ""}');return {x for x in s if x.count('.')==1}
alla=set()
for z in('se','nu'):
    try: alla|=zon(z)
    except Exception as e: logg.append(f'{z}: {e}')
spara('logg.txt','\n'.join(logg))
JA=re.compile(r'pok[eé]|pikachu|charizard|tcg|ccg|booster|samlarkort|samlar(?!vagn)|kortbut|kortshop|kortspel|kortkung|kortarkiv|korthandel|kortlad|kortvalv|kortjakt|kortsaml|(?<!s)packs?(?=$|town|shop|store|rip|magic|drop|open|heaven|vault|house)|tradingcard|cardshop|cardstore|cardhouse|cardvault|cardgame|cardz|cards(?!k)|cardland|cardcave|cardclub|cardcorner|cardroom|cardden|cardking|cardhub|cardcenter|cardcollect|cardmarket|cardmaster|cardbox|cardbreak|cardtown|cardcity|cardzone|cardheaven|cardparadis|cardpalace|cardworld|cardnerd|cardpoint|cardlounge|cardsweden|cardnordic|nordiccard|swedencard|swecard|holofoil|holo(?!g)(card|kort|rare|town|verse|shop|bean|vault|pull)|slabs?(?=$|s|bed|shop|but|grad)|grading|grader|psa10|pulls(?=$|by|shop)|ripn|ripand|onepiece|lorcana|yugioh|riftbound|magicthegath|mtg|planeswalk|manadork|manashop|manatorsk|gamestore|spelbutik|br[aä]dspel|xn--brdspel|spelhandel|spelaffar|nerdshop|n[oö]rdbut|xn--nrd|geekshop|geekstore|leksaksaff|leksaksbut|leksakshand|leksaker$|^leksak|seriebut|serieaff|mangabut|mangashop|animeshop|animestore|hobbybut|hobbyaff|hobbyshop|collectib|collectors?|goblin|dragon(s?lair|shop)|unboxing|mysterybox')
NEJ=re.compile(r'visitkort|kreditkort|gratulation|kortedala|k[oö]rkort|vykort|julkort|kreditcard|creditcard|giftcard|greeting|businesscard|presentkort|scorecard|wildcards?$|postcard|kortslut|kortsid|pokerr|poker|postcode|discards|backpack|sixpack|packsize|cardsk|parkering|bankkort|telefonkort|simkort|flashcard|boosterpump|spoke|epoke')
k=sorted(x for x in alla if JA.search(x) and not NEJ.search(x));spara('kandidater.txt','\n'.join(k));logg.append(f'{len(alla)} adresser, {len(k)} låter rätt')
spara('logg.txt','\n'.join(logg))
ctx=ssl.create_default_context();BOT='PacktownBot/0.1 (lagerbevakning av samlarkort; kontakt: github.com/WissamRipple/Packdrop)'
def titta(d):
    for u in(f'https://{d}/',f'https://www.{d}/'):
        try:
            q=urllib.request.Request(u,headers={'User-Agent':BOT,'Accept-Language':'sv-SE,sv','Accept':'text/html'})
            with urllib.request.urlopen(q,timeout=9,context=ctx) as s:h=s.read(700000).decode('utf-8','replace');slut=s.geturl()
        except urllib.error.HTTPError as e: return {'d':d,'fel':e.code} if e.code in(401,403,429,503) else None
        except Exception: continue
        l=h.lower();t=(re.findall(r'<title[^>]*>([^<]{0,120})',h,re.I) or [''])[0].strip()
        p=len(re.findall(r'pok[eé&][^<>]{0,8}mon|pok[eé]mon|pok&eacute;mon',l));a=len(re.findall(r'one piece|lorcana|yu-gi-oh|magic: ?the gathering|riftbound|booster',l))
        plats='shopify' if 'cdn.shopify' in l or 'shopify' in l[:200000] else 'woo' if 'woocommerce' in l else 'wix' if 'wixstatic' in l else 'quickbutik' if 'quickbutik' in l else 'abicart' if 'abicart' in l or 'textalk' in l else 'starweb' if 'starweb' in l else 'squarespace' if 'squarespace' in l else 'wiki' if 'wikinggruppen' in l else 'prestashop' if 'prestashop' in l else 'nyehandel' if 'nyehandel' in l else 'ecwid' if 'ecwid' in l else 'webnode' if 'webnode' in l else 'lovable' if 'lovable' in l else ''
        kund=len(re.findall(r'varukorg|kundvagn|add to cart|lägg i|köp nu|\d kr\b|sek\b',l))
        return {'d':d,'u':slut,'t':t,'p':p,'a':a,'s':plats,'k':kund,'n':len(h)}
    return None
t0=time.time();ut=[]
with ThreadPoolExecutor(120) as p:
    for r in p.map(titta,k):
        if r: ut.append(r)
        if time.time()-t0>560: logg.append('tiden tog slut');break
    p.shutdown(wait=False,cancel_futures=True)
bra=[r for r in ut if r.get('p') or r.get('a') or r.get('fel')]
spara('traffar.json',json.dumps(bra,ensure_ascii=False,indent=0));logg.append(f'{len(ut)} svarade, {len(bra)} nämner kort eller sa nej, {time.time()-t0:.0f} s');spara('logg.txt','\n'.join(logg))
import os;os._exit(0)
