import sys,os,subprocess,json,time,shutil
sys.path.insert(0,'vakt')
import vakt
os.makedirs('ut/minne',exist_ok=True);os.makedirs('ut/data',exist_ok=True);os.makedirs('ut/fore',exist_ok=True)
def r(*a):
    t=time.time();print('$',*a[1:],flush=True);subprocess.run(a,stdout=sys.stdout,stderr=sys.stdout);print(round(time.time()-t),'s',flush=True)
try:print('ADR',vakt.hamta('https://nominatim.openstreetmap.org/search?q=Instrumentv%C3%A4gen+2,+Stockholm&format=json&limit=2')[:600],flush=True)
except Exception as e:print('ADR',e)
m=json.load(open('gammal/minne.json'));m['hyllor']={};json.dump(m,open('ut/minne/minne.json','w'))
r(sys.executable,'-u','vakt/forbok.py','ut/minne')
subprocess.run('git fetch -q --depth 1 origin data && git archive FETCH_HEAD | tar x -C ut/data',shell=True)
for f in('varor','spelvaror'):shutil.copy(f'ut/data/{f}.json',f'ut/fore/{f}.json')
shutil.copy('ut/minne/minne.json','ut/data/forbokminne.json')
r(sys.executable,'-u','vakt/vakt.py','ut/data')
r(sys.executable,'-u','vakt/forbok.py','ut/minne','ut/data/forbokkolla.json')
shutil.copy('ut/minne/minne.json','ut/data/forbokminne.json')
r(sys.executable,'-u','vakt/vakt.py','ut/data')
