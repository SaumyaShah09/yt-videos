import json, numpy as np, soundfile as sf, sys
from kokoro_onnx import Kokoro
sys.path.insert(0,'/home/claude/shantanu')
from script import BEATS
VOICE=sys.argv[1] if len(sys.argv)>1 else 'hf_alpha'
SPEED=float(sys.argv[2]) if len(sys.argv)>2 else 0.95
k=Kokoro('/home/claude/kokoro/kokoro-v1.0.onnx','/home/claude/kokoro/voices-v1.0.bin')
SR=24000
audio=[np.zeros(int(0.15*SR),dtype=np.float32)]; t=0.15
tl=[]
for bid,lines in BEATS:
    b0=t; cues=[]
    for ln in lines:
        s,sr=k.create(ln.replace('।','.'),voice=VOICE,speed=SPEED,lang='hi'); assert sr==SR
        d=len(s)/SR; cues.append({'text':ln,'start':round(t,3),'end':round(t+d,3)})
        audio.append(s.astype(np.float32)); t+=d
        gap=0.18; audio.append(np.zeros(int(gap*SR),dtype=np.float32)); t+=gap
    t+=0.12; audio.append(np.zeros(int(0.12*SR),dtype=np.float32))
    tl.append({'id':bid,'start':round(b0,3),'end':round(t,3),'cues':cues})
a=np.concatenate(audio); sf.write('build/narration.wav',a,SR)
json.dump({'voice':VOICE,'dur':round(t,3),'beats':tl},open('build/timing.json','w'),ensure_ascii=False,indent=1)
print('total',round(t,2),'s'); [print(b['id'],b['start'],b['end']) for b in tl]
