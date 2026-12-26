import subprocess
S=lambda c:subprocess.run(c,shell=True,capture_output=True,text=True).stdout
o=''
for u in('https://packtown.se/','http://packtown.se/','https://www.packtown.se/','https://wissamripple.github.io/Packdrop/','https://packtown.se/img/film.mp4','https://packtown.se/img/hem.webp','https://packtown.se/anton.woff'):
    o+=u+' '+S(f"curl -s -o /tmp/x -L --max-time 20 -w '%{{http_code}} -> %{{url_effective}} %{{content_type}} %{{size_download}} byte, certifikat %{{ssl_verify_result}}' {u}")+'\n'
h=S('curl -sL https://packtown.se/')
import re
o+=str(re.findall(r'<title>(.*?)</title>|<h1>(.*?)</h1>|<h2>(.*?)</h2>',h))+'\n'
o+=S("echo | openssl s_client -connect packtown.se:443 -servername packtown.se 2>/dev/null | openssl x509 -noout -subject -issuer -dates -ext subjectAltName")
o+=S("google-chrome --headless --no-sandbox --disable-gpu --window-size=412,900 --virtual-time-budget=9000 --screenshot=ut/mobil.png https://packtown.se/ 2>&1 | tail -1")
o+=S("google-chrome --headless --no-sandbox --disable-gpu --window-size=1280,1500 --virtual-time-budget=9000 --screenshot=ut/dator.png https://packtown.se/ 2>&1 | tail -1")
open('ut/svar.txt','w').write(o)
