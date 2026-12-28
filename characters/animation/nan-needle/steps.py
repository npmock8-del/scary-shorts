# one clock for picture and sound. Her walk: the hands are the feet. One hand locks on the thread, the whole body slides up to it, then the other hand reaches past
import json,math
TL=json.load(open('tl.json')); EV=TL['ev']; TOT=TL['total']; st={}; [st.setdefault(e['scene'],e['t']) for e in EV]
SAY={}; [SAY.setdefault(e['scene'],[]).append(e) for e in EV if e['kind']=='say']; HITS=[e['t'] for e in EV if e['kind']=='sfx']
order=list(st); end={s:(st[order[i+1]] if i+1<len(order) else TOT) for i,s in enumerate(order)}
sm=lambda a,b,x:(lambda u:u*u*(3-2*u))(min(1,max(0,(x-a)/(b-a))))
def word(e,w): i=e['text'].lower().index(w); return e['t']+(e['end']-e['t'])*i/len(e['text'])
class Haul:
    """grab k happens at t0+k*P. x is how far she has slid"""
    def __init__(s,t0,P=1.2,D=330,stop=1e9): s.t0=t0;s.P=P;s.D=D;s.stop=stop
    def ph(s,t): return (min(t,s.stop)-s.t0)/s.P
    def x_(s,p): return s.D*(p-.145*math.sin(2*math.pi*(p-.06)))
    def x(s,t): return s.x_(s.ph(t))
    def lean(s,t): f=s.ph(t)%1; return 15-11*math.sin(math.pi*sm(.02,.95,f)) 
    def hands(s,t,far=455):
        """for each hand: distance ahead of her body origin, height above the thread, how closed the grip is"""
        o=[]; p=s.ph(t); hold=1.12
        for w in (0,1):
            k=2*math.floor((p-w)/2)+w; q=p-k
            if q<=hold: o.append((s.x_(k)+far-s.x_(p),0,1))
            else:
                u=(q-hold)/(2-hold); e=u*u*(3-2*u); a=s.x_(k)+far-s.x_(k+hold); o.append((a+(s.x_(k+2)+far-s.x_(p)-a)*e,math.sin(math.pi*u)**.8,1-math.sin(math.pi*u)))
        return o
    def grabs(s,a,b): return [s.t0+k*s.P for k in range(math.ceil((a-s.t0)/s.P),math.floor((min(b,s.stop)-s.t0)/s.P)+1)]
hk=SAY['hook'][0]; TUG0=word(hk,"don't pull")+.05
PULL=word(SAY['pull'][0],'pull one'); KNOW=st['know']+.05
WS=SAY['walk'][0]; W_WALK=Haul(word(WS,'she pulls')-2*1.18,1.18,340)
D0,D1=SAY['door']; TIGHT=word(D0,'tight'); W_DOOR=Haul(D1['t']+.35,.72,1)
REV=HITS[0]; e_=SAY['end'][0]; W_END=Haul(st['end']+.1,.78,1); YANK=HITS[2]
