from PIL import Image, ImageDraw, ImageFilter
import numpy as np, json
R='/root/.claude/projects/-home-user-yt-videos/b5a5ab63-6754-59ad-b54f-facf7fccace6/tool-results/mcp-Google-Drive-blob-1797985'
C=dict(garuda='180771-527q1v',indra='181307-tepald',vishnu='180453-7r0c5j',vasuki='180311-03okov',takshaka='180350-7d95u9',agni='285997-juwhzo',vayu='286477-j3dtj3')
P=dict(vajra=('180264-nxn33m',700),pot=('180483-d6jspm',500),chakra=('238436-m9yb5r',1000))
S=dict(svarga='180587-u0lyoq',naga='181346-7y9s5m',ocean='181091-xyqmzn',indraloka='181376-34s3k6')
IMG={}
def load(k):
    im=Image.open(R+k+'.png').convert('RGBA'); a=np.array(im)
    al=a[...,3]; print(k,im.size,'alpha0 %.2f'%(al<8).mean())
    al[al<24]=0; a[...,3]=al; return Image.fromarray(a)
def crop(im):
    al=im.split()[3].point(lambda v:255 if v>60 else 0); b=al.getbbox(); return im.crop(b),b
for n,k in C.items():
    im=load(k)
    if n=='garuda':
        W,H=im.size; m=Image.new('L',(W*2,H*2),0); d=ImageDraw.Draw(m)
        # left wing / right wing polygons in original px
        L=[(0,0),(300,0),(300,240),(345,268),(318,310),(285,385),(300,400),(268,540),(248,640),(248,720),(250,800),(262,840),(262,1200),(0,1200)]
        Rr=[(1024,0),(700,0),(690,230),(640,280),(700,300),(735,345),(742,425),(752,500),(768,560),(806,640),(826,690),(828,750),(832,800),(815,850),(770,855),(765,900),(765,1250),(1024,1250)]
        for p in (L,Rr): d.polygon([(x*2,y*2) for x,y in p],fill=255)
        m=np.array(m.resize((W,H),Image.LANCZOS))/255.; a=np.array(im).astype(float)
        ml=m.copy(); ml[:,512:]=0; mr=m.copy(); mr[:,:512]=0
        _,b=crop(im); s=1400/(b[3]-b[1])
        # wings slightly grown under the body
        for nm,mm in (('gL',ml),('gR',mr),('gB',1-m)):
            q=a.copy()
            if nm!='gB': mm=np.array(Image.fromarray((mm*255).astype('uint8')).filter(ImageFilter.MaxFilter(3)))/255.
            q[...,3]*=mm; o=Image.fromarray(q.astype('uint8')).crop(b).resize((round((b[2]-b[0])*s),1400),Image.LANCZOS); o.save(f'web/cut_{nm}.png')
        print('garuda bbox',b,s)
        f=im.crop((130,860,232,1105)); fm=Image.new('L',f.size,0); ImageDraw.Draw(fm).polygon([(28,0),(52,40),(78,110),(97,200),(101,244),(85,235),(50,180),(22,110),(10,40)],fill=255)
        fa=np.array(f).astype(float); fa[...,3]*=np.array(fm.filter(ImageFilter.GaussianBlur(1.2)))/255.; Image.fromarray(fa.astype('uint8')).save('web/cut_feather.png')
    c,b=crop(im); c=c.resize((round(c.width*1400/c.height),1400),Image.LANCZOS); c.save(f'web/cut_{n}.png'); IMG[n]=[c.width,1400]
for n,(k,w) in P.items():
    c,_=crop(load(k))
    if n=='chakra': c=c.resize((900,900),Image.LANCZOS)
    else: c=c.resize((w,round(c.height*w/c.width)),Image.LANCZOS)
    c.save(f'web/cut_{n}.png'); IMG[n]=list(c.size)
for n,k in S.items(): Image.open(R+k+'.png').convert('RGB').resize((2880,1920),Image.LANCZOS).save(f'web/set_{n}.jpg',quality=93)
print(IMG)
sh=Image.new('RGB',(2400,900),(0,190,0)); x=0
for n in ['garuda','gL','gR','gB','indra','vishnu','vasuki','agni','vayu']:
    i=Image.open(f'web/cut_{n}.png'); i.thumbnail((400,560)); sh.paste(i,(x,0),i); x+=265
x=0
for n in ['feather','vajra','pot','chakra','takshaka']:
    i=Image.open(f'web/cut_{n}.png'); i.thumbnail((400,330)); sh.paste(i,(x,568),i); x+=420
sh.save('sheet_assets.png')
