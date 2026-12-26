# one clock for picture and sound: when each number lands, when each hand plants, when the body bumps down
import json,math
TL=json.load(open('tl.json')); EV=TL['ev']; W_={'one':1,'two':2,'three':3,'four':4,'five':5,'six':6,'seven':7,'eight':8,'nine':9}
NUM={W_[e['text'].lower().strip('.')]:e['t'] for e in EV if e['kind']=='say' and e['text'].lower().strip('.') in W_}
SAY={}; [SAY.setdefault(e['scene'],[]).append(e) for e in EV if e['kind']=='say' and e['text'].lower().strip('.') not in W_]
sm=lambda a,b,x:(lambda u:u*u*(3-2*u))(min(1,max(0,(x-a)/(b-a))))
# a cycle: hand A plants, hand B plants, then the body slides down n steps with a bump on each
class Cyc:
    def __init__(s,a,n=1,h=.32,gap=.12,slide=.30): s.a=a;s.n=n;s.h=h; s.p1=a+h; s.p2=s.p1+gap+h; s.b0=s.p2+gap; s.sl=slide; s.bumps=[s.b0+slide*(i+1) for i in range(n)]; s.end=s.bumps[-1]
    def hand(s,which,t):   # (progress, lift)
        p=s.p1 if which==0 else s.p2; u=min(1,max(0,(t-(p-s.h))/s.h)); return u*u*(3-2*u),math.sin(math.pi*u)
    def body(s,t):         # steps moved, falls onto each step
        o=0
        for i in range(s.n): u=min(1,max(0,(t-(s.b0+i*s.sl))/s.sl)); o+=u**1.8
        return o
    def jolt(s,t): return sum(math.exp(-(t-b)*13)*math.cos((t-b)*38) for b in s.bumps if t>=b)
_r=SAY['reveal']
WHO=Cyc(NUM[1],1,.26,.05,.26)
FIVE=Cyc(NUM[5]+.05,3,.42,.12,.30)
SIX=Cyc(SAY['crawl'][1]['t'],3,.42,.08,.32)
EIGHT=[Cyc(NUM[8],1,.20,.03,.22),Cyc(_r[0]['t']+1.35,1,.24,.05,.24),Cyc(_r[1]['t']-.05,1,.24,.05,.26)]
GROW=SAY['home'][0]['t']+1.15; GROWN=GROW+1.5
