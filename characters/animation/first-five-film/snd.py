"""New sound for the town, the portraits, the five reveals and the ending. Every sound is made from scratch."""
import math,sys,json,numpy as np,soundfile as sf
sys.path.insert(0,'trio')
from scipy.signal import butter,sosfilt,resample_poly,fftconvolve
import os; os.chdir('trio'); import direct as D; os.chdir('..')
SR=48000; r=np.random.default_rng(11)
F=lambda x,a,k:sosfilt(butter(2,a,k,fs=SR,output='sos'),x,axis=0); bp=lambda x,a,b:F(x,[a,b],'bandpass'); lp=lambda x,a:F(x,a,'low'); hp=lambda x,a:F(x,a,'high')
Lq=lambda s:np.arange(int(s*SR))/SR; wn=lambda n:r.standard_normal(n); cum=lambda f:2*np.pi*np.cumsum(f)/SR
def modal(fs,ds,gs,d): q=Lq(d); return sum(g*np.sin(2*np.pi*f*q+r.uniform(0,6))*np.exp(-q/k) for f,k,g in zip(fs,ds,gs))
def thud(f0=36,f1=58,d=.9): q=Lq(d); return np.sin(cum(f0+f1*np.exp(-q*20)))*np.exp(-q*5)
def boom(): q=Lq(2.6); return np.tanh((np.sin(cum(30+80*np.exp(-q*9)))*np.exp(-q*1.9)*1.6+lp(wn(len(q)),300)*np.exp(-q*14)*1.2))
def crack(n=10,s=.5):
    x=np.zeros(int(s*SR)+4000)
    for i in range(n): o=int((r.random()**1.4)*s*SR); c=modal(np.array([2300,3900,5600,7400])*r.uniform(.6,1.25),[.03,.022,.015,.01],[1,.8,.6,.5],.08)*r.uniform(.3,1); c+=hp(wn(len(c)),3000)*np.exp(-Lq(.08)*200)*.8; x[o:o+len(c)]+=c[:len(x)-o]
    return x
def zing(): q=Lq(1.3); return np.sin(cum(420+2600*np.exp(-q*7)))*np.exp(-q*4.5)*np.minimum(1,q*400)*.6
def groan(s=2.4): q=Lq(s); f=58+26*np.sin(np.pi*q/s)+3*np.sin(q*9); p=cum(f); return (np.sin(p)+.6*np.sin(2.01*p)+.45*np.sin(3.02*p+np.sin(q*5))+.25*np.sin(5.03*p))*np.sin(np.pi*q/s)**1.2*.5
def creak(s=1.,f0=58,f1=70): q=Lq(s); f=f0+f1*np.sin(np.pi*q/s)**2+8*np.sin(q*21); ph=np.cumsum(f)/SR; p=(ph%1<.06)*(1+.5*r.random(len(q))); return (bp(p,420,1100)*1.2+bp(p,1500,2600)*.6)*np.sin(np.pi*q/s)**.7
def whoosh(s,a=300,b=1900): q=Lq(s); return bp(wn(len(q)),a,b)*(q/s)**3
def crunch(): q=Lq(.28); return bp(wn(len(q)),700,3800)*np.exp(-q*16)*(.6+.4*np.sin(q*330))*np.minimum(1,q*120)+np.sin(cum(70+40*np.exp(-q*30)))*np.exp(-q*22)*.7
def bell(f=196,d=5.): return modal(np.array([.5,1,1.19,1.5,2,2.51,3.01,4.1])*f,[2.6,2.0,1.4,1.1,.9,.6,.4,.25],[.5,1,.55,.35,.45,.25,.18,.1],d)
def click(): q=Lq(.09); return modal([1450,2900,4700],[.012,.008,.005],[1,.7,.5],.09)+hp(wn(len(q)),3000)*np.exp(-q*400)*.5
def metal(): return modal([310,742,1180,1910,2870,4100],[.7,.5,.35,.22,.14,.08],[.6,.6,.5,.4,.3,.2],1.6)
def pluck(f,d=1.6): return modal(np.array([1,2.756,5.404,8.93])*f,[.55,.24,.10,.05],[1,.42,.20,.10],d)  # music box tooth
def strings(s,fs=(554,587,622,659,698,740,932,988),bend=.05): 
    q=Lq(s); x=np.zeros((len(q),2))
    for k,f in enumerate(fs): p=np.cumsum(f*(1+bend*(1-np.exp(-q*9))+.011*np.sin(2*np.pi*(6+k*.3)*q+k)))/SR; w=2*(p%1)-1; x[:,k%2]+=w; x[:,1-k%2]+=.45*w
    return bp(x,500,6500)*(np.clip(q*90,0,1)*np.exp(-q*1.7))[:,None]*.13
def braam(s=2.6,f=49): q=Lq(s); x=sum(2*((np.cumsum(f*m*(1+.003*np.sin(q*5+m)))/SR)%1)-1 for m in (1,1.005,2,3.01)); return lp(np.tanh(x*.8),900)*np.minimum(1,q*30)*np.exp(-q*1.3)
def breath(s=1.4,o=0): q=Lq(s); return (bp(wn(len(q)),420,900)+.5*bp(wn(len(q)),1300,2100))*np.sin(np.pi*(q/s)**(.7 if o else 1.3))**1.4
def knock(): q=Lq(.5); return modal(np.array([510,940,1500,2200]),[.06,.045,.03,.02],[1,.7,.45,.3],.5)*.6+np.sin(cum(110+90*np.exp(-q*50)))*np.exp(-q*24)
class Mix:
    def __init__(s,T,vo=None):
        s.T=T; s.N=int(round(T*SR)); s.t=np.arange(s.N)/SR; s.m=np.zeros((s.N,2)); s.v=np.zeros(s.N)
        if vo: v,_=sf.read(vo); v=resample_poly(v,2,1)[:s.N]; s.v[:len(v)]=v
    def put(s,x,at,g,pan=0.):
        i=int(at*SR)
        if i<0: x=x[-i:]; i=0
        n=min(len(x),s.N-i)
        if n<=0: return
        x=x[:n]; x=np.stack([x*(1-max(0,pan)*.7),x*(1+min(0,pan)*.7)],1) if x.ndim==1 else x; s.m[i:i+n]+=x*g
    def env(s,pts): a,b=zip(*pts); return np.interp(s.t,a,b)
    def slow(s,rate,seed): k=np.random.default_rng(seed).random(int(s.T*rate)+3); return np.interp(s.t*rate,np.arange(len(k)),k)
    def wind(s,e,k=1.):
        for c in (0,1): w=wn(s.N); s.m[:,c]+=(bp(w,180,520)*(.25+.9*s.slow(.5,5+c))+bp(w,700,1300)*.55*s.slow(.35,9+c)**2)*.115*e*k
    def room(s,e): 
        for c in (0,1): s.m[:,c]+=(lp(wn(s.N),240)*.35+bp(wn(s.N),90,130)*.4)*.085*e
        x=.2
        while x<s.T: s.put(hp(wn(300),1800)*np.exp(-np.arange(300)/50),x,float(np.interp(x,s.t[::480],(e*np.ones(s.N))[::480]))*r.uniform(.02,.07),r.uniform(-.7,-.1)); x+=r.exponential(.16)
    def drone(s,e,f=(49,49.35,73.4,98.6,103.8)): s.m+=(sum(np.sin(2*np.pi*q*s.t+i)*a for i,(q,a) in enumerate(zip(f,(.5,.5,.22,.14,.10))))*e*.055)[:,None]
    def pad(s,e,ch=((110,130.8,164.8,220),(98,123.5,146.8,196)),per=5.):  # slow choir-like pad
        for i,c in enumerate(ch*int(s.T/per/len(ch)+1)):
            q=Lq(per+2.5); en=np.sin(np.pi*np.minimum(1,q/(per+2.5)))**.8
            x=sum(np.sin(2*np.pi*f*m*q*(1+.0012*np.sin(q*4.5+m+f))+f)*a for f in c for m,a in ((1,1),(2,.35),(3,.12)))*en; o=int(i*per*SR)
            if o>=s.N: break
            n=min(len(x),s.N-o); s.m[o:o+n]+=(x[:n]*e[o:o+n]*.011)[:,None]
    def heart(s,at,g):
        for o,k in ((0,1.),(.26,.65)): q=Lq(.3); s.put(np.sin(2*np.pi*(48*q+2*np.exp(-q*30)))*np.exp(-q*16),at+o,g*k)
    def out(s,name,dips=(),wet=.5,vg=1.2,lvl=.62):
        ir=wn((int(1.8*SR),2))*np.exp(-Lq(1.8)*3.6)[:,None]; ir/=np.sqrt((ir**2).sum(0)); w=np.stack([fftconvolve(s.m[:,c]*.5+s.v*.18,ir[:,c])[:s.N] for c in (0,1)],1)
        e=np.sqrt(lp(s.v**2,4).clip(0)); duck=1-.55*np.clip(e/.05,0,1); dip=np.ones(s.N)
        for a,b in dips: dip*=np.interp(s.t,[0,a-.08,a,b-.01,b,s.T],[1,1,.04,.04,1,1])
        v=s.v+.25*lp(s.v,180); x=(s.m+w*wet)*(duck*dip)[:,None]+v[:,None]*vg; x=np.where(np.abs(x)>.5,np.sign(x)*(.5+np.tanh((np.abs(x)-.5)/.5)*.45),x); f=int(.03*SR); x[:f]*=np.linspace(0,1,f)[:,None]; sf.write(f'snd/{name}.wav',(x*lvl).astype('f4'),SR); print(name,round(s.T,2),round(float(np.abs(x).max()),2))
def town():
    m=Mix(D.TD,'../comp/vo_town.wav'); t=m.t; V,V2,Fz,F2,Dk,D2,S1,S2,S3=D.T_V,D.T_V2,D.T_F,D.T_F2,D.T_D,D.T_D2,D.T_S,D.T_S2,D.T_S3
    m.wind(m.env([(0,.6),(3.3,.7),(V,.55),(Fz,.6),(F2,1.1),(Dk-.3,2.),(Dk,.8),(S1,.9),(m.T,1.2)])); m.drone(m.env([(0,1.3),(3.3,1.),(4,.25),(Fz-1,.25),(Fz+2,1.),(Dk,1.5),(D2,.7),(S1,.9),(S3,1.6),(m.T,1.8)])); m.pad(m.env([(0,0),(3.5,.2),(V,1.),(Fz-.5,1.),(Fz+1.,0),(Dk,0),(D2,.9),(S1+3,.5),(S2,0),(m.T,0)]))
    for i in range(5): m.put(boom()[:int(.9*SR)]*np.linspace(1,0,int(.9*SR)),i*.62,.34); m.put(zing(),i*.62+.01,.05,(-1)**i*.6); m.put(whoosh(.25),i*.62-.25,.08)
    m.put(whoosh(.9),2.3,.14)
    for i,x in enumerate((D.T_L+.3,V-.2,V+4.6)): m.put(bell(174),x,.050,.5)
    mel=[(0,440),(.8,523.3),(1.6,659.3),(2.8,587.3),(3.6,523.3),(4.4,493.9),(5.6,440)]
    for x,f in mel: m.put(pluck(f),V+1.2+x,.055,-.3); m.put(pluck(f),V2+2.2+x*.95,.05,.3) if V2+2.2+x*.95<Fz-.4 else 0
    x=Fz+1.2
    while x<F2+.4: m.put(crack(int(r.integers(4,16)),.4),x,r.uniform(.06,.16),r.uniform(-.9,.9)); x+=r.uniform(.18,.5)
    for x in (Fz+1.4,Fz+3.2): m.put(groan(2.6),x,.22); m.put(thud(),x,.4)
    k=lambda q:F2+(Dk-F2)*q
    for i in range(5):
        for a in (.13,.20): m.put(click(),k(a+.17*i),.10,(-.7 if a>.15 else .7)); m.put(whoosh(.18)[::-1],k(a+.17*i),.05)
    for j in range(1,14): m.put(crunch(),k(j/14),.10+.022*j,(-.2)**(j%2))
    m.put(whoosh(1.6,200,1400),Dk-1.6,.35); m.put(thud(),Dk,.5)
    for x in np.arange(Dk+.6,S1,.7): m.put(crack(3,.3),x+r.uniform(0,.3),.035,r.uniform(-.9,.9))
    m.put(bell(130.8,6),D2+.1,.075); m.put(creak(1.4),S1+1.,.08,.4); e=D.word(D.TV[7],'nobody left'); m.put(thud(),e,.4); m.put(zing(),e,.05); m.put(metal(),e,.03)
    W=D.Tip(S2-.4,1.35,.85)
    for x in W_steps(W,S2,S3): m.put(crunch(),x,.12)
    for x in np.arange(S2+.3,S3,.68): m.put(creak(.35,120,60),x,.05,.4)
    m.put(whoosh(.5),S3-.5,.16); m.put(boom(),S3,.55); m.put(braam(),S3,.16); return m.out('town')
def W_steps(W,a,b): return [x for k in range(-2,9) for f in W.FR for x in [W.t0+(k+f+W.SW)*W.P] if a<x<b and x<W.stop+.2]
KEYS=[[0,4,7,4,5,9,7],[0,2,4,7,4,2,0],[7,5,4,0,4,5,2],[0,4,2,5,4,7,4],[0,-3,0,4,2,0,-5]]
def portrait(n):
    D_=D.VO[f'p{n}']['frames']/30; ev=D.VO[f'p{n}']['ev']; fz=ev[-1]['t']+.15; m=Mix(D_,f'../comp/vo_p{n}.wav'); f=lambda t:sum(1 for _ in ()) ; w=m.env([(0,1),(fz,1),(D_,0)]); m.room(m.env([(0,.9),(fz+.5,.9),(D_-.6,.1),(D_,.1)])); m.wind(m.env([(0,.05),(fz,.05),(D_,1.5)])); m.drone(m.env([(0,.15),(fz,.3),(D_-.05,1.6),(D_,1.6)]))
    x=.5; i=0; base=392*2**((n-1)*-.04)
    while x<D_-.5: # the music box runs down as the frost comes
        s=max(0,(x-fz)/(D_-fz)); st=KEYS[n-1][i%7]+(12 if i%14>9 else 0); m.put(pluck(base*2**(st/12)*(1-.07*s)),x,.060*(1-.3*s),.25*math.sin(i)); m.put(pluck(base/2*2**((0,0,-3,-3,-5,-5,-5)[i%7]/12)*(1-.07*s)),x,.03) if i%2==0 else 0; x+=(.52 if i%7!=6 else 1.04)*(1+2.2*s*s); i+=1
    x=fz+.1
    while x<D_-.05: s=(x-fz)/(D_-fz); m.put(crack(int(3+16*s),.35),x,.04+.12*s,r.uniform(-.9,.9)); x+=.30-.18*s
    m.put(whoosh(1.4,250,2400),D_-1.45,.30); return m.out(f'p{n}')
H=3.1
def reveal(n):
    m=Mix(D.RD); t=m.t; out=n in (1,3); 
    if out: m.wind(m.env([(0,1.6),(H-.4,1.9),(H,1.4),(5.5,1.)]))
    else: m.room(np.ones(m.N)*1.2); m.wind(np.ones(m.N)*.25)
    m.drone(m.env([(0,.6),(H-.5,1.7),(H,2.2),(5.5,1.)]))
    for x in np.arange(.2,H-.3,.72): m.heart(x,.16+.05*x)
    m.put(whoosh(1.5,200,1800),H-1.5,.26); m.put(boom(),H,.95); m.put(braam(),H,.34); m.put(strings(2.2),H,.32 if n in (2,4) else .2)
    if n==1:
        for x in (.4,.7,1.0): m.put(click(),x,.32,-.3); m.put(thud(60,50,.4),x,.12)
        m.put(zing(),1.35,.16); q=Lq(1.7); m.put(np.sin(2*np.pi*98*q)*np.sin(2*np.pi*3*q)**2*np.minimum(1,q*3),1.35,.10); m.put(creak(.7,44,40),2.15,.22); m.put(metal(),H,.30); m.put(crack(26,.5),H+.02,.22)
        for x in (3.9,4.2,4.5): m.put(click(),x,.22,.3)
    if n==2:
        m.put(creak(1.8,70,90),.35,.42,.1); m.put(breath(1.1),1.5,.10); m.put(creak(.5,50,40),2.4,.2)
        for i,f in enumerate((784,740,698,622)): m.put(pluck(f*1.0),H+.75+.30*i,.13,.3)
        for x in (4.55,4.75,4.9): m.put(thud(70,60,.25),x,.14)
    if n==3:
        for x in W_steps(D.Tip(-2.,1.3,.85,stop=2.5),0,H): m.put(crunch(),x,.10+.10*x)
        for x in np.arange(.2,5.2,.62): m.put(creak(.35,130,70),x,.05+.03*x,.4)
        m.put(breath(.9),H+.25,.14); q=Lq(.30); m.put(bp(wn(len(q)),260,1500)*np.exp(-q*20)*1.1+np.sin(cum(190-90*q/.3))*np.exp(-q*22)*.7,H+.42*2.4,.5,.4); m.put(zing(),H+.42*2.4,.09)
    if n==4:
        for i,x in enumerate(np.arange(.05,2.2,1.208)): m.put(creak(.55,52,46),x,.30,-.3); m.put(creak(.45,64,40),x+.6,.22,-.2)
        for x in (.6,1.3,2.0): m.put(pluck(1318,.4)*.5+hp(wn(int(.4*SR)),4000)*np.exp(-Lq(.4)*30)*.1,x,.07,.4)
        q=Lq(.8); m.put(np.sin(cum(140+60*q))*np.exp(-q*4)*np.sign(np.sin(2*np.pi*31*q))*.4,2.45,.10)
        for i,x in enumerate((0,.06,.11,.17,.25,.36)): m.put(crack(3,.04),H+x,.42-.04*i); m.put(click(),H+x,.35-.03*i)
        for i,f in enumerate((659,622,587,554)): m.put(pluck(f),H+.9+.34*i,.11,-.3)
    if n==5:
        x=.1
        while x<5.4: q=Lq(.22); f=r.uniform(900,2100); m.put(np.sin(cum(f*(1+.55*q/.05*np.exp(-q*14))))*np.exp(-q*26)*.6,x,r.uniform(.05,.12),r.uniform(-.9,.9)); x+=r.uniform(.2,.5)
        for x in (.45,.85): m.put(knock(),x,.55,.1)
        for x in (1.70,1.78,1.95,2.05,2.2): q=Lq(.12); m.put(np.sign(np.sin(2*np.pi*120*q))*np.exp(-q*22)*.5,x,.14)
        q=Lq(1.7); m.put((bp(wn(len(q)),250,1300)+.5*bp(wn(len(q)),1500,3800))*(q/1.7)**1.3*(1+.3*np.sin(q*40)),1.45,.42); q=Lq(1.6); m.put(bp(wn(len(q)),500,3500)*np.exp(-q*3),H,.35); m.put(metal(),H,.18); m.put(breath(1.2),H+.6,.16); m.put(breath(1.3,1),H+1.6,.16)
    return m.out(f'r{n}',dips=[(H-.13,H)])
def outro():
    m=Mix(D.OD,'../comp/vo_outro.wav'); OF,OY,OA,OS=D.O_F,D.O_Y,D.O_A,D.O_S; m.wind(m.env([(0,.4),(OF,1.1),(OY,1.3),(OA,.4),(OS,.9),(m.T-2,.8),(m.T,0)])); m.drone(m.env([(0,1.2),(OF,.7),(OY,1.),(OY+1.2,1.8),(OA,.9),(OS,.6),(OS+5,1.2),(m.T-1.5,.8),(m.T,0)])); m.pad(m.env([(0,.5),(OF,0),(OS-1,0),(OS+1,.6),(m.T-2,.8),(m.T,0)]))
    for i in range(5): m.put(thud(),.02+.56*i,.42); m.put(click(),.02+.56*i,.15,(-1)**i*.5)
    for x in np.arange(OF+.6,OY+2.5,1.35): m.put(creak(.8,50,40),x,.10,r.choice([-.6,.6]))
    for x in np.arange(OF,OA,.4): q=Lq(.3); m.put(bp(wn(len(q)),1800,5200)*np.sin(np.pi*q/.3)**2,x+r.uniform(0,.2),.035,r.uniform(-.9,.4))
    m.put(crack(6,.2),OY+1.12,.18); m.put(zing(),OY+1.2,.14); m.put(boom(),OY+1.2,.5); m.put(strings(1.6),OY+1.2,.12)
    for i in range(5): m.put(whoosh(.2),OA+.05+.30*i-.2,.10); m.put(thud(),OA+.05+.30*i,.38); m.put(click(),OA+.05+.30*i,.16)
    m.put(creak(.6),OS+4.55,.14,-.4); m.put(knock(),OS+5.2,.35,-.4); m.put(boom(),OS+5.2,.35)
    x=OS+6; i=0
    while x<m.T-1.5: m.put(pluck(392*2**(KEYS[1][i%7]/12)*(1-.004*i)),x,.07,.2); x+=.55+.03*i; i+=1
    return m.out('outro')
if __name__=='__main__':
    for a in sys.argv[1:]: 
        if a=='town': town()
        elif a=='outro': outro()
        elif a[0]=='p': portrait(int(a[1]))
        else: reveal(int(a[1]))
