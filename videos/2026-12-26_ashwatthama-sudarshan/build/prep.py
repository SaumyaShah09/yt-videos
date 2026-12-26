from PIL import Image
import numpy as np, json
from concurrent.futures import ThreadPoolExecutor as P
R='/root/.claude/projects/-home-user-yt-videos/44f7e5b6-66b3-547f-b206-95ad88761411/tool-results/mcp-Google-Drive-blob-17982443'
C=dict(krishna='53884-2q3nos',ashw='54659-k4yhxk',drona='55486-93cv3j',arjuna='55349-g0698i',yudh='56463-lf9s1m',bhima='56426-ecjuqt',chakra='57003-lxe68o',astra='57192-qp4bdh',gada='57888-kxaqbl',bow='58476-ew4dhr',shakti='58654-uv3gk0')
S=dict(ocean='60298-ylf9zw',dwar='60279-4afqem',hast='61173-wcifay',kuru='61155-4lge73')
def c(kv):
    n,k=kv;a=np.array(Image.open(R+k+'.png').convert('RGBA'));al=a[...,3]
    al[al<(110 if n in('astra','bow','shakti','chakra') else 24)]=0
    im=Image.fromarray(a);im=im.crop(Image.fromarray(((al>60)*255).astype('uint8')).getbbox())
    if n in('astra','bow','shakti','chakra'): w=1200;im=im.resize((w,round(im.height*w/im.width)),Image.LANCZOS)
    else: im=im.resize((round(im.width*1400/im.height),1400),Image.LANCZOS)
    im.save(f'web/cut_{n}.png',compress_level=3);return n,list(im.size)
def s(kv): Image.open(R+kv[1]+'.png').convert('RGB').resize((2880,1920),Image.LANCZOS).save(f'web/set_{kv[0]}.jpg',quality=93)
with P(4) as p: I=dict(p.map(c,C.items()));list(p.map(s,S.items()))
json.dump(I,open('web/img.json','w'));print(I)
sh=Image.new('RGB',(2100,1000),(0,190,0))
for i,n in enumerate(C):
    m=Image.open(f'web/cut_{n}.png');m.thumbnail((340,480));sh.paste(m,((i%6)*350,(i//6)*500),m)
sh.save('sheet_assets.jpg')
