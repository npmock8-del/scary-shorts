"""Captain Drip: every sound made from scratch and placed on the picture's clock (steps.py)."""
import math,numpy as np,soundfile as sf
from scipy.signal import butter,sosfilt,resample_poly,fftconvolve
import steps as Z
from steps import st,end,SAY,word
SR=48000; T=Z.TOT; N=int(T*SR); r=np.random.default_rng(3); t=np.arange(N)/SR
v,_=sf.read('voice.wav'); v=resample_poly(v,2,1)[:N]; v=np.pad(v,(0,N-len(v)))
F=lambda x,a,k:sosfilt(butter(2,a,k,fs=SR,output='sos'),x,axis=0); bp=lambda x,a,b:F(x,[a,b],'bandpass'); lp=lambda x,a:F(x,a,'low'); hp=lambda x,a:F(x,a,'high')
L=lambda s:np.arange(int(s*SR))/SR; wn=lambda n:r.standard_normal(n)
def slow(rate,seed): k=np.random.default_rng(seed).random(int(T*rate)+3); return np.interp(t*rate,np.arange(len(k)),k)
def lev(d,fade=.12):
    x=np.zeros(N)
    for (a,b),g in d: x[int(a*SR):int(b*SR)]=g
    k=int(fade*SR); c=np.cumsum(np.pad(x,(k,0),'edge')); return (c[k:]-c[:-k])/k
S=lambda n:(st[n],end[n]); IN=(Z.CUT_Y,end['yours']); YA=(st['yours'],Z.CUT_Y); SG1=(st['sign'],Z.CUT_S); SG2=(Z.CUT_S,end['sign'])
mix=np.zeros((N,2))
def put(x,at,g,pan=0.):
    i=int(at*SR); 
    if i<0: x=x[-i:]; i=0
    x=x[:max(0,N-i)]; mix[i:i+len(x),0]+=x*g*(1-max(0,pan)*.7); mix[i:i+len(x),1]+=x*g*(1+min(0,pan)*.7)
# ---- places
wind=lev([(SG1,.9),(SG2,.7),(S('walk'),.8)],.25); water=lev([(S('hook'),.8),(S('who'),1.),(SG2,.5)]); deep=lev([(S('under'),1.),(IN,.9)],.08); room=lev([(S('foot'),1.),(S('over'),1.),(S('glass'),.8),(YA,.6),(S('end'),.9)])
for c in (0,1):
    w=wn(N); mix[:,c]+=(bp(w,180,520)*(.25+.9*slow(.5,5+c))+bp(w,700,1100)*.5*slow(.35,9+c)**2)*.11*wind
    mix[:,c]+=(bp(wn(N),250,900)*(.2+.8*slow(2.2,20+c)**2)+bp(wn(N),900,2400)*.35*slow(3.1,30+c)**3)*.055*water
    mix[:,c]+=(lp(wn(N),140)*.9*(.6+.5*slow(.8,40+c))+bp(wn(N),200,420)*.10*slow(1.5,44+c))*.55*deep
    mix[:,c]+=(lp(wn(N),260)*.35+bp(wn(N),90,130)*.4)*.09*room
ten=lev([(S('hook'),.8),(S('who'),.7),(S('sign'),.45),(S('under'),.9),(S('walk'),.6),(S('foot'),.8),(S('over'),1.),(S('glass'),1.05),(YA,1.2),(IN,.7),((st['end'],Z.J),1.2)],.5)
dr=sum(np.sin(2*np.pi*f*t+p)*a for f,a,p in((49,.5,0),(49.35,.5,1),(73.4,.22,2),(98.6,.14,3),(103.8,.10,4))); mix+=(dr*ten*.05)[:,None]
gl=lev([((st['over'],Z.TURN),.5),((Z.TURN,Z.CUT_Y),1.1),((word(Z.EN,'or tonight'),Z.J),1.4)],1.2); hi=sum(np.sin(2*np.pi*f*t*(1+.0)+3*np.sin(t*(.3+i*.1))) for i,f in enumerate((880,932,1319,1397))); mix+=(hi*.0050*gl)[:,None]
# ---- small sounds
def modal(fs,ds,gs,d): q=L(d); return sum(g*np.sin(2*np.pi*f*q+r.uniform(0,6))*np.exp(-q/k) for f,k,g in zip(fs,ds,gs))
def plink(f=None):
    f=f or r.uniform(900,2100); q=L(.22); return np.sin(2*np.pi*np.cumsum(f*(1+.55*q/.05*np.exp(-q*14)))/SR)*np.exp(-q*26)*.6+hp(wn(len(q)),2500)*np.exp(-q*300)*.15
def thud(f0=36,f1=58,d=.9): q=L(d); return np.sin(2*np.pi*np.cumsum(f0+f1*np.exp(-q*20))/SR)*np.exp(-q*5)
def glass(h=1.,big=0): # knuckles on thick glass
    q=L(.5); m=modal(np.array([610,1130,1790,2610,3700])*(1-.18*big),[.060+.05*big,.045,.030,.020,.012],[1,.75,.5,.32,.2],.5); return (m*.55*h+np.sin(2*np.pi*np.cumsum(120+90*np.exp(-q*50))/SR)*np.exp(-q*24)*(.8+.5*big)+bp(wn(len(q)),1200,5200)*np.exp(-q*190)*.8*h)
def slap(): q=L(.35); return bp(wn(len(q)),300,1800)*np.exp(-q*42)*1.0+glass(.7,1)[:len(q)]*.8
def crackg(n=10,s=.5):
    x=np.zeros(int(s*SR)+4000)
    for i in range(n): o=int((r.random()**1.8)*s*SR); c=modal(np.array([2300,3900,5600,7400])*r.uniform(.8,1.25),[.03,.022,.015,.01],[1,.8,.6,.5],.08)*r.uniform(.3,1); c+=hp(wn(len(c)),3000)*np.exp(-L(.08)*200)*.8; x[o:o+len(c)]+=c[:len(x)-o]
    return x
def icek(): q=L(.5); return np.sin(2*np.pi*np.cumsum(150+120*np.exp(-q*45))/SR)*np.exp(-q*17)+bp(wn(len(q)),400,1500)*np.exp(-q*60)*.7
def zing(): q=L(1.3); f=np.cumsum(420+2600*np.exp(-q*7))/SR; return np.sin(2*np.pi*f)*np.exp(-q*4.5)*np.minimum(1,q*400)*.6
def bubbles(s,k=14):
    x=np.zeros(int(s*SR)+9000)
    for i in range(k): o=int(r.random()*s*SR); d=r.uniform(.03,.09); q=L(d); f=r.uniform(260,900); b=np.sin(2*np.pi*np.cumsum(f*(1+1.2*q/d))/SR)*np.sin(np.pi*q/d)**1.2*r.uniform(.3,1); x[o:o+len(b)]+=b
    return x
def boot(wet=0,iron=1):
    q=L(.6); x=np.sin(2*np.pi*np.cumsum(46+60*np.exp(-q*30))/SR)*np.exp(-q*11)*1.0+bp(wn(len(q)),200,900)*np.exp(-q*40)*.8; x+=modal(np.array([310,742,1180,1910]),[.09,.07,.05,.03],[.5,.4,.3,.15],.6)*.30*iron
    if wet: x+=bp(wn(len(q)),500,2600)*np.sin(np.pi*np.minimum(1,q/.30))**2*np.exp(-q*5)*.55*wet
    return x
def slosh(s=.8): q=L(s); return (bp(wn(len(q)),300,1300)+.5*bp(wn(len(q)),1500,3500)*(.5+.5*np.sin(q*60)))*np.sin(np.pi*q/s)**1.6
def squelch(): q=L(.30); return bp(wn(len(q)),260,1500)*np.exp(-q*20)*1.1+np.sin(2*np.pi*np.cumsum(190-90*q/.3)/SR)*np.exp(-q*22)*.7+bp(wn(len(q)),1400,3800)*np.exp(-((q-.10)/.035)**2)*.6
def creak(s=1.,f0=58,f1=70): q=L(s); f=f0+f1*np.sin(np.pi*q/s)**2+8*np.sin(q*21); ph=np.cumsum(f)/SR; p=(ph%1<.06)*(1+.5*r.random(len(q))); return (bp(p,420,1100)*1.2+bp(p,1500,2600)*.6)*np.sin(np.pi*q/s)**.7
def air(s,out=0): # breath through the hose
    q=L(s); y=np.sin(np.pi*(q/s)**(.7 if out else 1.3))**1.4; x=bp(wn(len(q)),380,760)*1.1+bp(wn(len(q)),1100,1700)*.6; return x*y*(1+.25*np.sin(2*np.pi*27*q)*(1-out))
def groan(s=2.4): q=L(s); f=64+34*np.sin(np.pi*q/s)+3*np.sin(q*9); ph=2*np.pi*np.cumsum(f)/SR; return (np.sin(ph)+.6*np.sin(2.01*ph)+.45*np.sin(3.02*ph+np.sin(q*5))+.25*np.sin(5.03*ph))*np.sin(np.pi*q/s)**1.2*.5
def whoosh(s): q=L(s); return bp(wn(len(q)),300,1900)*(q/s)**3
def heart(at,g): 
    for o,k in((0,1.),(.26,.65)): q=L(.3); put(np.sin(2*np.pi*(48*q+2*np.exp(-q*30)))*np.exp(-q*16),at+o,g*k)
# ---- hook
put(glass(1),.02,.20,.1)
x=.35
while x<end['who']: put(plink(),x,r.uniform(.03,.08),r.uniform(-.9,.9)); x+=r.uniform(.22,.60)
for i,k in enumerate(Z.SLAPS): put(slap(),k,.50+.12*i,.1); put(thud(),k,.34,0)
put(bubbles(1.0,18),Z.SLAP+.02,.10,.2); put(whoosh(.35),Z.SLAP-.35,.10)
# ---- who: wading, hose breath, one lonely sonar ping
q=L(2.2); ping=np.sin(2*np.pi*784*q)*np.exp(-q*2.2)*np.minimum(1,q*200)+.3*np.sin(2*np.pi*788*q)*np.exp(-q*1.6); put(ping,st['who']+.04,.050)
for k in Z.W_WHO.lands(st['who'],end['who']): put(slosh(.7),k-.42,.17,-.2); put(boot(.6,.6),k,.30)
put(air(1.2),st['who']+.9,.10,-.4); put(air(1.3,1),st['who']+2.4,.10,.4); put(creak(.7),st['who']+3.4,.10,.3)
# ---- sign, going down the hole
put(creak(1.1),st['sign']+.5,.14,-.4); put(slosh(1.2),Z.CUT_S+.30,.22); put(bubbles(2.4,46),Z.CUT_S+.9,.10); put(boot(.7,1),Z.CUT_S+.05,.20); put(slosh(.9),end['sign']-.75,.20)
put(slosh(.5),Z.FLIP-.35,.14,.4); put(thud(),Z.FLIP+.12,.34); put(plink(700),Z.FLIP+.12,.12,.4)
# ---- under the ice
put(air(.9),st['under']+.35,.10,.3); put(bubbles(1.6,26),st['under']+1.1,.09,.4)
for k in Z.KN: put(icek(),k,.42,-.3)
put(groan(2.0),Z.CUT_U-.2,.10)
for i,k in enumerate(Z.BK): put(thud(28,64,1.6),k,.62+.06*i); put(icek(),k,.40); put(zing(),k+.03,.09,-.6+.6*i); put(crackg(8,.5),k+.02,.10+.03*i,.5-.5*i)
put(groan(1.7),Z.BK[0]+.1,.18); put(bubbles(1.2,40),Z.BK[0]+.1,.09)
# ---- the walk: lead boots on ice, long float between
for k in Z.W_WALK.lands(st['walk'],end['walk']): put(boot(.12,1.),k,.46 if k<SAY['walk'][1]['t'] else .26,-.15); put(crackg(3,.12),k+.01,.05); put(slosh(.5),k+.45,.035)
put(air(1.3),st['walk']+1.35,.085,.4); x=SAY['walk'][1]['end']+.10; put(bubbles(.7,8),x,.13,-.2)
# ---- wet prints arriving, then him
for i,k in enumerate(Z.STEPS): g=(i+1)/8; put(squelch(),k,.08+.34*g,-.45+.4*g); put(boot(.3,.4),k,.05+.20*g,-.45+.4*g)
x=st['foot']+.2
while x<end['end'] if False else x<Z.J-.5:
    if not(Z.CUT_Y<x<end['yours']): put(plink(),x,r.uniform(.025,.055),r.uniform(-.8,.8))
    x+=r.uniform(.35,.95)
put(thud(),st['over']+.02,.30); put(creak(1.2,44,50),st['over']+.35,.20,.2); put(air(1.4,1),st['over']+.7,.13,-.3); put(slosh(.7),st['over']+1.2,.06)
# ---- knocking on the glass, and the turn
for i,k in enumerate(Z.TAP): put(glass(1.1),k,.40,.15)
H0=Z.TAP[2]+.55; put(thud(),H0,.10)
for x in np.arange(st['over']+.2,Z.TURN-.2,.95): heart(x,.16)
put(creak(.35,90,120),Z.TURN-.03,.30); put(whoosh(.45),Z.TURN-.42,.16); q=L(1.3); put(sum(np.sin(2*np.pi*f*(1+.004*np.sin(37*q))*q) for f in (1175,1245,1318,1397))*np.exp(-q*3.6)*np.minimum(1,q*200),Z.TURN+.12,.022); put(thud(),Z.TURN+.12,.45); put(bubbles(.8,16),Z.TURN+.05,.10)
put(slap()*.6,st['yours']+.50,.34,.3); put(thud(),st['yours']+.02,.22)
# ---- inside: your own fists, muffled and close
for i,k in enumerate(Z.POUND): put(lp(slap(),900)*1.6,k,.27,-.35+.7*(i%2)); put(thud(60,50,.5),k,.20); put(crackg(5,.2),k+.01,.05+.012*i)
put(bubbles(end['yours']-Z.CUT_Y,40),Z.CUT_Y,.10); put(air(.55),Z.CUT_Y+.85,.18); put(air(.5,1),Z.CUT_Y+1.5,.15); 
for x in np.arange(Z.CUT_Y+.1,end['yours']-.2,.52): heart(x,.34)
# ---- the end
for x in np.arange(st['end']+.2,Z.J-.5,.80): heart(x,.18)
put(creak(1.2,44,50),word(Z.EN,'or tonight'),.13,.2); put(air(1.2,1),st['end']+1.3,.07,-.4)
for i,k in enumerate(Z.RAP): put(glass(1.25,.5),k,.62+.05*i,.25); put(crackg(7+4*i,.18),k+.005,.20+.06*i,.25)
# ---- the scare
J=Z.J; D=T-J; q=L(D); n=len(q); en=np.interp(q,[0,.60,.65,D],[1,1,0,0]); sub=np.sin(2*np.pi*np.cumsum(30+95*np.exp(-q*7))/SR)*np.exp(-q*1.4); smash=np.pad(crackg(60,.32),(0,n))[:n]*.9+np.pad(slap(),(0,n))[:n]*1.4; scr=np.zeros((n,2))
for k,f in enumerate((554,587,622,659,698,740,880,932,988,1109)): ph=np.cumsum(f*(1+.06*(1-np.exp(-q*9))+.012*np.sin(2*np.pi*(6+k*.3)*q+k)))/SR; sw=2*(ph%1)-1; scr[:,k%2]+=sw; scr[:,1-k%2]+=.45*sw
scr=bp(scr,500,7000)*np.clip(q*90,0,1)[:,None]; fv=np.cumsum(190+300*np.minimum(1,q*9)-60*q+40*np.sin(2*np.pi*31*q))/SR; vo=2*(fv%1)-1+.55*wn(n); vo=np.tanh((bp(vo,600,1000)*1.4+bp(vo,1300,1800)+bp(vo,2500,3400)*.7)*2.6)*np.clip(q*50,0,1); vo=vo*(.7+.3*np.sin(2*np.pi*24*q))
scare=np.tanh((np.stack([sub*1.5+smash+vo*.6]*2,1)+scr*.15)*1.25)*en[:,None]
# breaths of quiet before the turn and before the scare
TT=Z.TURN; dip=np.interp(t,[0,TT-.55,TT-.45,TT-.10,TT-.06,J-.26,J-.18,J-.005,J,T],[1,1,.12,.12,1,1,.03,.03,1,1])
ir=wn((int(1.6*SR),2))*np.exp(-L(1.6)*4.0)[:,None]; ir/=np.sqrt((ir**2).sum(0)); wet=np.stack([fftconvolve(mix[:,c]*.5+v*.20,ir[:,c])[:N] for c in(0,1)],1)
e=np.sqrt(lp(v**2,4).clip(0)); duck=1-.55*np.clip(e/.05,0,1); v2=v+.25*lp(v,180); bed=(mix+wet*.5)*(duck*dip)[:,None]; full=bed+v2[:,None]*1.2
i=int(J*SR); g=np.abs(full[:i]).max(); full/=g; full*=1.55; full=np.where(np.abs(full)>.35,np.sign(full)*(.35+np.tanh((np.abs(full)-.35)/.5)*.5),full); full[i:]=0; full[i:i+n]+=scare[:len(full)-i]*.62
rms=lambda x,a,b:round(20*math.log10(np.sqrt((x[int(a*SR):int(b*SR)]**2).mean())+1e-9),1)
for e in Z.EV:
    if e['kind']=='say': print(e['text'][:34].ljust(36),'voice',rms(v2*1.2*1.55/g,e['t'],e['end']),'bed',rms(bed*1.55/g,e['t'],e['end']))
print('before turn',rms(full,TT-.4,TT-.12),'before scare',rms(full,J-.16,J-.01),'scare',rms(full,J,J+.4)); sf.write('mix_raw.wav',(full*.95).astype('f4'),SR)
