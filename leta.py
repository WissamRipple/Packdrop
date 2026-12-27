import subprocess,sys
print(subprocess.run('npm i --no-save --silent playwright-core && node fanga.cjs',shell=True,capture_output=True,text=True))
