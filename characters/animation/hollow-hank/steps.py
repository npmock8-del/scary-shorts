"""One clock for picture and sound: when he steps, twitches, grabs and scares."""
import json,math
TL=json.load(open('tl.json')); EV=TL['ev']; TOT=TL['total']; st={}; [st.setdefault(e['scene'],e['t']) for e in EV]
SAY={}; [SAY.setdefault(e['scene'],[]).append(e) for e in EV if e['kind']=='say']; HITS=[e['t'] for e in EV if e['kind']=='sfx']
order=list(st); end={s:(st[order[i+1]] if i+1<len(order) else TOT) for i,s in enumerate(order)}
sm=lambda a,b,x:(lambda u:u*u*(3-2*u))(min(1,max(0,(x-a)/(b-a))))
def word(e,w): i=e['text'].lower().index(w); return e['t']+(e['end']-e['t'])*i/len(e['text'])
class Walk:
    """Boneless walk. The leg lands straight, then the knee gives way backwards, he sags, and the whole body flops onto the next leg."""
    def __init__(s,t0,P=.80,S=.50): s.t0=t0;s.P=P;s.S=S
    def ph(s,t): return (t-s.t0)/s.P
    def x(s,t): p=s.ph(t); return s.S*(p-.075*math.sin(2*math.pi*(p-.05)))
    def y(s,t):
        f=s.ph(t)%1; return -.030-.095*math.sin(math.pi*min(1,f/.62))**1.4*(f<.62)+.018*math.sin(math.pi*max(0,(f-.62)/.38))
    def foot(s,t,w):
        p=s.ph(t); k=2*math.floor((p-w)/2)+w; q=p-k; X=lambda j:s.S*(j+.45)
        if q<=1.06: return X(k)-s.x(t),0,0.
        v=(q-1.06)/.94; e=sm(.05,.95,v); h=math.sin(math.pi*v)**.9
        return X(k)+(X(k+2)-X(k))*e-s.x(t),.24*h,.75*math.sin(math.pi*min(1,v*1.25))*(v<.8)
    def lands(s,a,b): return [s.t0+k*s.P for k in range(math.ceil((a-s.t0)/s.P),math.floor((b-s.t0)/s.P)+1)]
hk=SAY['hook']; LOOK=word(hk[0],'has')+.02; TWITCH=hk[1]['end']+.12
FLIP=word(SAY['sign'][0],'harrow')
FZ=SAY['freeze']; CUT_F=FZ[1]['t']-.14; CURL=word(FZ[1],'only'); WAKE=FZ[1]['end']+.02
RU=SAY['rule'][0]; DOWN=word(RU,'climb')+.12; CUT_R=word(RU,'somebody')-.02; CAW=RU['end']+.18
WK=SAY['walk']; CUT_W=WK[1]['t']-.20; W_A=Walk(st['walk']-.2,.82,.46); W_B=Walk(CUT_W+.1,.74,.50)
PO=SAY['porch'][0]; GRAB=word(PO,'took'); PULL=PO['end']+.10
TW=SAY['twist'][0]; FING=word(TW,'never'); LIFT=TW['end']+.05
PV=SAY['pov']; PAN=PV[0]['end']-.25; FACE=PAN+.50; LEAN=word(PV[1],'fits')
EN=SAY['end'][0]; TURN=word(EN,'or tonight')+.05; J=HITS[0]; W_E=Walk(TURN+.75,.56,-.40)
