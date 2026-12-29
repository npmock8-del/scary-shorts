import json,numpy as np,soundfile as sf
from kokoro_onnx import Kokoro
k=Kokoro('kokoro-v1.0.onnx','voices-v1.0.bin'); SR=24000
P={
'town':(.5,[('hook',"None of them started out as monsters.",.75),
 ('lake',"This is Harrow Lake. A small town, at the end of a long road.",.45),
 ('vow',"The old families believed the lake was listening. So when they made a promise, they made it out loud, at the edge of the water.",.45),
 ('vow',"And in Harrow Lake, a promise is forever.",.8),
 ('freeze',"Then came the longest night of the year. The lake froze from the bottom up. And the cold climbed out of it, and walked into town.",.5),
 ('dark',"By morning, every house was dark. The people were gone.",.6),
 ('dark',"But the lake had kept their promises.",.9),
 ('sign',"That is what a monster is, in Harrow Lake. A promise, with nobody left inside it.",.6),
 ('sign',"Each one has a rule. Break it, and you become part of the promise.",.6),
 ('sign',"These are the first five.",.5)],.7),
'p1':(.6,[('p',"First, there was the toymaker. He made a toy for every child in Harrow Lake.",.4),
 ('p',"When wolves came down to the gate one winter, he built one more. Twelve feet tall. The children waved at it every morning.",.4),
 ('p',"They called it their friend.",.9)],0),
'p2':(.6,[('p',"Then, the boy who lived on Church Street. He was small, and quiet, and he loved one game.",.4),
 ('p',"Nobody could ever find him. After a while, they stopped looking.",.45),
 ('p',"He thought that meant he was winning.",.9)],0),
'p3':(.6,[('p',"The lamplighter knew every window in town by name.",.4),
 ('p',"Each evening he walked the streets with a flame, so nobody would have to come home in the dark. People left warm bread on the step for him.",.4),
 ('p',"They called him Old Wick.",.9)],0),
'p4':(.6,[('p',"Nan made every coat in Harrow Lake. And inside each one, she sewed a name.",.4),
 ('p',"If a child got lost, somebody would read it, and bring them home.",.45),
 ('p',"She used to say, nobody gets lost on my thread.",.9)],0),
'p5':(.6,[('p',"And then there was the captain. When something fell through the ice, he went down for it. Rings. Keys. Once, a dog.",.4),
 ('p',"Before every dive, he knocked twice on his helmet. It meant, I'm coming back.",.95)],0),
'outro':(.5,[('five',"Five promises. All of them kept.",.8),
 ('field',"But there is a field outside of town, with two posts in it. One of them has been empty for a long time.",.6),
 ('field',"It's waiting for somebody your size.",.9),
 ('ask',"Until then, tell me. Which one would get you first?",.8),
 ('sign',"Like and subscribe. Or the next promise you make, the lake will hear it.",.4)],7.0)}
T={}
for n,(lead,ls,tail) in P.items():
    ch=[np.zeros(int(lead*SR),'f4')]; t=len(ch[0])/SR; ev=[]
    for sc,tx,p in ls:
        a,_=k.create(tx,voice='am_michael',speed=.92,lang='en-us'); a=a.astype('f4'); i=np.where(abs(a)>.008)[0]; a=a[max(0,i[0]-900):i[-1]+2400]
        m=240; a[:m]*=np.linspace(0,1,m); a[-m:]*=np.linspace(1,0,m)
        ev.append(dict(sc=sc,text=tx,t=t,end=t+len(a)/SR)); ch+= [a,np.zeros(int(p*SR),'f4')]; t+=(len(a)+int(p*SR))/SR
    ch.append(np.zeros(int(tail*SR),'f4')); t+=int(tail*SR)/SR
    x=np.concatenate(ch); F=int(np.ceil(t*30)); x=np.pad(x,(0,max(0,F*800-len(x))))[:F*800]
    sf.write(f'vo_{n}.wav',x,SR); T[n]=dict(frames=F,ev=ev); print(n,F/30); [print('  ',round(e['t'],2),round(e['end'],2),e['text']) for e in ev]
json.dump(T,open('vo.json','w'),indent=0)
