# one clock for picture and sound. Her walk: fast tiptoe steps, then dead still
import json,math
TL=json.load(open('tl.json')); EV=TL['ev']; TOT=TL['total']; st={}; [st.setdefault(e['scene'],e['t']) for e in EV]
SAY={}; [SAY.setdefault(e['scene'],[]).append(e) for e in EV if e['kind']=='say']; HITS=[e['t'] for e in EV if e['kind']=='sfx' and e['name']=='hit']
order=list(st); end={s:(st[order[i+1]] if i+1<len(order) else TOT) for i,s in enumerate(order)}
sm=lambda a,b,x:(lambda u:u*u*(3-2*u))(min(1,max(0,(x-a)/(b-a))))
def word(e,w): i=e['text'].lower().index(w); return e['t']+(e['end']-e['t'])*i/len(e['text'])
CREAK=[e['t'] for e in EV if e['kind']=='sfx' and e['name']=='creak'][0]; STOP=CREAK+.10
class Tip:
    """step k lands at t0+k*P. ph counts steps; it freezes at stop"""
    def __init__(s,t0,P=.25,D=118,stop=1e9): s.t0=t0;s.P=P;s.D=D;s.stop=stop
    def ph(s,t): return (min(t,s.stop)-s.t0)/s.P
    def x(s,t): return s.D*s.ph(t)
    def feet(s,t):
        """per foot: toe distance from the hips, lift 0..1. a planted toe never slides"""
        p=s.ph(t); o=[]
        for w in (0,1):
            k=2*math.floor((p-w)/2)+w; q=p-k   # planted from k to k+1.12, then swings to k+2
            a=(k+.56-p)*s.D; h=1.12
            if q<=h: o.append((a,0.))
            else: u=(q-h)/(2-h); e=u*u*(3-2*u); o.append((a+2*s.D*e,math.sin(math.pi*u)))
        return o
    def lands(s,a,b): return [s.t0+k*s.P for k in range(math.ceil((a-s.t0)/s.P),math.floor((min(b,s.stop)-s.t0)/s.P)+1)]
WALK=Tip(st['walk']-.1,.25,118,st['walk']-.1+.25*(round((STOP-st['walk']+.1)/.25-.55)+.62))   # stops with one foot in the air
NEAR=word(SAY['walk'][0],'fast')-.15
PUT0=st['buy']+.15; PUTP=.205; PUTS=[PUT0+PUTP*(i+1) for i in range(0,16)]
SP=word(SAY['spent'][0],'spent'); SPIN=SP+.18
M1,M2=SAY['more']; T2=word(M1,'second'); T3=word(M2,'third')+.34
CT=SAY['count']; N1=[CT[i]['t']+.05 for i in (1,2,3)]
EE=SAY['end'][0]; BURST=HITS[1]
PAYE=SAY['pay'][0]; TAPS=[word(PAYE,'the deal')+.02,word(PAYE,'done')-.05,word(PAYE,'done')+.14]
