import urllib.request,re,html
ut=open("ut/adt.txt","w")
UA={'User-Agent':'Mozilla/5.0 Chrome/143 Safari/537.36','Accept-Language':'sv-SE,sv;q=0.9'}
h=lambda u:html.unescape(urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=40).read().decode('utf-8','replace'))
ren=lambda t:re.sub(r'\s+',' ',re.sub('<[^>]+>',' ',re.sub(r'<(script|style)[\s\S]*?</\1>','',t)))
for n in('toyspace','webhallen','proshop','leksaksaffaren','coolstuff','spelbord','komplett','kjell-company','litenleker'):
    try:x=ren(h('https://affiliates.se/partner/'+n));i=x.find('Programfakta');print('##',n,x[i-60:i+260] if i>0 else x[200:700],file=ut)
    except Exception as e:print('##',n,e,file=ut)
