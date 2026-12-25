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
tail=np.interp(t,[0,T-1.6,T-1.5,T],[1,1,0,0]); out=bed('wind')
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
from steps import MARCH
def stomp():
    q=L(.5); n=r.standard_normal(len(q)); return np.sin(2*np.pi*(52*q+3*(1-np.exp(-q*30))))*np.exp(-q*11)*.9+lp(n,900)*np.exp(-q*16)*1.1+bp(n,1800,5200)*np.exp(-((q-.05)/.05)**2)*.5
def ratch(p=1.):
    q=L(.06); n=r.standard_normal(len(q)); return bp(n,2200*p,4800*p)*np.exp(-q*150)*1.4+np.sin(2*np.pi*1350*p*q)*np.exp(-q*110)*.35
def chime():
    q=L(2.2); return sum(np.sin(2*np.pi*f*q)*np.exp(-q*k) for f,k in ((1318,2.6),(2637*1.004,4),(3951,6)))*.3
for sc,b in zip(names,ends):
    p,o,l=MARCH.get(sc,(1,0,0)); k=0
    if not l: continue
    while True:
        x=st[sc]+(k-o)*p; k+=1
        if x>=b-.1: break
        if x<st[sc]: continue
        if sc=='window' and not(st[sc]+1.6<x<st[sc]+5.2): continue
        if sc=='others' and x<st[sc]+2.4: continue
        if sc=='above' and x>st[sc]+6: continue
        pan=math.sin(k*1.1)*.5 if sc!='march' else 0
        put(stomp(),x,.34*l*(.7+.5*(x-st[sc])/(b-st[sc]) if sc=='march' else 1),pan)
        for j in (1,2): put(ratch(.9+.1*j),x+p*j/3,.10*l,pan)
e0=[e for e in TL['ev'] if e['scene']=='shop' and e['kind']=='say']
x=st['shop']+.55
while x<e0[0]['end']-1.6:
    for j in range(4): put(ratch(.8+.05*j),x+j*.045,.20)
    x+=.55
for j in range(9): put(ratch(.75),e0[2]['t']+.7+j*.16,.13)
w0=st['window']
for j in range(14): put(ratch(.8+.02*(j%3)),w0+.4+j*.16,.12,-.6)
for i_,f_ in enumerate((0,.32,.64,1.1)): put(chime()*[1,.84,.94,.7][i_],st['others']+4.4+f_*.9,.05)
ir=r.standard_normal((int(1.5*SR),2))*np.exp(-L(1.5)*4.2)[:,None]; ir/=np.sqrt((ir**2).sum(0))
wet=np.stack([fftconvolve(mix[:,c]*.5+v*.35,ir[:,c])[:N] for c in(0,1)],1)
# duck the bed under speech
e=np.sqrt(lp(v**2,4).clip(0)); duck=1-.38*np.clip(e/.05,0,1)
v=v+.25*lp(v,180); full=(mix+wet*.45)*duck[:,None]+v[:,None]*1.15
cut=np.interp(t,[0,T-1.55,T-1.2,T-.05,T],[1,1,.5,0,0]); full*=cut[:,None]
sf.write('mix_raw.wav',(full/np.abs(full).max()*.9).astype('f4'),SR)
