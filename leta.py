import subprocess
r=subprocess.run('npm i --no-save --silent playwright-core && node sidor.cjs',shell=True,capture_output=True,text=True);print(r.stdout,r.stderr[-1500:])
