import sys,subprocess,time
t=time.time()
r=subprocess.run([sys.executable,'-u','vakt/vakt.py','ut/data'],capture_output=True,text=True)
t2=time.time()
r2=subprocess.run([sys.executable,'-u','vakt/vakt.py','ut/data'],capture_output=True,text=True)
open('ut/logg.txt','w').write(f'{t2-t:.0f} s, sedan {time.time()-t2:.0f} s\n'+r.stdout+r.stderr[-3000:]+'\n=====2\n'+r2.stdout+r2.stderr[-2000:])
