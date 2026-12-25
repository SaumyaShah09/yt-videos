from PIL import Image
import numpy as np
R='/root/.claude/projects/-home-user-yt-videos/32ab0fa0-54a5-56f5-89ab-8d895aaba328/tool-results/mcp-Google-Drive-blob-1798'
C=dict(krishna='157985950-9p3ja1',arjuna='157986027-nlcijl',bhagadatta='157986439-kq1x3e',bhima='157985931-r3xr3u',elephant='157986120-7yic4b',chariot='157986235-iqgt8m',naraka='158014880-yg3iv5',vishnu='158014243-k2msmk',astra='157986298-53t6h0')
S=dict(kuru='157986223-yg9p0x',upap='157986835-68bsb5',svarga='158015291-8fmh0j')
IMG={}
for n,k in C.items():
    a=np.array(Image.open(R+k+'.png').convert('RGBA')); al=a[...,3]; al[al<24]=0; im=Image.fromarray(a)
    im=im.crop(Image.fromarray(((al>60)*255).astype('uint8')).getbbox()); h={'chariot':1000,'astra':300}.get(n,1400)
    im=im.resize((round(im.width*h/im.height),h),Image.LANCZOS); im.save(f'web/cut_{n}.png'); IMG[n]=[im.width,h]
for n,k in S.items(): Image.open(R+k+'.png').convert('RGB').resize((2880,1920),Image.LANCZOS).save(f'web/set_{n}.jpg',quality=93)
print(IMG)
sh=Image.new('RGB',(2100,1000),(0,190,0));x=0
for n in C:
    i=Image.open(f'web/cut_{n}.png');i.thumbnail((400,480));p=list(C).index(n);sh.paste(i,((p%5)*415,(p//5)*500),i)
sh.save('sheet_assets.jpg')
