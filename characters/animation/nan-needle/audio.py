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
rn_=lambda n:r.standard_normal(n)
def boot(p=1.): q=L(.22); return np.sin(2*np.pi*(90*p*q+2*(1-np.exp(-q*40))))*np.exp(-q*30)*.7+lp(rn_(len(q)),1300)*np.exp(-q*48)*1.2
def twang(f=150,s=1.1,bend=.25): # a taut thread being plucked
    q=L(s); ph=2*np.pi*np.cumsum(f*(1+bend*np.exp(-q*9)))/SR; return sum(np.sin(k*ph*(1+.0006*k*k))*np.exp(-q*(3.2+1.7*k))/k**.8 for k in range(1,9))*np.minimum(1,q*900)*.5
def zipp(s=.55): q=L(s); return bp(rn_(len(q)),900,3600)*np.sin(np.pi*q/s)**1.5*(.55+.45*np.sign(np.sin(2*np.pi*np.cumsum(46+70*q/s)/SR)))*.8
def ting(f=3100): q=L(.9); return (np.sin(2*np.pi*f*q)+.6*np.sin(2*np.pi*f*1.47*q)+.3*np.sin(2*np.pi*f*2.09*q))*np.exp(-q*8)*.4
def slide(s): q=L(s); return (bp(rn_(len(q)),240,900)+.35*bp(rn_(len(q)),1500,3200))*np.sin(np.pi*q/s)**1.3
def rock(): q=L(.55); f=95+45*np.sin(np.pi*q/.55); ph=np.cumsum(f)/SR; p=(ph%1<.07)*(1+.5*r.random(len(q))); return (bp(p,350,900)+.6*bp(p,1300,2200))*np.sin(np.pi*q/.55)**.8
def knock(): q=L(.25); return np.sin(2*np.pi*170*q)*np.exp(-q*34)+bp(rn_(len(q)),700,2400)*np.exp(-q*80)*.7
def whoosh(s): q=L(s); return bp(rn_(len(q)),300,1900)*(q/s)**3
E_=dict(zip(names,ends))
put(twang(170),.02,.10,-.4); put(twang(196),Z.TUG0,.24); put(zipp(.4),Z.TUG0,.10); put(ting(),Z.TUG0+.05,.05)
for k in range(4): # rocking, and the needle going through cloth
    x=st['who']+(np.pi*(k+.5)-.6)/2.6
    if st['who']<x<E_['who']-.3: put(rock(),x-.15,.42,-.2)
for k in range(3): put(zipp(.42),st['who']+.55+k*1.21,.07,.3); put(ting(3400),st['who']+.5+k*1.21,.022,.3)
put(rock(),Z.word(Z.SAY['who'][0],'seamstress')+.2,.16,.6)
for i in range(4): # people running past
    x=st['sign']+.05*i
    while x<E_['sign']+.9: put(boot(.9+.12*i),x,.10*(1 if x<E_['sign'] else .5),-.8+1.6*min(1,(x-st['sign'])/3)); x+=np.pi/11.5+.013*i
e=Z.SAY['tie'][0]
for i,o in enumerate((Z.word(e,'she tied')-.2,Z.word(e,'red')-.1,Z.word(e,'thread'),Z.word(e,'every')-.1,Z.word(e,'one of')+.05,Z.word(e,'one of')+.22)): put(zipp(.3),o,.13,.2+.15*i); put(twang(210+22*i,.7),o+.26,.09,.2+.15*i)
fz=Z.word(e,'nobody'); q=L(1.6); put(sum(np.sin(2*np.pi*f*q)*np.exp(-((q-.3-.13*k)/.35)**2) for k,f in enumerate((1890,2360,2830,3560)))*.25,fz,.10)
put(slide(.4),Z.PULL-.45,.12,.3); put(twang(140),Z.PULL,.26); put(zipp(.3),Z.PULL,.12); put(twang(165),Z.PULL+.63,.20)
put(rock(),st['know']+.02,.4); put(twang(140),st['know']+.08,.28); put(ting(),st['know']+.1,.08); put(hit(),st['know']+.52,.2); put(rock(),st['know']+.50,.55)
w=Z.W_WALK
for i,g in enumerate(w.grabs(st['walk']-.2,E_['walk'])):
    if g>=st['walk']: put(twang(128+14*(i%2),.8),g,.20,.3); put(knock(),g,.08,.3)
    x=max(g+.15,st['walk']); 
    if x+w.P*.8<E_['walk']+.5: put(slide(w.P*.85),x,.55); put(zipp(w.P*.6),x+.1,.07,.3); put(ting(2700+300*(i%2)),x+.35,.03,-.6)
q=L(.5); put(whoosh(.5),Z.TIGHT-.42,.10); put(twang(118,1.8,.6),Z.TIGHT+.03,.42); put(ting(2300),Z.TIGHT+.05,.05)
OP=Z.D1['t']-.42; put(creak(),OP,1.1,.2); put(creak(),OP+.5,.22,.2); put(hit(),OP+.42,.15)
for g in Z.W_DOOR.grabs(OP,E_['door']-.1): put(twang(124,.6),g,.05); put(slide(.55),g+.08,.16); put(knock(),g,.04)
put(whoosh(.8),Z.REV-.8,.16); tg=Z.word(Z.SAY['wall'][2],'all together')
for i in range(5): put(zipp(.5),Z.REV+.25+.16*i,.10,-.6+.3*i); put(rock(),Z.REV+.03+.10*i,.18,-.6+.3*i); put(knock(),tg+.12*i+.24,.26,-.6+.3*i); put(twang(190+12*i,.6),tg+.12*i,.07,-.6+.3*i)
put(whoosh(.35)[::-1],st['empty']+.12,.2,.3); m=Z.word(Z.SAY['empty'][0],'still'); put(zipp(.6),m-.1,.12); put(ting(2500),m+.45,.10); put(whoosh(.5),m-.15,.12)
for g in Z.W_END.grabs(st['end'],Z.YANK-.1): put(twang(110,.6),g,.17); put(zipp(.4),g+.08,.07)
put(whoosh(.7),Z.YANK-.66,.24); put(twang(82,1.2,.8),Z.YANK-.06,.5); put(zipp(.25),Z.YANK-.08,.3)
ir=r.standard_normal((int(1.5*SR),2))*np.exp(-L(1.5)*4.2)[:,None]; ir/=np.sqrt((ir**2).sum(0))
wet=np.stack([fftconvolve(mix[:,c]*.5+v*.35,ir[:,c])[:N] for c in(0,1)],1)
# duck the bed under speech
e=np.sqrt(lp(v**2,4).clip(0)); duck=1-.38*np.clip(e/.05,0,1)
v=v+.25*lp(v,180); full=(mix+wet*.45)*duck[:,None]+v[:,None]*1.15
cut=np.interp(t,[0,T-.85,T-.4,T-.03,T],[1,1,.55,0,0]); full*=cut[:,None]
sf.write('mix_raw.wav',(full/np.abs(full).max()*.9).astype('f4'),SR)
