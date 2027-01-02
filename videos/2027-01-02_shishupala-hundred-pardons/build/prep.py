from PIL import Image,ImageFilter
import numpy as np,json
from concurrent.futures import ProcessPoolExecutor as P
R='/root/.claude/projects/-home-user-yt-videos/6299c31f-24e0-5b83-99ac-43675fb9b815/tool-results/mcp-Google-Drive-blob-1798849'
C=dict(shish='146802-u2wgxt',krish='146951-xdxifx',rukm='147547-9lini3',yudh='148167-if37ek',chakra='148573-13yqha',jara='197547-i2isin',bala='197608-vpbl5i')
S=dict(indra='149517-tpf20e',dwar='149746-jiqxnb',mahi='198847-sgjw8v',mith='199645-b3t5wv',maga='199623-s1yrqj')
def c(kv):
    n,f=kv;a=np.array(Image.open(R+f+'.png').convert('RGBA'));al=a[...,3];H=n=='chakra'
    al[al<(140 if H else 24)]=0;im=Image.fromarray(a)
    if H: im.putalpha(im.getchannel('A').filter(ImageFilter.MinFilter(5)).filter(ImageFilter.GaussianBlur(.7)))
    im=im.crop(Image.fromarray(((np.array(im)[...,3]>60)*255).astype('uint8')).getbbox())
    im=im.resize((700,700) if H else (round(im.width*1400/im.height),1400),Image.LANCZOS);im.save(f'web/cut_{n}.png',compress_level=3);return n,list(im.size)
def s(kv): Image.open(R+kv[1]+'.png').convert('RGB').resize((2880,1920),Image.LANCZOS).save(f'web/set_{kv[0]}.jpg',quality=93)
if __name__=='__main__':
    with P(4) as p: I=dict(p.map(c,C.items()));list(p.map(s,S.items()))
    json.dump(I,open('web/img.json','w'));print(I)
