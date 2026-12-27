import math,json,numpy as np,soundfile as sf
from scipy.signal import butter,sosfilt,resample_poly,fftconvolve
SR=48000; TL=json.load(open('tl.json')); T=TL['total']; N=int(T*SR); r=np.random.default_rng(2); t=np.arange(N)/SR
v,_=sf.read('voice.wav'); v=resample_poly(v,2,1)[:N]; v=np.pad(v,(0,N-len(v)))
bp=lambda x,a,b:sosfilt(butter(2,[a,b],'bandpass',fs=SR,output='sos'),x); lp=lambda x,a:sosfilt(butter(2,a,fs=SR,output='sos'),x)
def slow(rate,seed):
    k=np.random.default_rng(seed).random(int(T*rate)+3); return np.interp(t*rate,np.arange(len(k)),k)
st={}
for e in TL['ev']: st.setdefault(e['scene'],e['t'])
from story import MOOD
names=list(st); ends=[st[n] for n in names[1:]]+[T]
def bed(key,fade=.35):                       # per-scene level, smoothed at the cuts
    x=np.zeros(N)
    for n,b in zip(names,ends): x[int(st[n]*SR):int(b*SR)]=MOOD.get(n,{}).get(key,0)
    k=int(fade*SR); c=np.cumsum(np.pad(x,(k,0),'edge')); return (c[k:]-c[:-k])/k
tail=np.interp(t,[0,T-.8,T-.7,T],[1,1,0,0]); out=bed('wind')
mix=np.zeros((N,2))
for c in (0,1):
    w=r.standard_normal(N); mix[:,c]+=(bp(w,180,520)*(.25+.9*slow(.5,5+c))+bp(w,700,1100)*.5*slow(.35,9+c)**2)*.13*out
dr=sum(np.sin(2*np.pi*f*t+p)*a for f,a,p in((55,.5,0),(55.4,.5,1),(82.1,.22,2),(110.6,.14,3),(116.4,.10,4)))
ten=bed('tension')*tail
mix+=(dr*ten*.05)[:,None]
hi=sum(np.sin(2*np.pi*f*t+3*np.sin(t*(.3+i*.1)))for i,f in enumerate((932,988,1397,1480)))   # thin dissonant strings
mix+=(hi*.0055*bed('strings',1.5)*tail)[:,None]
eng=lp(r.standard_normal(N),95)*1.2+np.sin(2*np.pi*(43*t+.4*np.sin(t*2)))*.10+np.sin(2*np.pi*86*t)*.04
mix+=(eng*.55*bed('engine'))[:,None]
def put(x,at,g,pan=0):
    i=int(at*SR); x=x[:N-i]; mix[i:i+len(x),0]+=x*g*(1-pan*.5); mix[i:i+len(x),1]+=x*g*(1+pan*.5)
L=lambda s:np.arange(int(s*SR))/SR
def click(hard):
    q=L(.09); n=r.standard_normal(len(q)); return bp(n,1500,5200)*np.exp(-q*130)*hard+np.sin(2*np.pi*210*q)*np.exp(-q*75)*.5
def far():                                  # low breathy pulse under each distant flash
    q=L(1.5); return (np.sin(2*np.pi*(74*q+6*np.exp(-q*5)))*np.exp(-q*3.4)+.12*np.sin(2*np.pi*587*q)*np.exp(-q*4))
def creak():
    q=L(1.3); f=70+90*np.sin(np.pi*q/1.3)**2+18*np.sin(q*21); ph=np.cumsum(f)/SR; p=(ph%1<.06).astype(float)*(1+.5*r.random(len(q)))
    x=bp(p,380,900)*1.2+bp(p,1300,2100)*.7; return x*np.sin(np.pi*q/1.3)**.7*(.55+.45*np.sin(q*17))
def hit():
    q=L(3); return np.sin(2*np.pi*(38*q-14*np.exp(-q*7)/7*7))*np.exp(-q*1.7)+lp(r.standard_normal(len(q)),260)*np.exp(-q*5)*1.6
for e in TL['ev']:
    if e['kind']=='flash':
        put(click(.9),e['t'],.5 if e['who']=='own' else .20); put(click(.7),e['t']+e['dur'],.38 if e['who']=='own' else .14)
        if e['who']=='far': put(far(),e['t'],.26)
    if e['kind']=='sfx': put(creak() if e['name']=='creak' else hit(),e['t']+(.0),.8 if e['name']=='creak' else .42)
for n,b in zip(names,ends):
    h=MOOD.get(n,{}).get('heart',0); x=st[n]
    while h and x<b-.4:
        for o,g in((0,.4),(.26,.26)): q=L(.3); put(np.sin(2*np.pi*(48*q+2*np.exp(-q*30)))*np.exp(-q*16),x+o,g*.8*h)
        x+=.92
import steps as Z
def boot(p=1.):
    q=L(.3); n=r.standard_normal(len(q)); return np.sin(2*np.pi*(82*p*q+2*(1-np.exp(-q*40))))*np.exp(-q*24)*.8+lp(n,1100)*np.exp(-q*42)*1.3+bp(n,1500,3800)*np.exp(-((q-.03)/.03)**2)*.4
def cane():
    q=L(.16); n=r.standard_normal(len(q)); return np.sin(2*np.pi*640*q)*np.exp(-q*70)*.6+bp(n,900,3000)*np.exp(-q*110)*1.3
def squeak(f0=880):
    q=L(.42); f=f0*(1+.22*np.sin(np.pi*q/.42)); ph=2*np.pi*np.cumsum(f)/SR; return (np.sin(ph)+.5*np.sin(2.02*ph))*np.sin(np.pi*q/.42)**2*(.6+.4*r.random(len(q)))*.4
def puff(s=.42):
    q=L(s); n=r.standard_normal(len(q)); return bp(n,350,1700)*np.exp(-q*10)*np.minimum(1,q*60)*1.5+np.sin(2*np.pi*(140*q-90*q*q))*np.exp(-q*14)*.5
def lift(s=.9):
    q=L(s); return sum(np.sin(2*np.pi*f*(1+.10*q)*q+k)*np.exp(-((q-.35-.06*k)/.18)**2) for k,f in enumerate((1046,1318,1568,2093)))*.25
def wet(): q=L(.3); n=r.standard_normal(len(q)); return lp(n,900)*np.exp(-((q-.05)/.035)**2)*1.6+bp(n,1200,2600)*np.exp(-((q-.13)/.03)**2)*.8
def walk(w,a,b,g,pan0=0,pan1=0):
    P=lambda x:pan0+(pan1-pan0)*(x-a)/(b-a)
    seen=set()
    for te,k,_ in w.plants(a,b):
        if a<=te<min(b,w.stop) and round(te,3) not in seen: seen.add(round(te,3)); put(boot(1+.1*k),te,.26*g,P(te))
    k=math.floor(w.ph(a))-1
    while True:
        x=w.t0+(k-.12)*w.P; k+=1
        if x>min(b,w.stop): break
        if x>=a: put(cane(),x,.17*g,P(x)); put(squeak(840+40*(k%3)),x+.30,.045*g,P(x))
E_=dict(zip(names,ends))
walk(Z.W_WHO,st['who'],E_['who'],.8,.5,.1); walk(Z.W_SIGN,Z.W_SIGN.t0+.1,E_['sign'],.45,.8,.3); walk(Z.W_WALK,st['walk'],E_['walk'],1.1); walk(Z.W_H,st['houses'],E_['houses'],.65,.6,-.3); walk(Z.WIN,st['window'],E_['window'],.5,.7,0)
for i,o in enumerate(Z.LAMP_OFF[:8]): put(puff(),o,.13,-.7 if i%2 else .7)
for i,o in enumerate(Z.HOUSE_OFF[:4]): put(puff(),o,.16,.6-.35*i); put(lift(),o+.05,.05,.5-.3*i)
for b_ in Z.BLINKS: put(wet(),b_-.03,.20)
put(wet(),st['reveal'],.45); put(wet(),st['reveal']+1.45,.22)
put(squeak(620),st['hook']+.25,.07,-.4); put(squeak(700),st['end']+.5,.06,-.4); put(squeak(560),Z.WIN.stop+.25,.05)
put(puff(.6),Z.HITS[2],.5); sw=L(1.0); put(bp(r.standard_normal(len(sw)),300,1700)*(sw/1.0)**3,st['reveal']-1.0,.22)
ir=r.standard_normal((int(1.5*SR),2))*np.exp(-L(1.5)*4.2)[:,None]; ir/=np.sqrt((ir**2).sum(0))
wet=np.stack([fftconvolve(mix[:,c]*.5+v*.35,ir[:,c])[:N] for c in(0,1)],1)
# duck the bed under speech
e=np.sqrt(lp(v**2,4).clip(0)); duck=1-.38*np.clip(e/.05,0,1)
v=v+.25*lp(v,180); full=(mix+wet*.45)*duck[:,None]+v[:,None]*1.15
cut=np.interp(t,[0,T-.85,T-.4,T-.03,T],[1,1,.55,0,0]); full*=cut[:,None]
sf.write('mix_raw.wav',(full/np.abs(full).max()*.9).astype('f4'),SR)
