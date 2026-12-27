# one clock for picture and sound. His walk: he tips forward, the lantern swings out ahead, then three hurried steps catch him
import json,math
TL=json.load(open('tl.json')); EV=TL['ev']; TOT=TL['total']; st={}; [st.setdefault(e['scene'],e['t']) for e in EV]
SAY={}; [SAY.setdefault(e['scene'],[]).append(e) for e in EV if e['kind']=='say']; HITS=[e['t'] for e in EV if e['kind']=='sfx']
sm=lambda a,b,x:(lambda u:u*u*(3-2*u))(min(1,max(0,(x-a)/(b-a))))
def word(e,w): i=e['text'].lower().index(w); return e['t']+(e['end']-e['t'])*i/len(e['text'])
FR_=(.50,.66,.82); SW=.15
class Walk:
    def __init__(s,t0,P=1.5,D=430,x0=0,stop=1e9): s.t0=t0;s.P=P;s.D=D;s.x0=x0;s.stop=stop
    def ph(s,t): return (min(t,s.stop)-s.t0)/s.P
    def bx(s,t): p=s.ph(t); return s.x0-s.D*(p-.085*math.sin(2*math.pi*(p-.12)))          # rushes, then checks
    def lean(s,t): f=s.ph(t)%1; k=sm(0,.48,f)*(1-sm(.60,.98,f)); return 9+17*k
    def swing(s,t): return 17*math.sin(2*math.pi*(s.ph(t)-.22))                             # lantern leads
    def plants(s,a,b):
        o=[]; k=math.floor(s.ph(a))-2
        while True:
            for j,f in enumerate(FR_):
                te=s.t0+(k+f+SW)*s.P
                if te>b+s.P*2: return o
                o.append((te,(k*3+j)%2,s.bx(te)-30 if te<s.stop else s.bx(s.stop)+(-45 if (k*3+j)%2 else 75)))
            k+=1
    def feet(s,t):
        r=[]
        for w in (0,1):
            q=[p for p in s.plants(t-3*s.P,t+s.P) if p[1]==w]; prev=[p for p in q if p[0]<=t][-1]; nx=next((p for p in q if p[0]>t),prev); u=min(1,max(0,(t-(nx[0]-SW*s.P*1.25))/(SW*s.P*1.25))); e=u*u*(3-2*u)
            r.append((prev[2]+(nx[2]-prev[2])*e,math.sin(math.pi*u) if nx is not prev else 0))
        return r
    def cane(s,t): # cane plants once per cycle, just as he tips
        k=math.floor(s.ph(t)+.12); f=s.ph(t)+.12-k; X=lambda k:s.bx(s.t0+(k-.12)*s.P)-20; u=sm(.72,1,f); return X(k)+(X(k+1)-X(k))*u,math.sin(math.pi*u)
W_WHO=Walk(st['who']-.5,1.45,330,560,stop=SAY['who'][0]['end']+.3); W_SIGN=Walk(SAY['sign'][1]['t']-.4,1.25,215,0); W_WALK=Walk(word(SAY['walk'][0],'he leans')-1.5*3-.05,1.5,430,0); W_H=Walk(st['houses']-.6,1.35,430,0,stop=st['houses']-.6+4.05)
WIN=Walk(st['window']-.1,1.25,400,0,stop=word(SAY['window'][0],'outside'))
E0=SAY['houses'][0]; a_,b_=word(E0,'from every')-.1,E0['end']+.25; HOUSE_OFF=[a_+(b_-a_)*i/4 for i in range(5)]
s0=SAY['sign'][0]; c_=word(s0,'every lamp')-.1; LAMP_OFF=[c_+.17*i for i in range(9)]
HUD_OFF=[st['who'],st['sign'],SAY['sign'][1]['t'],st['walk'],st['houses'],SAY['houses'][1]['t'],HITS[2]]  # seven windows at the top, one left until the end
BLINKS=[1.15,word(SAY['walk'][0],'forward')+.1]
