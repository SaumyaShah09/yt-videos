from PIL import Image
import numpy as np,json,glob
from concurrent.futures import ProcessPoolExecutor as P
R='/root/.claude/projects/-home-user-yt-videos/2d7c76b6-5b4c-5fc8-8132-c366d12fae5b/tool-results/mcp-Google-Drive-blob-1798676'
C=dict(krishna='350966-7udl7p',duryo='351911-jd4hcz',yudh='352122-rgsiw3',dhrit='352588-51gksj',bhishma='353234-qxansu',drona='354269-42pz55',vidura='354413-x00zde',dush='354965-32oeid',shakuni='355386-2hlu8o',karna='356039-bu5yd3',satyaki='356856-9wepm4',draupadi='357166-96kg3l',arjuna='357737-pi6n7f')
S=dict(upa='359182-xufk8b',hast='359160-tebc65',kuru='359027-om8occ')
def c(kv):
    n,f=kv;a=np.array(Image.open(f).convert('RGBA'));al=a[...,3];al[al<24]=0
    im=Image.fromarray(a);im=im.crop(Image.fromarray(((al>60)*255).astype('uint8')).getbbox())
    im=im.resize((round(im.width*1400/im.height),1400),Image.LANCZOS);im.save(f'web/cut_{n}.png',compress_level=3);return n,list(im.size)
def s(kv): Image.open(R+kv[1]+'.png').convert('RGB').resize((2880,1920),Image.LANCZOS).save(f'web/set_{kv[0]}.jpg',quality=93)
if __name__=='__main__':
    F={k:R+v+'.png' for k,v in C.items()}
    b=sorted(glob.glob(R[:-7]+'*.png'))[-1];F['balarama']=b;print(b)
    with P(4) as p: I=dict(p.map(c,F.items()));list(p.map(s,S.items()))
    json.dump(I,open('web/img.json','w'));print(I)
