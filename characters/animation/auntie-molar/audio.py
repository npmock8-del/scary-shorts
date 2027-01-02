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
    if e['kind']=='sfx': (e['name']=='hit') and put(hit(),e['t'],.42)
for n,b in zip(names,ends):
    h=MOOD.get(n,{}).get('heart',0); x=st[n]
    while h and x<b-.4:
        for o,g in((0,.4),(.26,.26)): q=L(.3); put(np.sin(2*np.pi*(48*q+2*np.exp(-q*30)))*np.exp(-q*16),x+o,g*.8*h)
        x+=.92
import steps as Z
rn_=lambda n:r.standard_normal(n)

def tap(p=1.): q=L(.10); return np.sin(2*np.pi*(310*p*q+3*(1-np.exp(-q*60))))*np.exp(-q*62)*.55+bp(rn_(len(q)),1400,5200)*np.exp(-q*120)*.8
def flut(s,rate=21): q=L(s); return bp(rn_(len(q)),500,2600)*(.5+.5*np.sin(2*np.pi*rate*q))**3*np.sin(np.pi*q/s)**.7
def coin(f=2950,s=1.1,k=7): q=L(s); return sum(a*np.sin(2*np.pi*f*m*q+m)*np.exp(-q*k*(.7+.3*m)) for m,a in ((1,.6),(1.52,.5),(2.31,.35),(2.97,.2),(4.1,.1)))*np.minimum(1,q*2500)*.5
def tick(f=1500): q=L(.12); return np.sin(2*np.pi*f*q)*np.exp(-q*70)*.6+bp(rn_(len(q)),2500,7000)*np.exp(-q*150)*.7      # a tooth set in place
def cloth(s): q=L(s); return (bp(rn_(len(q)),300,1500)+.3*bp(rn_(len(q)),2000,4500))*np.sin(np.pi*q/s)**1.3
def whoosh(s): q=L(s); return bp(rn_(len(q)),300,1900)*(q/s)**3
def wood(): q=L(.9); f=95+45*np.sin(np.pi*q/.9); ph=np.cumsum(f)/SR; p=(ph%1<.07)*(1+.5*r.random(len(q))); return (bp(p,350,900)+.6*bp(p,1300,2200))*np.sin(np.pi*q/.9)**.8
def chatter(n=7,g=.045): x=np.zeros(int((n*g+.2)*SR)); [x.__setitem__(slice(int(i*g*SR),int(i*g*SR)+len(tick())),x[int(i*g*SR):int(i*g*SR)+len(tick())]+tick(1250+130*(i%3))) for i in range(n)]; return x
def breath(s): q=L(s); return bp(rn_(len(q)),500,1700)*np.sin(np.pi*q/s)**2
def bell(f,s=2.4): q=L(s); return sum(a*np.sin(2*np.pi*f*m*q)*np.exp(-q*(1.6+m)) for m,a in ((1,.6),(2.01,.3),(3.9,.15),(5.4,.07)))*.5
E_=dict(zip(names,ends)); w=Z.word; say=Z.SAY
# a small music box, slightly wrong, for her
def box(at,notes,gap,g,pan=0): [put(bell(f,1.8),at+i*gap,g,pan) for i,f in enumerate(notes)]
put(hit(),0.,.22); put(breath(1.1),.05,.16,.2); put(coin(),.32,.10,.4); put(flut(.5),1.05,.16,-.4); put(chatter(6),w(say['hook'][0],"don't")+.75,.13)
box(.15,(1047,1245,988),.62,.055,.3)
e1,e2=say['shop']; cut=e2['t']-.10; put(whoosh(.5),st['shop']-.35,.12); put(flut(.9,13),st['shop']+.05,.42); put(hit(),st['shop']+.02,.2)
for i,o in enumerate((0,1,2,3,4,5,6)):
    x=cut+.12+.34*(i+1); 
    if x<w(e2,'never')-.15: put(coin(2500+90*i,.8,10),x,.15,.5)
put(wood(),cut+.3,.10,-.6); put(wood(),cut+2.1,.08,-.6); put(cloth(.5),w(e2,'never')+.1,.12,.1); put(coin(2900),w(e2,'never')+.72,.16,.1); box(cut+.1,(523,659,784,659,587,698),.66,.035,-.2)
tk=w(say['sign'][0],'froze')+.05; q=L(1.8); ice=sum(np.sin(2*np.pi*f*q)*np.exp(-((q-.25-.13*k)/.35)**2) for k,f in enumerate((1890,2360,2830,3560)))*.25; put(ice,tk-.1,.14); put(hit(),tk,.26); put(tick(900),tk,.4); put(bp(rn_(len(L(.5))),1800,6000)*np.exp(-L(.5)*12),tk,.25)
g0=w(say['cold'][0],'took')-.15; put(ice,st['cold']+.1,.10)
for i in range(22): put(tick(1700-25*i),g0+i*.95/22+.01*(i%3),.13,-.5+.05*i)
put(breath(.9),g0+.9,.22)
for i,p in enumerate(Z.PUTS): put(tick(1150+45*i),p,.34,(-1)**i*.3); put(coin(3600,.3,18),p,.03)
put(flut(.35),Z.PUTS[-1]+.05,.2); put(bell(1245),Z.PUTS[-1]+.12,.09)
W_=Z.WALK
for i,x in enumerate(W_.lands(st['walk'],E_['walk'])): put(tap(1+.08*(i%2)),x,.40 if x<Z.NEAR else .32,-.35+.2*min(1,(x-st['walk'])/5))
x=st['walk']+.1
while x<Z.STOP-.25: put(flut(.30,24),x,.17,-.3); x+=.52
put(wood(),Z.CREAK-.05,.75,.6); put(cloth(.5),Z.CREAK,.30,.6); put(hit(),Z.STOP+.02,.12); put(breath(.8),Z.SAY['walk'][2]['t']+.9,.10)
e=say['pay'][0]; put(cloth(.6),st['pay']+.1,.22,.2); put(coin(),w(e,'pays')-.1,.10,.2); put(cloth(.8),w(e,'pays')+.05,.34,.2); put(coin(2700,.6,14),w(e,'first')+.25,.09,.2); put(flut(.4),w(e,'first')+.7,.14,.3); put(hit(),w(e,'deal'),.12); [put(tick(1500),x,.38) for x in Z.TAPS]; put(chatter(5),e['end']+.02,.10)
put(coin(2800,.35,16),Z.SPIN,.24,.3)
for i,(d_,g_) in enumerate(((.08,.3),(.17,.22),(.27,.16))): put(tap(.6),Z.SPIN+d_,g_,.3); put(coin(2300-200*i,.5,12),Z.SPIN+d_,.10,.3)
q=L(1.9); put(np.sin(2*np.pi*60*q)*.3*np.minimum(1,q*6)*np.minimum(1,(1.9-q)*6),st['spent'],.10); put(whoosh(.35)[::-1],Z.SPIN+.12,.16,-.4); put(bell(932),Z.SPIN+.2,.11,-.4)
for td,f in ((Z.T2,2850),(Z.T3,3050)): put(cloth(.5),td-.55,.40 if f<3000 else .20); put(coin(f),td,.24)
put(flut(.6,9),Z.M2['t']-.62,.42); put(hit(),Z.T3+.02,.16)
for i,n in enumerate(Z.N1): put(tick(1000+150*i),n,.45); put(coin(2700+220*i),n,.20); put(bell((988,1047,1109)[i]),n,.10); put(hit(),n,.13)
L5=say['count'][4]
for i in range(3): put(coin(2700+220*i,.6,12),w(L5,'three coins')+.14*i,.10,(i-1)*.5); put(tick(1000+150*i),w(L5,'three gaps')+.14*i,.25,(i-1)*.5)
put(breath(1.),w(L5,'she already')-.3,.12); put(chatter(8),L5['end']+.03,.16)
put(flut(.6,13),st['end'],.45); EE=say['end'][0]; ck=w(EE,'check'); put(cloth(.5),w(EE,'or tonight'),.2); put(cloth(.35),ck,.22); put(wood(),ck+.15,.35)
for k in range(6): put(tap(.7),ck+.35+.13*k,.06)
put(whoosh(.7),Z.BURST-.66,.26); put(coin(2200,1.2,5),Z.BURST+.02,.4); put(hit(),Z.BURST+.04,.5); put(cloth(.3),Z.BURST-.03,.5); put(chatter(4,.03),Z.BURST+.02,.3)
ir=r.standard_normal((int(1.5*SR),2))*np.exp(-L(1.5)*4.2)[:,None]; ir/=np.sqrt((ir**2).sum(0))
wet=np.stack([fftconvolve(mix[:,c]*.5+v*.35,ir[:,c])[:N] for c in(0,1)],1)
# duck the bed under speech
e=np.sqrt(lp(v**2,4).clip(0)); duck=1-.38*np.clip(e/.05,0,1)
v=v+.25*lp(v,180); full=(mix+wet*.45)*duck[:,None]+v[:,None]*1.15
cut=np.interp(t,[0,T-.85,T-.4,T-.03,T],[1,1,.55,0,0]); full*=cut[:,None]
sf.write('mix_raw.wav',(full/np.abs(full).max()*.9).astype('f4'),SR)
