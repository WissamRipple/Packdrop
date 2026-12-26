import subprocess,sys
def k(c): 
    r=subprocess.run(c,shell=True,capture_output=True,text=True);open('ut/kor.txt','a').write(c+'\n'+r.stdout[-1500:]+r.stderr[-2500:]+'\n');return r.returncode
k('npm init -y >/dev/null; npm i playwright@1.49 2>&1 | tail -2');k('npx playwright install --with-deps chromium 2>&1 | tail -3');k('node skott.cjs')
# 1798329277
