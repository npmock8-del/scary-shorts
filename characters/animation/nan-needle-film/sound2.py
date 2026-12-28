"""Film mix for Nan Needle: the story-synced effects from audio.py plus a music box, breaths, heartbeat drops and a real scare."""
import re,math,numpy as np
src=open('audio.py').read(); i=src.index("ir=r.standard_normal"); exec(src[:i])
from scipy.signal import sosfiltfilt
hp=lambda x,f:sosfilt(butter(2,f,'high',fs=SR,output='sos'),x,axis=0)
w=Z.word; S_=Z.SAY
def modal(fs,ds,gs,d): q=L(d); return sum(g*np.sin(2*np.pi*f*q+r.uniform(0,6))*np.exp(-q/k) for f,k,g in zip(fs,ds,gs))
def pluck(m,bend=0,d=1.6):
    f=440*2**((m-69)/12)*(1+bend); return modal(np.array([1,2,3.01,5.43,8.2])*f,[.62,.34,.17,.08,.03],[1,.32,.22,.18,.10],d)+.10*hp(rn_(int(d*SR)),3000)*np.exp(-L(d)*260)
box=np.zeros((N,2))
def pb(x,at,g,pan=0):
    i=int(at*SR); x=x[:max(0,N-i)]; box[i:i+len(x),0]+=x*g*(1-pan*.5); box[i:i+len(x),1]+=x*g*(1+pan*.5)
# her lullaby (original): warm in the rocking chair, slows and sours, comes back at the wall
mel=[64,67,71,69,67,64,66,67,71,74,71,67]; tt=st['who']+.05; k=0
while tt<E_['who']+.2: pb(pluck(mel[k%12]),tt,.075,-.3); (k%3==0) and pb(pluck(mel[k%12]-12),tt,.045,-.3); tt+=.36; k+=1
tt=st['wall']+.05; k=0
while tt<Z.REV-.75: s=(tt-st['wall'])/(Z.REV-st['wall']); pb(pluck(mel[k%12],-.02*s),tt,.080,.25); tt+=.36*(1+1.1*s*s); k+=1
for j,m in enumerate((64,67,71,69,67,63)): pb(pluck(m,-.018),w(S_['wall'][2],'all together')+.05+.42*j,.055,.25)
for j,m in enumerate((64,63)): pb(pluck(m,-.02),st['empty']+.2+.7*j,.06,.2)
def breath(s,up=1): x=rn_(int(s*SR)); y=np.sin(np.pi*np.linspace(0,1,len(x))**(.7 if up else 1.5))**1.6; return (bp(x,420,760)*1.2+bp(x,1050,1500)*.8+bp(x,2300,3300)*.45)*y
def thud(g=1): q=L(.9); return np.sin(2*np.pi*np.cumsum(36+58*np.exp(-q*20))/SR)*np.exp(-q*5)*g
def creakhi(s=.8): q=L(s); f=30+75*np.sin(np.pi*q/s); ph=np.cumsum(f*(1+.05*rn_(len(q)).cumsum()/60))/SR; p=(ph%1<.05)*(1+.5*r.random(len(q))); return (bp(p,520,1300)+.7*bp(p,1700,3200))*np.sin(np.pi*q/s)**.7
put(thud(),Z.TUG0,.32); put(breath(.5),st['pull']+.35,.16,-.2); put(breath(.28),Z.PULL+.68,.20,-.2); put(thud(),Z.PULL+.63,.34)
kn=Z.KNOW+.10; put(thud(),kn,.38); put(creakhi(.22),kn-.05,.28,-.2); put(thud(.7),kn+.75,.14)
put(creakhi(1.1),Z.OP if hasattr(Z,'OP') else Z.D1['t']-.62,.30,.2); put(thud(),Z.D1['t']-.10,.26)
for x in (st['door']+.5,st['door']+1.35): put(breath(.55,0),x,.10,-.3)
put(breath(.5,0),E_['door']-.62,.24,.9)
R=Z.REV; put(thud(1.2),R-.06,.46); q=L(1.1); put(sum(np.sin(2*np.pi*f*(1+.004*np.sin(37*q))*q) for f in (1244,1318,1397,1480))*np.exp(-q*4)*np.minimum(1,q*300),R-.06,.022); put(bp(rn_(len(q)),1500,6000)*np.exp(-q*30),R-.06,.17)
for i in range(9): put(creakhi(.3),w(S_['wall'][2],'all together')+.09*i,.14,-.8+.2*i)
for j in range(12): put(zipp(.12),w(S_['empty'][0],'still')-.2+j*.17,.10*(1+j/8),.25)
# the scare
J=Z.YANK; D=T-J; q=L(D); n=len(q); en=np.interp(q,[0,.40,.42,D],[1,1,0,0])
sub=np.sin(2*np.pi*np.cumsum(30+95*np.exp(-q*7))/SR)*np.exp(-q*1.4); crack=hp(rn_(n),300)*np.exp(-q*16); scr=np.zeros((n,2))
for k,f in enumerate((554,587,622,659,698,740,880,932,988,1109)): ph=np.cumsum(f*(1+.06*(1-np.exp(-q*9))+.012*np.sin(2*np.pi*(6+k*.3)*q+k)))/SR; sw=2*(ph%1)-1; scr[:,k%2]+=sw; scr[:,1-k%2]+=.45*sw
scr=sosfilt(butter(2,[500,7000],'bandpass',fs=SR,output='sos'),scr,axis=0)*np.clip(q*90,0,1)[:,None]
fv=np.cumsum(240+380*np.minimum(1,q*9)-60*q+44*np.sin(2*np.pi*33*q))/SR; vo=2*(fv%1)-1+.55*rn_(n); vo=np.tanh((bp(vo,700,1150)*1.3+bp(vo,1400,1900)+bp(vo,2600,3500)*.8)*2.6)*np.clip(q*50,0,1); rip=sum(np.pad(zipp(.09),(int(o*SR),0))[:n] if len(np.pad(zipp(.09),(int(o*SR),0)))>=n else np.pad(np.pad(zipp(.09),(int(o*SR),0)),(0,n-int(o*SR)-len(zipp(.09)))) for o in (.02,.06,.10,.14,.18))
scare=np.tanh((np.stack([sub*1.5+crack*.9+vo*.62+rip*1.2]*2,1)+scr*.16)*1.25)*en[:,None]
# breaths of true quiet: just before the reveal and just before the scare
dip=np.interp(t,[0,R-.42,R-.32,R-.08,R-.07,J-.20,J-.13,J-.005,J,T],[1,1,.05,.05,1,1,.02,.02,1,1])
ir=r.standard_normal((int(1.7*SR),2))*np.exp(-L(1.7)*3.8)[:,None]; ir/=np.sqrt((ir**2).sum(0))
wet=np.stack([fftconvolve(mix[:,c]*.5+box[:,c]*1.5+v*.22,ir[:,c])[:N] for c in(0,1)],1)
e=np.sqrt(lp(v**2,4).clip(0)); duck=1-.60*np.clip(e/.05,0,1); v2=v+.25*lp(v,180)
bed_=(mix+box+wet*.5)*(duck*dip)[:,None]; full=bed_+v2[:,None]*1.2
pre=full[:int(J*SR)]; g=np.abs(pre).max(); full/=g; i=int(J*SR); full[i:]*=np.interp(q,[0,.40,.42,D],[1,.8,0,0])[:len(full)-i,None]; full*=1.55; full=np.where(np.abs(full)>.35,np.sign(full)*(.35+np.tanh((np.abs(full)-.35)/.5)*.5),full); full[i:]*=0; full[i:i+n]+=scare[:len(full)-i]*.62
rms=lambda x,a,b:round(20*math.log10(np.sqrt((x[int(a*SR):int(b*SR)]**2).mean())+1e-9),1)
vv=v2*1.2/g; bb=bed_/g
for e in Z.EV:
    if e['kind']=='say': print(e['text'][:34].ljust(36),'voice',rms(vv,e['t'],e['end']),'bed',rms(bb,e['t'],e['end']))
print('quiet before reveal',rms(full,R-.28,R-.02),'before scare',rms(full,J-.12,J-.01),'scare',rms(full,J,J+.4))
sf.write('mix_raw.wav',(full*.95).astype('f4'),SR)
