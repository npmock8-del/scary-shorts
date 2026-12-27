import json,numpy as np,soundfile as sf
from kokoro_onnx import Kokoro
from story import *
k=Kokoro('kokoro-v1.0.onnx','voices-v1.0.bin'); SR=24000
t=0; ev=[]; chunks=[]
def sil(d):
    global t; n=round(d*SR); chunks.append(np.zeros(n,'f4')); t+=n/SR
for s in S:
    sc,kind=s[:2]
    if kind=='rest': ev.append(dict(scene=sc,kind=kind,t=t)); sil(s[2])
    elif kind=='sfx': ev.append(dict(scene=sc,kind=kind,t=t,name=s[2]))
    elif kind=='flash':
        for i in range(s[3]):
            ev.append(dict(scene=sc,kind='flash',t=t,who=s[2],dur=FLASH_ON)); sil(FLASH_ON+FLASH_GAP)
    else:
        a,sr=k.create(s[2],voice=VOICE,speed=SPEED,lang='en-us'); a=a.astype('f4')
        i=np.where(np.abs(a)>.008)[0]; a=a[max(0,i[0]-900):i[-1]+2400]
        n=240; a[:n]*=np.linspace(0,1,n); a[-n:]*=np.linspace(1,0,n)
        ev.append(dict(scene=sc,kind='say',t=t,end=t+len(a)/SR,text=s[2])); chunks.append(a); t+=len(a)/SR; sil(s[3])
sf.write('voice.wav',np.concatenate(chunks),SR); json.dump(dict(total=t,ev=ev),open('tl.json','w'),indent=0)
print(t); last=None
for e in ev:
    if e['scene']!=last: print(e['scene'],round(e['t'],2)); last=e['scene']
