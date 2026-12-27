from PIL import Image
import numpy as np, json
from concurrent.futures import ThreadPoolExecutor as P
R='/root/.claude/projects/-home-user-yt-videos/3b6ae96c-cb16-5345-8183-00a795bf6c17/tool-results/mcp-Google-Drive-blob-17983308'
C=dict(karna='03147-0idyb2',kunti='03655-dil1u9',arjuna='04183-a1x2j1',duryo='04828-lf4h45',surya='05458-bfl43q',yudh='05679-q0d120',bhima='06291-amfctg',nakula='06776-emw8zd',sahadeva='07413-x3gfm5')
S=dict(ganga='08115-sj6aps',hast='08933-us3yrb',kuru='09172-5m6tjz')
def c(kv):
    n,k=kv;a=np.array(Image.open(R+k+'.png').convert('RGBA'));al=a[...,3];al[al<24]=0
    im=Image.fromarray(a);im=im.crop(Image.fromarray(((al>60)*255).astype('uint8')).getbbox())
    im=im.resize((round(im.width*1400/im.height),1400),Image.LANCZOS);im.save(f'web/cut_{n}.png',compress_level=3);return n,list(im.size)
def s(kv): Image.open(R+kv[1]+'.png').convert('RGB').resize((2880,1920),Image.LANCZOS).save(f'web/set_{kv[0]}.jpg',quality=93)
with P(4) as p: I=dict(p.map(c,C.items()));list(p.map(s,S.items()))
json.dump(I,open('web/img.json','w'));print(I)
