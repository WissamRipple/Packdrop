import json,subprocess
subprocess.run('pip install -q pillow',shell=True)
from PIL import Image
import urllib.request,io
for k,us in json.load(open('bilder.json')).items():
    for i,u in enumerate(us):
        try:
            d=urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'Mozilla/5.0'}),timeout=20).read();im=Image.open(io.BytesIO(d)).convert('RGBA');b=Image.new('RGBA',im.size,'white');b.alpha_composite(im);b=b.convert('RGB');b.thumbnail((480,480));q=Image.new('RGB',(480,480),'white');q.paste(b,((480-b.width)//2,(480-b.height)//2));q.save(f'ut/{k}-{i}.jpg',quality=90)
        except Exception as e:print(k,i,e)
