from PIL import Image
import numpy as np, json, glob
from concurrent.futures import ThreadPoolExecutor as P
R='/root/.claude/projects/-home-user-yt-videos/c05472f7-2d98-5cb0-b2db-36576fdfbb94/tool-results/mcp-Google-Drive-blob-17985899'
C=dict(gandhari='58457-v36myf',krishna='58989-3q5fdw',duryo='59681-lol5qb',yudh='59901-3l1wmh',dhrit='60688-vnb03k',satyaki='61693-ishh99',kritavarma='61565-gz2pbm',arjuna='87679-xk5oq6')
S=dict(kuru='62192-ml4oz1',hast='63062-j80ctp',prab='64451-ajvs4i',dvai='64946-hih0yh')
def c(kv):
    n,k=kv;a=np.array(Image.open(R+k+'.png').convert('RGBA'));al=a[...,3];al[al<24]=0
    im=Image.fromarray(a);im=im.crop(Image.fromarray(((al>60)*255).astype('uint8')).getbbox())
    im=im.resize((round(im.width*1400/im.height),1400),Image.LANCZOS);im.save(f'web/cut_{n}.png',compress_level=3);return n,list(im.size)
def s(kv): Image.open(R+kv[1]+'.png').convert('RGB').resize((2880,1920),Image.LANCZOS).save(f'web/set_{kv[0]}.jpg',quality=93)
with P(4) as p: I=dict(p.map(c,C.items()));list(p.map(s,S.items()))
json.dump(I,open('web/img.json','w'));print(I)
