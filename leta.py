import subprocess
S=lambda c:subprocess.run(c,shell=True,capture_output=True,text=True).stdout
o=''
A="-A 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/140 Safari/537.36'"
for u in('https://packtown.se/','https://packtown.se/lager/','https://apps.apple.com/se/app/rarefinds-know-your-cards/id6768331636','https://play.google.com/store/apps/details?id=se.rarefinds.app','https://rarefinds.se/','https://www.tiktok.com/@rarefinds.se','https://www.youtube.com/@RarefindsApp','https://discord.gg/dw88WMxvWs'):
    o+=S(f"curl -s {A} -o /tmp/x -L --max-time 25 -w '%{{http_code}} -> %{{url_effective}}' '{u}'")+' '+S("grep -o '<title[^>]*>[^<]*' /tmp/x | head -1").strip()+' rarefinds-ruta: '+S("grep -c 'id=\"rarefinds\"' /tmp/x").strip()+'\n'
open('ut/svar.txt','w').write(o)
