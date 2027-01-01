import re
import os;R=os.path.dirname(os.path.dirname(os.path.realpath(__file__)))+'/'  # projektets mapp, var den än ligger
d=eval(open(R+'skarm/delar.py',encoding='utf-8').read())
js=open(R+'skarm/app.js',encoding='utf-8').read().replace('//RIT\n',d['rit'])
# visa teckningen behöver inte solfjädern här, den ligger i app.js
s='<!DOCTYPE html>\n<html lang="sv"><head><meta charset="utf-8">\n<title>Packtown</title>\n<meta name="viewport" content="width=device-width,initial-scale=1">\n<style>'+d['css']+'</style></head><body>'+d['html']+'<script src="korg.js"></script><script src="forboka.js"></script><script src="automater.js"></script><script src="lista.js"></script><script src="tillbehor.js"></script><script src="centrera.js"></script><script>{\n'+d['stader']+d['platser']+js+'}</script><script src="dagar.js"></script></body></html>\n'
open(R+'app/src/main/assets/index.html','w',encoding='utf-8').write(s)
open(R+'skarm/x.js','w').write(s[s.index('<script>')+8:s.rindex('</script><script src="dagar.js"></script>')])
import shutil;[shutil.copy(R+'webb/'+f,R+'app/src/main/assets/'+f) for f in('korg.js','forboka.js','automater.js','lista.js','tillbehor.js','centrera.js','dagar.js')]
