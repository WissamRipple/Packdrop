import sys,os,subprocess,json,time,shutil
os.makedirs('ut/minne',exist_ok=True);os.makedirs('ut/data',exist_ok=True)
t=time.time()
r=lambda *a:(print('$',*a[1:],flush=True),sys.stdout.flush(),subprocess.run(a,stdout=sys.stdout,stderr=sys.stdout))
r(sys.executable,'-u','vakt/forbok.py','ut/minne');print(round(time.time()-t),'s',flush=True)
subprocess.run('git fetch -q --depth 1 origin data && git archive FETCH_HEAD | tar x -C ut/data',shell=True)
shutil.copy('ut/minne/minne.json','ut/data/forbokminne.json')
t=time.time();r(sys.executable,'-u','vakt/vakt.py','ut/data');print(round(time.time()-t),'s',flush=True)
t=time.time();r(sys.executable,'-u','vakt/forbok.py','ut/minne','ut/data/forbokkolla.json');print(round(time.time()-t),'s',flush=True)
shutil.copy('ut/minne/minne.json','ut/data/forbokminne.json')
r(sys.executable,'-c','''
import sys,json;sys.path.insert(0,"vakt")
import vakt,forbok
from pathlib import Path
''')
