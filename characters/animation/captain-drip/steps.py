"""One clock for picture and sound: when he steps, knocks, and scares."""
import json,math
TL=json.load(open('tl.json')); EV=TL['ev']; TOT=TL['total']; st={}; [st.setdefault(e['scene'],e['t']) for e in EV]
SAY={}; [SAY.setdefault(e['scene'],[]).append(e) for e in EV if e['kind']=='say']; HITS=[e['t'] for e in EV if e['kind']=='sfx']
order=list(st); end={s:(st[order[i+1]] if i+1<len(order) else TOT) for i,s in enumerate(order)}
sm=lambda a,b,x:(lambda u:u*u*(3-2*u))(min(1,max(0,(x-a)/(b-a))))
def word(e,w): i=e['text'].lower().index(w); return e['t']+(e['end']-e['t'])*i/len(e['text'])
class Walk:
    """Underwater walk on dry land. Step k lands at t0+k*P. He pushes off, hangs in the air too long, then drops his whole weight."""
    def __init__(s,t0,P=1.2,S=.46): s.t0=t0;s.P=P;s.S=S
    def ph(s,t): return (t-s.t0)/s.P
    def x(s,t): p=s.ph(t); return s.S*(p-.085*math.sin(2*math.pi*(p-.10)))
    def y(s,t):
        f=s.ph(t)%1; return -.040*math.exp(-f*9)*(1-math.exp(-f*40))-.012+.060*math.sin(math.pi*min(1,f**.85))**1.3
    def foot(s,t,w):
        """distance ahead of the body, height, toe pitch for foot w (0 right, 1 left)"""
        p=s.ph(t); k=2*math.floor((p-w)/2)+w; q=p-k; X=lambda j:s.S*(j+.42)
        if q<=1.02: return X(k)-s.x(t),0,-.0
        v=(q-1.02)/.98; e=sm(0,.86,v); h=math.sin(math.pi*min(1,v**.80))**1.1
        return X(k)+(X(k+2)-X(k))*e-s.x(t),.12*h,.55*math.sin(math.pi*min(1,v*1.7))*(v<.59)-.25*h*(v>.4)
    def lands(s,a,b): return [s.t0+k*s.P for k in range(math.ceil((a-s.t0)/s.P),math.floor((b-s.t0)/s.P)+1)]
hk=SAY['hook'][1]; SLAP=word(hk,'knocks')+.10; SLAPS=[SLAP,SLAP+.46]
W_WHO=Walk(st['who']+.35,1.25,.42); W_WALK=Walk(st['walk']+.30,1.20,.46); FLIP=st['sign']+.95
SG=SAY['sign']; CUT_S=word(SG[0],'so they')-.12
UN=SAY['under']; CUT_U=UN[0]['end']+1.25; KN=[UN[0]['end']+x for x in (.12,.50,.88)]; BK=[UN[1]['end']+x for x in (.08,.56,1.04)]
FT=SAY['foot'][0]; STEPS=[st['foot']-.10+.36*i for i in range(8)]
GL=SAY['glass']; TAP=[GL[0]['end']+x for x in (.10,.38,.66)]; TURN=word(GL[1],'turns')+.02
YO=SAY['yours']; CUT_Y=YO[1]['t']-.16; POUND=[CUT_Y+.25+.36*i for i in range(6)]
EN=SAY['end'][0]; RAP=[EN['end']+x for x in (.10,.46,.82)]; J=HITS[0]
