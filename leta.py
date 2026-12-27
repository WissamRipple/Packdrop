import subprocess
r=subprocess.run('sudo apt-get install -y -qq fonts-roboto >/dev/null 2>&1; npm i --silent playwright-core@latest; for i in 1 2 3; do node fanga.cjs && break; sleep 10; done',shell=True,capture_output=True,text=True)
open('ut/logg.txt','w').write(r.stdout[-2500:]+r.stderr[-2500:])
