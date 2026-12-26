import subprocess
r=subprocess.run('npm i --silent playwright-core@latest && node fanga.cjs',shell=True,capture_output=True,text=True)
open('ut/logg.txt','w').write(r.stdout[-2500:]+r.stderr[-2500:])
