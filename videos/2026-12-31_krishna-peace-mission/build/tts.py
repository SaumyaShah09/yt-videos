import json,numpy as np,soundfile as sf
from kokoro_onnx import Kokoro
from script import BEATS
k=Kokoro('kokoro/kokoro-v1.0.onnx','kokoro/voices-v1.0.bin');SR=24000
G,E=0.32,0.28
clips=[[k.create(l.replace('।','.'),voice='hf_alpha',speed=1.08,lang='hi')[0].astype('float32') for l in ls] for _,ls in BEATS]
def trim(s):
    i=np.where(abs(s)>0.01)[0];return s[max(0,i[0]-480):i[-1]+1900]
clips=[[trim(s) for s in c] for c in clips]
raw=sum(len(s)/SR for c in clips for s in c);print('speech',raw,'words',sum(len(l.split()) for _,ls in BEATS for l in ls))
z=lambda d:np.zeros(int(d*SR),'float32');a=[z(.12)];t=.12;tl=[]
for (b,ls),c in zip(BEATS,clips):
    b0=t;q=[]
    for l,s in zip(ls,c):
        d=len(s)/SR;q.append(dict(text=l,start=round(t,3),end=round(t+d,3)));a+=[s,z(G)];t+=d+G
    a.append(z(E));t+=E;tl.append(dict(id=b,start=round(b0,3),end=round(t,3),cues=q))
a.append(z(.8));t+=.8
sf.write('narration.wav',np.concatenate(a),SR);json.dump(dict(voice='hf_alpha',dur=round(t,3),beats=tl),open('web/timing.json','w'),ensure_ascii=False,indent=1)
print('total',t);[print(x['id'],[(y['start'],y['end']) for y in x['cues']]) for x in tl]
