import json,subprocess
b=[x for x in json.load(open('vakt/butiker.json')) if x['id'].startswith('webhallen')];json.dump(b,open('vakt/butiker.json','w'),ensure_ascii=False)
def k(c):
    r=subprocess.run(c,shell=True,capture_output=True,text=True);open('ut/kor.txt','a').write(c+'\n'+r.stdout[-6000:]+r.stderr[-2500:]+'\n')
k('python vakt/vakt.py ut/data');k('python tester/kontroll.py ut/data/varor.json 60');k('python tester/kontroll.py ut/data/spelvaror.json 40')
subprocess.run('mv ut/data/* ut/',shell=True)
