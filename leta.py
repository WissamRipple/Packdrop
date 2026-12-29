import os,json,urllib.request,socket
os.makedirs('ut',exist_ok=True);o={}
for u in('https://rdap.iis.se/domain/packtown.se','https://rdap.org/domain/packtown.se'):
    try:o[u]=urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'Mozilla/5.0','Accept':'application/rdap+json'}),timeout=25).read().decode()[:6000]
    except Exception as e:o[u]=str(e)
try:
    s=socket.create_connection(('whois.iis.se',43),15);s.sendall(b'packtown.se\r\n');b=b''
    while (x:=s.recv(4096)):b+=x
    o['whois']=b.decode('utf-8','replace')
except Exception as e:o['whois']=str(e)
json.dump(o,open('ut/r.json','w'))
