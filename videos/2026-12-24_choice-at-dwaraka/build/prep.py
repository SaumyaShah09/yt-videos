from PIL import Image
import numpy as np
R='/root/.claude/projects/-home-user-yt-videos/77ed6430-dc5c-59c4-b9f6-de2c76b83063/tool-results/mcp-Google-Drive-blob-1798071'
C=dict(krishna='562906-g1vr9e',arjuna='562869-mofj2w',duryodhana='563031-65p9ec',chariot='574198-cexpz7')
S=dict(dwaraka='563183-r9abil',kuru='563050-glmfs5',upap='563742-l44zfg',hast='563410-glmi8l')
IMG={}
for n,k in C.items():
    a=np.array(Image.open(R+k+'.png').convert('RGBA')); al=a[...,3]; al[al<24]=0; im=Image.fromarray(a)
    b=Image.fromarray(((al>60)*255).astype('uint8')).getbbox(); im=im.crop(b); h=1000 if n=='chariot' else 1400
    im=im.resize((round(im.width*h/im.height),h),Image.LANCZOS); im.save(f'web/cut_{n}.png'); IMG[n]=[im.width,h]
for n,k in S.items(): Image.open(R+k+'.png').convert('RGB').resize((2880,1920),Image.LANCZOS).save(f'web/set_{n}.jpg',quality=93)
print(IMG)
sh=Image.new('RGB',(2000,800),(0,190,0));x=0
for n in C:
    i=Image.open(f'web/cut_{n}.png');i.thumbnail((700,760));sh.paste(i,(x,0),i);x+=i.width+20
sh.save('sheet_assets.jpg')
d=Image.open('web/set_dwaraka.jpg'); sh=Image.new('RGB',(1620,960))
for j,(sc,ox,oy) in enumerate([(1.6,0,-175),(1.35,0,30),(1.6,330,-175)]):
    c=d.crop((int(ox/sc),int(-oy/sc) if oy<0 else 0,int((ox+1080)/sc),int((1920-oy)/sc) if oy<0 else int(1920/sc))).resize((540,960)); sh.paste(c,(j*540,0))
sh.save('sheet_dw.jpg')
