from PIL import Image
import numpy as np, json
from concurrent.futures import ThreadPoolExecutor as P
R='/root/.claude/projects/-home-user-yt-videos/1e0386fe-0b02-5a6a-a402-85878381f99d/tool-results/mcp-Google-Drive-blob-1798417'
C=dict(krishna='161707-lseef8',jamb='162587-vp8z9a',satya='162345-14lv47',surya='163404-w8gdy2',mani='163419-bamsts')
S=dict(dwar='164175-vtojmd',pat='164999-loycnd',gan='166002-axsbjh',dva='194533-wi57oj')
def c(kv):
    n,k=kv;a=np.array(Image.open(R+k+'.png').convert('RGBA'));al=a[...,3];al[al<24]=0
    im=Image.fromarray(a);im=im.crop(Image.fromarray(((al>60)*255).astype('uint8')).getbbox())
    H=420 if n=='mani' else 1400
    im=im.resize((round(im.width*H/im.height),H),Image.LANCZOS);im.save(f'web/cut_{n}.png',compress_level=3);return n,list(im.size)
def s(kv): Image.open(R+kv[1]+'.png').convert('RGB').resize((2880,1920),Image.LANCZOS).save(f'web/set_{kv[0]}.jpg',quality=93)
with P(4) as p: I=dict(p.map(c,C.items()));list(p.map(s,S.items()))
json.dump(I,open('web/img.json','w'));print(I)
