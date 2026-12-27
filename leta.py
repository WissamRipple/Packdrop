# Hela vakten från noll, två varv, och sedan samma priskontroll som vi alltid kör.
import subprocess,time,shutil,os,json
t=time.time();os.makedirs('d',exist_ok=True);ut=open('ut/logg.txt','w')
for v in(1,2):
    s=time.time();r=subprocess.run(['python','-u','vakt/vakt.py','d'],capture_output=True,text=True);ut.write(f'### varv {v}: {time.time()-s:.0f} s, kod {r.returncode}\n'+r.stdout+r.stderr);ut.flush()
for f in('varor.json','spelvaror.json','larm.json','spellarm.json','lager.json','priser.json'):shutil.copy('d/'+f,'ut/'+f)
for f in('varor','spelvaror'):
    r=subprocess.run(['python','tester/kontroll.py',f'd/{f}.json','4'],capture_output=True,text=True,timeout=900);open(f'ut/kontroll-{f}.txt','w').write(r.stdout+r.stderr[-1500:])
