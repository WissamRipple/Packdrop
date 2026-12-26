import subprocess
S=lambda c:subprocess.run(c,shell=True,capture_output=True,text=True).stdout
o=''
for u in('https://packtown.se/lager/','https://packtown.se/lager/prismatic-evolutions/','https://packtown.se/lager/lager.js','https://packtown.se/sitemap.xml','https://packtown.se/robots.txt','https://raw.githubusercontent.com/robots.txt'):
    o+=u+' '+S(f"curl -s -o /tmp/x -L --max-time 20 -w '%{{http_code}} %{{content_type}} %{{size_download}}' {u}")+'\n'
o+=S('curl -s https://raw.githubusercontent.com/robots.txt | head -20')
for n,u,w in(('lager','lager/',1280),('set','lager/prismatic-evolutions/',412),('sok','lager/?sok=151',412)):
    S(f"google-chrome --headless --no-sandbox --disable-gpu --window-size={w},1400 --virtual-time-budget=20000 --screenshot=ut/{n}.png 'https://packtown.se/{u}'")
    o+=n+' '+S(f"google-chrome --headless --no-sandbox --disable-gpu --virtual-time-budget=20000 --dump-dom 'https://packtown.se/{u}' | grep -o 'id=\"antal\"[^<]*<\\|<p id=\"lage\".*</p>' | head -2")+'\n'
open('ut/svar.txt','w').write(o)
