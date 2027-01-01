from PIL import Image,ImageFilter
import numpy as np,json
from concurrent.futures import ProcessPoolExecutor as P
R='/root/.claude/projects/-home-user-yt-videos/55a15abd-3c19-5533-be15-2f9b7092647c/tool-results/mcp-Google-Drive-blob-17987627'
C=dict(kunti='40189-7lvvkd',duryo='40149-qwd7wq',yudh='40176-uw1tol',dhrit='40133-gy8y22',vidura='40012-apjlp8',bhima='40060-s2am7m',sahadeva='40435-5ux42i',karna='51460-vuqzrk',shakuni='51887-adtn1f',arjuna='52755-pcra32',nakula='52969-tm45ft',house='40399-59nih7')
S=dict(vara='40670-ru6yyz',hast='40553-mekig4',dvai='54400-th8p9a')
def c(kv):
    n,f=kv;a=np.array(Image.open(R+f+'.png').convert('RGBA'));al=a[...,3];H=n=='house'
    al[al<(140 if H else 24)]=0;im=Image.fromarray(a)
    if H: im.putalpha(im.getchannel('A').filter(ImageFilter.MinFilter(5)).filter(ImageFilter.GaussianBlur(.7)))
    im=im.crop(Image.fromarray(((np.array(im)[...,3]>60)*255).astype('uint8')).getbbox())
    im=im.resize((round(im.width*1400/im.height),1400),Image.LANCZOS);im.save(f'web/cut_{n}.png',compress_level=3);return n,list(im.size)
def s(kv): Image.open(R+kv[1]+'.png').convert('RGB').resize((2880,1920),Image.LANCZOS).save(f'web/set_{kv[0]}.jpg',quality=93)
if __name__=='__main__':
    with P(4) as p: I=dict(p.map(c,C.items()));list(p.map(s,S.items()))
    json.dump(I,open('web/img.json','w'));print(I)
