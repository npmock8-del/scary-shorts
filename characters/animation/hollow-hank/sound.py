"""Hollow Hank: every sound made from scratch and placed on the picture's clock (steps.py)."""
import math,numpy as np,soundfile as sf
from scipy.signal import butter,sosfilt,resample_poly,fftconvolve
import steps as Z
from steps import st,end,SAY,word
SR=48000; T=Z.TOT; N=int(T*SR); r=np.random.default_rng(6); t=np.arange(N)/SR
v,_=sf.read('voice.wav'); v=resample_poly(v,2,1)[:N]; v=np.pad(v,(0,N-len(v)))
F=lambda x,a,k:sosfilt(butter(2,a,k,fs=SR,output='sos'),x,axis=0); bp=lambda x,a,b:F(x,[a,b],'bandpass'); lp=lambda x,a:F(x,a,'low'); hp=lambda x,a:F(x,a,'high')
L=lambda s:np.arange(int(s*SR))/SR; wn=lambda n:r.standard_normal(n)
def slow(rate,seed): k=np.random.default_rng(seed).random(int(T*rate)+3); return np.interp(t*rate,np.arange(len(k)),k)
def lev(d,fade=.12):
    x=np.zeros(N)
    for (a,b),g in d: x[int(a*SR):int(b*SR)]=g
    k=int(fade*SR); c=np.cumsum(np.pad(x,(k,0),'edge')); return (c[k:]-c[:-k])/k
S=lambda n:(st[n],end[n]); mix=np.zeros((N,2))
def put(x,at,g,pan=0.):
    i=int(at*SR)
    if i<0: x=x[-i:]; i=0
    x=x[:max(0,N-i)]; mix[i:i+len(x),0]+=x*g*(1-max(0,pan)*.7); mix[i:i+len(x),1]+=x*g*(1+min(0,pan)*.7)
# ---- places: dry corn in the wind, blizzard, night yard, hallway
corn=lev([(S('hook'),.8),(S('who'),1.),(S('sign'),.8),(S('rule'),.9),(S('walk'),1.1),(S('twist'),.7),(S('pov'),.55),(S('porch'),.45)],.2); bliz=lev([(S('freeze'),1.)],.25); room=lev([(S('end'),1.)]); night=lev([(S('porch'),1.)])
for c in (0,1):
    g=slow(.45,5+c); mix[:,c]+=(hp(wn(N),2600)*(.10+.9*slow(9,60+c)**3)*(.25+.9*g**1.5)*.050+bp(wn(N),500,1500)*g*.040)*corn
    mix[:,c]+=(bp(wn(N),180,520)*(.3+.9*slow(.5,15+c))+bp(wn(N),640,820)*.9*slow(.4,19+c)**2)*.12*bliz+hp(wn(N),4000)*.012*bliz
    mix[:,c]+=(lp(wn(N),260)*.35+bp(wn(N),90,130)*.4)*.09*room+bp(wn(N),160,420)*.05*slow(.5,33+c)*(room+night)
cr=np.sin(2*np.pi*4350*t)*np.clip(np.sin(2*np.pi*31*t),0,1)*(np.sin(2*np.pi*2.1*t)>.1); mix+=(cr*.007*(night+.6*lev([(S('who'),1.),(S('sign'),1.)])))[:,None]
ten=lev([(S('hook'),.9),(S('who'),.7),(S('sign'),.5),(S('freeze'),.8),(S('rule'),.8),(S('walk'),.8),(S('porch'),.95),(S('twist'),1.1),(S('pov'),1.15),((st['end'],Z.J),1.2)],.5)
dr=sum(np.sin(2*np.pi*f*t+p)*a for f,a,p in((46.2,.5,0),(46.6,.5,1),(69.3,.22,2),(92.5,.14,3),(98.,.10,4))); mix+=(dr*ten*.05)[:,None]
gl=lev([((Z.GRAB,st['twist']),.5),(S('twist'),.7),(S('pov'),1.1),((Z.TURN,Z.J),1.4)],1.0); hi=sum(np.sin(2*np.pi*f*t+3*np.sin(t*(.3+i*.1))) for i,f in enumerate((831,880,1245,1319))); mix+=(hi*.0050*gl)[:,None]
# ---- small sounds
def modal(fs,ds,gs,d): q=L(d); return sum(g*np.sin(2*np.pi*f*q+r.uniform(0,6))*np.exp(-q/k) for f,k,g in zip(fs,ds,gs))
def thud(f0=36,f1=58,d=.9): q=L(d); return np.sin(2*np.pi*np.cumsum(f0+f1*np.exp(-q*20))/SR)*np.exp(-q*5)
def straw(s=.4,k=26,bright=1.): # lots of tiny dry snaps
    x=np.zeros(int(s*SR)+3000)
    for i in range(k): o=int(r.random()*s*SR); d=r.uniform(.003,.014); q=L(d); b=hp(wn(len(q)),r.uniform(1800,5200)*bright)*np.exp(-q/d*4)*r.uniform(.2,1); x[o:o+len(b)]+=b
    q=np.arange(len(x))/SR; return x+bp(wn(len(x)),1500,5500)*np.sin(np.pi*np.minimum(1,q/s))**1.5*.18
def twig(h=1.): q=L(.12); return modal(np.array([820,1490,2350,3600])*h*r.uniform(.9,1.1),[.018,.012,.008,.005],[1,.7,.5,.3],.12)+hp(wn(len(q)),2000)*np.exp(-q*260)*.8
def creak(s=1.,f0=58,f1=70): q=L(s); f=f0+f1*np.sin(np.pi*q/s)**2+8*np.sin(q*21); ph=np.cumsum(f)/SR; p=(ph%1<.06)*(1+.5*r.random(len(q))); return (bp(p,420,1100)*1.2+bp(p,1500,2600)*.6)*np.sin(np.pi*q/s)**.7
def boot(w=1.): q=L(.5); return np.sin(2*np.pi*np.cumsum(50+60*np.exp(-q*30))/SR)*np.exp(-q*13)+bp(wn(len(q)),200,900)*np.exp(-q*34)*.8+hp(wn(len(q)),2500)*np.exp(-q*26)*.12*w
def knee(): q=L(.16); return creak(.16,95,60)*1.4+np.pad(twig(.7),(0,len(q)))[:len(q)]*.9
def whoosh(s): q=L(s); return bp(wn(len(q)),300,1900)*(q/s)**3
def cloth(s=.4): q=L(s); return bp(wn(len(q)),500,3200)*np.sin(np.pi*q/s)**1.5*(.6+.4*np.sin(q*55))
def caw(f=520,s=.34): q=L(s); fr=f*(1+.25*np.sin(np.pi*q/s))*(1+.03*np.sin(2*np.pi*70*q)); ph=np.cumsum(fr)/SR; x=2*(ph%1)-1+.5*wn(len(q))*.6; return np.tanh((bp(x,900,1500)*1.5+bp(x,2000,3000))*2)*np.sin(np.pi*q/s)**.5*.5
def flap(n=6):
    x=np.zeros(int((n*.085+.3)*SR))
    for i in range(n): q=L(.07); b=bp(wn(len(q)),250,1500)*np.sin(np.pi*q/.07)**1.5*(1-.1*i); o=int(i*.085*SR); x[o:o+len(b)]+=b
    return x
def breath(s,out=0): q=L(s); y=np.sin(np.pi*(q/s)**(.7 if out else 1.3))**1.4; return (bp(wn(len(q)),420,900)*1.1+bp(wn(len(q)),1300,2100)*.6)*y
def bell(f): q=L(1.6); return sum(a*np.sin(2*np.pi*f*m*q)*np.exp(-q*d) for m,a,d in((1,1,2.5),(2.76,.5,4),(5.4,.25,7)))*np.minimum(1,q*300)
def heart(at,g):
    for o,k in((0,1.),(.26,.65)): q=L(.3); put(np.sin(2*np.pi*(48*q+2*np.exp(-q*30)))*np.exp(-q*16),at+o,g*k)
# ---- hook: he turns to you, then the empty sleeve moves
put(creak(.55,70,80),.02,.17,-.1); put(straw(.45,40),Z.LOOK-.03,.26,-.1); put(creak(.32,90,110),Z.LOOK-.02,.24); put(thud(),Z.LOOK+.05,.30); put(whoosh(.7),1.75,.06,.3)
put(cloth(.35),Z.TWITCH,.24,.4); put(straw(.3,18),Z.TWITCH+.05,.17,.4); put(thud(40,40,.6),Z.TWITCH,.22)
put(caw(),st['hook']+1.95,.05,-.7)
# ---- who, sign
put(caw(560),st['who']+.05,.07,.4); put(creak(1.2,44,50),st['who']+1.2,.12,-.2); put(straw(1.2,40),st['who']+2.0,.12,.1); put(creak(1.,50,40),st['sign']+.3,.10,.3)
put(bell(392),st['sign']+2.6,.018,-.5); q=L(.12); put(twig(.5),Z.FLIP-.1,.20,.3); put(thud(),Z.FLIP+.12,.36); put(creak(.4,80,90),Z.FLIP+.6,.12)
# ---- the freeze: wind, ice, a hand opening
put(creak(1.4,40,44),st['freeze']+.7,.13,-.3); put(creak(1.0,60,50),st['freeze']+2.1,.09,.4)
for i in range(6): put(twig(1.+.12*i),Z.CURL+.02+.15*i,.17,-.2)
put(straw(1.1,60),Z.CURL,.17,-.2); put(thud(30,50,1.3),Z.WAKE+.05,.45); put(bell(233),Z.WAKE+.05,.05)
# ---- climbing down
put(creak(1.0,60,70),Z.DOWN-1.0,.16,-.1); put(straw(.8,40),Z.DOWN-.8,.17); put(boot(),Z.DOWN-.04,.50); put(thud(),Z.DOWN-.04,.30); put(cloth(.5),Z.CUT_R+.55,.10,.4); put(straw(.5,22),Z.CUT_R+.75,.10,.3)
put(caw(600),Z.CAW-.10,.15,.3); put(caw(560,.28),Z.CAW+.30,.12,.5); put(flap(8),Z.CAW+.06,.26,.4)
# ---- the walk: boot, then the knee folding the wrong way
for w,a,b in ((Z.W_A,st['walk'],Z.CUT_W),(Z.W_B,Z.CUT_W,end['walk'])):
    for k in w.lands(a,b): put(boot(),k,.36,-.1); put(knee(),k+.10,.26,.1); put(straw(.35,22),k+.12,.14,.2)
# ---- the porch
for k in np.arange(st['porch']+.25,Z.GRAB-.4,.8): put(boot(.3),k,.13,-.3); put(knee(),k+.1,.09,-.3)
put(bell(294),st['porch']+.1,.018,.6); put(creak(.6,70,70),Z.GRAB-.5,.12,-.2); put(twig(.8),Z.GRAB,.22,.2); put(twig(1.),Z.GRAB+.07,.2,.2); put(cloth(.5),Z.PULL,.30,.1); put(whoosh(.45),Z.PULL+.05,.14); put(thud(),Z.PULL+.05,.26)
# ---- the second post
put(thud(28,50,1.4),st['twist']+.02,.36)
for i in range(7): put(twig(.9+.1*i),Z.FING+.02+.09*i,.15,-.4+.1*i)
put(straw(.7,46),Z.FING,.17,-.3); put(cloth(.4),Z.LIFT-.03,.22); put(creak(.4,80,100),Z.LIFT,.22); put(thud(34,70,1.2),Z.LIFT+.04,.42)
# ---- in your jacket
P=SAY['pov'][0]['t']
for i in (0,1): put(breath(.8,i),st['pov']+.05+.95*i,.11); put(breath(.6,i),Z.FACE+.35+.75*i,.11)
for x in (P+.55,P+1.05): put(twig(),x,.22,-.3); put(twig(1.2),x+.05,.18,-.3); put(straw(.25,16),x,.15,-.3)
for x in np.arange(st['pov']+.1,st['end']-.2,.72): heart(x,.26)
put(whoosh(.55),Z.PAN,.13); put(thud(30,90,1.4),Z.FACE,.55); put(sum(np.sin(2*np.pi*f*L(1.4)) for f in (1109,1175,1245))*np.exp(-L(1.4)*3)*np.minimum(1,L(1.4)*200),Z.FACE,.022); put(straw(.6,40),Z.LEAN-.1,.20); put(creak(.7,60,70),Z.LEAN,.14)
# ---- the end: his head turns all the way round
put(creak(1.6,36,30),st['end']+.15,.10,-.5)
for x in np.arange(st['end']+.2,Z.J-.35,.76): heart(x,.18)
for i in range(7): put(twig(.55+.06*i),Z.TURN+.05+.10*i,.24)
put(creak(.75,64,90),Z.TURN,.22); put(straw(.8,40),Z.TURN,.17)
for k in Z.W_E.lands(Z.W_E.t0,Z.J-.3): put(boot(.2),k,.34); put(knee(),k+.08,.24)
# ---- the scare
J=Z.J; D=T-J; q=L(D); n=len(q); en=np.interp(q,[0,.60,.65,D],[1,1,0,0]); sub=np.sin(2*np.pi*np.cumsum(30+95*np.exp(-q*7))/SR)*np.exp(-q*1.4); smash=np.pad(straw(.4,160),(0,n))[:n]*1.6+np.pad(boot(),(0,n))[:n]*1.2; scr=np.zeros((n,2))
for k,f in enumerate((554,587,622,659,698,740,880,932,988,1109)): ph=np.cumsum(f*(1+.06*(1-np.exp(-q*9))+.012*np.sin(2*np.pi*(6+k*.3)*q+k)))/SR; sw=2*(ph%1)-1; scr[:,k%2]+=sw; scr[:,1-k%2]+=.45*sw
scr=bp(scr,500,7000)*np.clip(q*90,0,1)[:,None]; fv=np.cumsum(150+240*np.minimum(1,q*9)-50*q+34*np.sin(2*np.pi*27*q))/SR; vo=2*(fv%1)-1+.9*wn(n); vo=np.tanh((bp(vo,600,1000)*1.4+bp(vo,1300,1800)+bp(vo,2500,3400)*.8)*2.6)*np.clip(q*50,0,1); vo=vo*(.7+.3*np.sin(2*np.pi*24*q))
scare=np.tanh((np.stack([sub*1.5+smash+vo*.6]*2,1)+scr*.15)*1.25)*en[:,None]
FC=Z.FACE; dip=np.interp(t,[0,FC-.34,FC-.28,FC-.04,FC,J-.26,J-.18,J-.005,J,T],[1,1,.25,.25,1,1,.03,.03,1,1])
ir=wn((int(1.4*SR),2))*np.exp(-L(1.4)*4.6)[:,None]; ir/=np.sqrt((ir**2).sum(0)); wet=np.stack([fftconvolve(mix[:,c]*.4+v*.13,ir[:,c])[:N] for c in(0,1)],1)
e=np.sqrt(lp(v**2,4).clip(0)); duck=1-.55*np.clip(e/.05,0,1); v2=v+.25*lp(v,180); bed=(mix+wet*.5)*(duck*dip)[:,None]; full=bed+v2[:,None]*1.2
i=int(J*SR); g=np.abs(full[:i]).max(); full/=g; full*=1.55; full=np.where(np.abs(full)>.35,np.sign(full)*(.35+np.tanh((np.abs(full)-.35)/.5)*.5),full); full[i:]=0; full[i:i+n]+=scare[:len(full)-i]*.62
rms=lambda x,a,b:round(20*math.log10(np.sqrt((x[int(a*SR):int(b*SR)]**2).mean())+1e-9),1)
for e in Z.EV:
    if e['kind']=='say': print(e['text'][:34].ljust(36),'voice',rms(v2*1.2*1.55/g,e['t'],e['end']),'bed',rms(bed*1.55/g,e['t'],e['end']))
print('scare',rms(full,J,J+.4)); sf.write('mix_raw.wav',(full*.95).astype('f4'),SR)
