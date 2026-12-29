"""Nan Needle, film look. Every pose, camera, light and thread, on the narrator's clock (steps.py)."""
import numpy as np, math
from fields import F
import steps as Z
from steps import sm,word,SAY,st,end,order,TOT
FPS=24; A=lambda *a:np.array(a,float); W=A(1.,.50,.155); COLD=A(.58,.80,1.10)
def mix(a,b,k): return np.asarray(a,float)*(1-k)+np.asarray(b,float)*k
def ik(a,b,l0,l1,pole):
    d=b-a; L=np.linalg.norm(d); m=min(L,(l0+l1)*.998); d=d/L; b=a+d*m; x=(l0*l0-l1*l1+m*m)/(2*m); h=math.sqrt(max(l0*l0-x*x,1e-6)); p=pole-d*np.dot(pole,d); return a+d*x+p/np.linalg.norm(p)*h,b
def snap(t,t0,f=9,z=.32):  # fast move with a small overshoot, then settle
    u=t-t0; return 0. if u<=0 else 1-math.exp(-u*f)*math.cos(u*f*1.9*(1-z))
def base(sc):
    u={n:(np.zeros(k) if k>1 else 0.) for n,k in F}; u.update(sc=sc,thr=.0048,glow=.004,moonvis=1.,fogd=.02,exp=1.,mv=A(-.10,.34,-.93),md=A(-.34,.52,-.80),kn=A(0,.5,.3),ft=A(0,0,0),lflag=A(2,0,0))
    u['th']=np.full((6,10,3),99.); u['thn']=0; u['lpp']=[]; return u
def line(a,b,sag=0,vib=0,t=0,n=10):
    a,b=np.asarray(a,float),np.asarray(b,float); k=np.linspace(0,1,n)[:,None]; p=a+(b-a)*k; p[:,1]-=sag*4*(k[:,0]*(1-k[:,0])); 
    if vib: p[:,1]+=vib*np.sin(k[:,0]*np.pi*3)*math.sin(t*95); p[:,0]+=vib*.6*np.sin(k[:,0]*np.pi*2)*math.sin(t*117)
    return p
def curve(*c,n=10):
    c=[np.asarray(x,float) for x in c]; k=np.linspace(0,1,n); out=[]
    for q in k:
        p=c
        while len(p)>1: p=[p[i]*(1-q)+p[i+1]*q for i in range(len(p)-1)]
        out.append(p[0])
    return np.array(out)
def thread(u,p): u['th'][u['thn']]=p; u['thn']+=1; u['nth']=u['thn']
def light(u,i,pos,col,flag=0): u.setdefault('L',{})[i]=(np.asarray(pos,float),np.asarray(col,float),flag)
def world(u,p):
    c,s=math.cos(u['rk']),math.sin(u['rk']); p=np.asarray(p,float); p=A(p[0],p[1]*c-p[2]*s,p[1]*s+p[2]*c); c,s=math.cos(u['yaw']),math.sin(u['yaw']); return u['root']+A(p[0]*c+p[2]*s,p[1],-p[0]*s+p[2]*c)
def stand(u,t,root,yaw,lean,hr,wr,wl,gr=1.,gl=1.,sway=0.,hem=(0,0),br=1.):
    b=.004*math.sin(t*1.9)*br; u.update(show=1.,root=np.asarray(root,float),yaw=yaw,rk=0.,seat=0.,hemx=hem[0],hemz=hem[1],hr=np.asarray(hr,float),gr=gr,gl=gl)
    u['hip']=A(sway*.4,.92,lean*.06); u['chest']=A(sway*.8,1.165+b,lean*.30); u['neck']=A(sway,1.365+b,lean*.62); u['head']=A(sway*1.1,1.487+b-.02*lean,lean*.85+.035)
    for q,s,w in (('r',1,wr),('l',-1,wl)):
        S=A(s*.128+sway*.9,1.285+b,lean*.50); e,w2=ik(S,np.asarray(w,float),.275,.285,A(s*.8,-.9,-.25)); u['s'+q],u['e'+q],u['w'+q]=S,e,w2
def sit(u,t,root,yaw,rk,hr,wr,wl,gr,gl):
    b=.004*math.sin(t*1.9); u.update(show=1.,chair=1.,root=np.asarray(root,float),yaw=yaw,rk=rk,seat=1.,hr=np.asarray(hr,float),gr=gr,gl=gl,hip=A(0,.55,-.08),kn=A(0,.53,.33),ft=A(0,.03,.41),chest=A(0,.82+b,-.085),neck=A(0,1.02+b,-.045),head=A(0,1.143+b,.010))
    for q,s,w in (('r',1,wr),('l',-1,wl)):
        S=A(s*.128,.94+b,-.06); e,w2=ik(S,np.asarray(w,float),.275,.285,A(s*.9,-.8,-.2)); u['s'+q],u['e'+q],u['w'+q]=S,e,w2
grip=lambda u,s,f=.075: world(u,u['w'+s]+(u['w'+s]-u['e'+s])/np.linalg.norm(u['w'+s]-u['e'+s])*f+A(0,-.016,0))
def room(u,t,lamp=1.,moon=1.):
    fl=lamp*(1+.07*math.sin(t*11)+.05*math.sin(t*17.3)+.03*math.sin(t*31)); light(u,0,(-.62,.90,-.62),W*.52*fl,2); u.update(mc=COLD*2.6*moon,au=A(.048,.050,.085),ad=A(.020,.014,.014),fogc=A(.006,.006,.012),fogd=.03,ray=.0085*moon,glow=.006)
# ---------------------------------------------------------------- scenes: each returns uniforms, camera, target, field of view, focus point
def s_hook(t):
    u=base(0); room(u,t,1.,1.); k=t/end['hook']; g=snap(t,Z.TUG0,11); v=.010*math.exp(-max(0,t-Z.TUG0)*5) if t>Z.TUG0 else 0; d=.185+.050*g
    stand(u,t,(.02,0,-.50),0.05,.12+.10*g,(.02+.03*math.sin(t*.9),-.02+.12*g,.05+.17*g),(d,1.175+.03*g,.25),(-d,1.175+.03*g,.25),1,1); u['eye']=.35+1.0*g; u['mouth']=0.
    a,b=grip(u,'l'),grip(u,'r'); thread(u,line(a,b,.050*(1-g),v,t)); thread(u,curve(b,b+A(.03,-.10,.03),b+A(.0,-.35,-.02),b+A(.05,-.75,-.02))); thread(u,curve(a,a+A(-.10,-.06,.12),a+A(-.22,-.2,.45),a+A(-.30,-.10,1.1)))
    light(u,1,(-.48,1.12,.25),mix(W,A(.9,.8,.75),.5)*.075,2); return u,mix((.12,1.30,1.02),(.06,1.36,.74),k),A(.02,1.325-.02*(1-k),-.5),46,world(u,u['head']+A(0,0,.1))
SEAT=(.10,0,-.42); SY=1.05
def sew(t): # needle through the cloth: down slow, up quick
    q=(t*.82)%1; return .5-.5*math.cos(2*math.pi*(q+.10*math.sin(2*math.pi*q)))
def seated(u,t,hy,hp,hrl,rk):
    q=sew(t); sit(u,t,SEAT,SY,rk,(hy,hp,hrl),(.10+.03*q,.78+.20*q,.33-.03*q),(-.055,.735,.31),.95,.65); u['needle']=1.
    n=grip(u,'r',.085); lap=world(u,(0.02,.71,.33)); thread(u,curve(n,n+A(.05,-.02,.05),lap+A(.08,.0,.06),lap)); thread(u,curve(lap,lap+A(.10,-.25,.12),A(.62,.02,.05),A(.50,.022,.30),A(.05,.022,.35),A(-.10,.022,.9)))
    for i,y in enumerate((1.80,1.10)): f=A(.80,y-.30,-1.55); thread(u,curve(f,f+A(-.04,-.25,.10),lap+A(.12,.0,-.35),lap+A(.03,.02,0)))
def s_who(t):
    u=base(0); room(u,t,1.05,.9); k=(t-st['who'])/(end['who']-st['who']); w=word(SAY['who'][0],'harrow'); seated(u,t,.05*math.sin(t*.8),.24+.05*sew(t),.03,.060*math.sin((t-st['who'])*2.6)); u['eye']=.30; tr=sm(w-.10,w+.75,t); u['turn'][0]=1.9*tr; u['look']=A(.55*tr,0)
    light(u,1,(.75,1.45,.55),mix(W,A(.9,.8,.75),.5)*.10,2); light(u,2,(.55,1.62,-1.05),W*.085*(1+.06*math.sin(t*13)),0); g=sm(w-1.15,w+.35,t); hd=world(u,u['head']); return u,mix(mix((.42,1.26,1.62),(.46,1.27,1.42),k),(.60,1.46,.62),g),mix((.25,1.06,-.75),(.66,1.58,-1.5),g),50-4*g,mix(hd,A(.80,1.78,-1.6),g)
def s_know(t):
    u=base(0); g=snap(t,Z.KNOW+.10,13,.30); room(u,t,1.-.35*sm(Z.KNOW,Z.KNOW+.4,t),1.); k=(t-st['know'])/(end['know']-st['know']); seated(u,Z.KNOW,-.86*g,.22-.26*g,.02+.24*sm(st['know']+.75,st['know']+1.5,t),.03*math.exp(-max(0,t-Z.KNOW-.1)*3)*math.cos((t-Z.KNOW)*5)); u['eye']=.25+1.35*g; u['turn'][:2]=1.6
    light(u,1,(-.16,1.00,.16),mix(W,A(.9,.8,.75),.5)*.060,2); return u,mix((.30,1.21,.50),(.29,1.20,.30),k),mix((.17,1.10,-.42),(.16,1.13,-.42),k),42,world(u,u['head']+A(0,0,.08))
def lake(u,t,frost=0): u.update(mc=COLD*1.05,md=A(-.30,.46,-.84),mv=A(.10,.27,-.95),au=A(.050,.072,.112)*(1+.5*frost),ad=A(.020,.030,.045),fogc=A(.010,.016,.026)*(1+2.6*frost),fogd=.050+.05*frost,glow=.004)
def run(u,L):
    u['npe']=len(L); u['pe'][:]=0
    for i,(x,z,ph,yaw,s) in enumerate(L): u['pe'][6*i:6*i+6]=(x,0,z,ph,yaw,s)
def s_sign(t):
    u=base(1); lake(u,t); a=st['sign']; q=t-a; k=q/(end['sign']-a); v=1.55
    run(u,[(-3.4+v*q,-1.35,q*8.2,1.45,1.),(-2.6+v*q*1.05,-1.75,q*8.6+1,1.5,.97),(-4.9+v*q*1.1,-1.55,q*9.3+2,1.5,.68),(-1.6+v*q*.98,-2.3,q*8.0+3,1.55,1.03),(-1.2+2.3*q,.75,q*9+.5,1.5,1.),(-5.6+v*q*1.15,-2.0,q*8.8+4,1.45,.98)])
    light(u,0,(.42,1.05,.55),W*.30*(1+.06*math.sin(t*12)),2); return u,mix((.32,1.22,2.25),(.10,1.30,1.72),k),mix((-.10,1.28,-.6),(-.10,1.34,-.6),k),48,A(-.1,1.4,-.5)
def s_tie(t):
    u=base(1); e=SAY['tie'][0]; fz=word(e,'nobody'); fr=sm(fz,fz+1.15,t); lake(u,t,fr); u['ice']=fr*1.05; u['frost']=sm(fz+.1,fz+.5,t); a=st['tie']; k=(t-a)/(end['tie']-a); tt=min(t,fz+.12)-a
    tie=[word(e,'she tied')-.2,word(e,'red')-.1,word(e,'thread'),word(e,'every')-.1,word(e,'one of')+.05]
    P=[(.18+.05*tt,-1.75-.10*tt,tt*7.6,2.2,1.),(.55+.06*tt,-1.45-.06*tt,tt*8+1,1.9,.66),(.80+.06*tt,-1.95-.10*tt,tt*7.8+2,2.1,1.),(.36+.05*tt,-2.55-.12*tt,tt*7.9+3,2.3,1.02),(1.0+.05*tt,-2.6-.12*tt,tt*8.2+4,2.2,.98)]; run(u,P)
    tug=.5+.5*math.sin(t*2.1); stand(u,t,(-.44,0,-1.15),1.32-.55*sm(fz+.5,fz+1.0,t),.14+.04*tug*(1-fr),(-.35*sm(fz+.55,fz+.85,t),.05,.04+.12*fr),(.06,1.12+.02*tug,.40),(-.10,1.03,.27),1,1,hem=(0,-.03)); u['eye']=.35+.75*fr; g=grip(u,'r'); g2=grip(u,'l')
    for i,((x,z,ph,y,s),o) in enumerate(zip(P,tie)):
        q=1-math.exp(-max(0,t-o)*7)
        if t>o: b=A(x-.10,.93*s,z+.05); thread(u,line(g,g+(b-g)*q,.05*(1-sm(fz,fz+.3,t))+.10*(1-q),.006*math.exp(-max(0,t-fz)*4) if t>fz else 0,t))
    if u['thn']<6: thread(u,curve(g,g2+A(0,.02,0),g2+A(.06,-.45,.05),A(-.25,.03,-.75),A(-.05,.012,-.55),A(-.3,.012,-.35)))
    light(u,0,(.02,.72,-.25),W*.16*(1-.6*fr),0); light(u,1,(.6,1.5,.4),COLD*.10*fr,0); return u,mix((.16,1.20,1.75),(.06,1.16,1.42),k),mix((.10,1.02,-1.4),(.04,1.06,-1.4),k),50,world(u,u['head'])
def hall(u,t,b=1.): u.update(mc=A(0,0,0),au=A(.075,.090,.140),ad=A(.035,.036,.046),fogc=A(.004,.006,.012),fogd=.05,glow=.006); light(u,0,(.10,1.75,-5.3),A(.75,1.0,1.5)*2.6*b,2); light(u,1,(-.95,1.25,1.15),W*.55*(1+.04*math.sin(t*9)),1); light(u,2,(1.15,2.2,-.7),COLD*.55,1)
def s_pull(t):
    u=base(2); hall(u,t); u['pov']=1.; a=st['pull']; k=(t-a)/(end['pull']-a); P=Z.PULL; reach=sm(a-.1,a+1.35,t); g=sm(a+1.25,P-.12,t); pull=snap(t,P,10)*.10; back=snap(t,P+.63,15,.25)*.19; z=-.03-pull*-1.0-back; pb=mix((.40,.34,.62),(.10,.60,.05),reach)+A(0,.04*pull/.1*.8,pull-back*1.0); pb[1]-=back*.25
    u['pb']=pb; u['pa']=mix((.75,.10,1.2),(.52,.40,.72),reach)+A(0,0,(pull-back)*.8); u['pg']=.10+.88*g; D=(pb-u['pa'])/np.linalg.norm(pb-u['pa']); h=pb+D*.085+A(0,-.022,0); door=A(.04,.012,-2.24); T=max(sm(P-.05,P+.02,t)*(1-.8*sm(P+.25,P+.5,t)),sm(P+.60,P+.63,t))
    v=.012*math.exp(-max(0,t-P)*6)*(t>P)+.016*math.exp(-max(0,t-P-.63)*5)*(t>P+.63)
    if g>.6 : thread(u,line(h,door,.22*(1-T),v,t)); thread(u,curve(h,h+A(.02,-.05,.06),h+A(.10,-.35,.18),A(.24,.012,.42)))
    else: thread(u,curve(door,A(-.10,.012,-1.5),A(.24,.012,-.9),A(.02,.012,-.3),h*A(1,0,1)+A(0,.012,0) if 0 else A(.10,.012,-.05))); thread(u,curve(A(.10,.012,-.05),A(.16,.35*reach,.02),h))
    s=sm(P+.45,P+.95,t); stand(u,t,(-.62+.55*s,0,-2.85),0,.1,(0,0,0),(.2,1,.2),(-.2,1,.2)); u['eye']=.0
    return u,mix((.02,1.30,1.05),(.02,1.22,.92),k),mix((.03,.42,-1.25),(.02,.46,-1.3),k),52,h if t>a+.5 else mix(door,h,sm(a,a+.6,t))
def haul(H,t,far=.44):
    o=[]; p=H.ph(t); hold=1.10
    for w in (0,1):
        k=2*math.floor((p-w)/2)+w; q=p-k
        if q<=hold: o.append((H.x_(k)+far-H.x_(p),0,1))
        else: v=(q-hold)/(2-hold); e=v*v*(3-2*v); a=H.x_(k)+far-H.x_(k+hold); o.append((a+(H.x_(k+2)+far-H.x_(p)-a)*e,math.sin(math.pi*v)**.8,1-math.sin(math.pi*v)))
    return o
WK=Z.Haul(Z.W_WALK.t0,1.18,.36)
def s_walk(t):
    u=base(1); lake(u,t); x=WK.x(t)-1.4; xl=WK.x(t-.16)-1.4; H=haul(WK,t,.51); a=st['walk']; k=(t-a)/(end['walk']-a); f=WK.ph(t)%1; lean=.30-.20*math.sin(math.pi*sm(.02,.95,f)); Y=1.16; zt=-.93
    (r,rh,rg),(l,lh,lg)=H; stand(u,t,(x,0,-1.10),math.pi/2,lean,(-.38-.06*math.sin(t*1.3),.04,.10*math.sin(t*2.6)),(-.17+.10*rh,Y+.15*rh-.02,max(.17,r)),(-.17-.10*lh,Y+.15*lh-.02,max(.17,l)),rg,lg,sway=.02*math.sin(t*2.7),hem=(0,(xl-x)*.75)); u['eye']=.75
    thread(u,line((x+.22,Y-.015,zt),(x+4.2,Y+.06,zt-.05),.02,.003*math.exp(-(f*WK.P)*5),t)); p=A(x+.22,Y-.015,zt); thread(u,curve(p,p+A(-.12,-.2,.05),p+A(-.1,-.8,.12),A(x-.30,.012,-.85),A(x-1.0,.012,-1.0),A(x-2.2,.012,-1.0)))
    light(u,0,(x+1.0,.80,-.35),W*.20,0); return u,A(x+mix([1.62],[1.28],k)[0],1.24,mix([.42],[.18],k)[0]),A(x+.20,1.12,-1.02),50,world(u,u['head'])
D0,D1=SAY['door']; OP=D1['t']-.42
def s_door(t):
    u=base(2); hall(u,t); a=st['door']; k=(t-a)/(end['door']-a); T=Z.TIGHT; g=sm(T-.10,T+.02,t); u['door']=1.75*sm(OP,OP+1.0,t)**1.15+.05*math.sin(max(0,t-OP-1)*6)*math.exp(-max(0,t-OP-1)*4); s=sm(OP+.1,end['door'],t); H=Z.Haul(D1['t']+.10,.80,.22); adv=max(0,H.x(t)-H.x(D1['t']+.1)) if t>D1['t']+.1 else 0
    z=-3.55+adv*1.1; (r,rh,rg),(l,lh,lg)=haul(Z.Haul(D1['t']+.10,.80,.40),max(t,D1['t']+.1),.42); post=A(.49,.80,-.07); stand(u,t,(-.02,0,z),.02,.18,(.02,-.02,.05+.22*sm(D1['end']-.5,D1['end']+.1,t)),(.05+.08*rh,1.02+.10*rh,max(.1,r)),(-.03-.08*lh,1.02+.10*lh,max(.1,l)),rg,lg); u['eye']=1.5*sm(OP+.5,OP+1.1,t)
    v=.020*math.exp(-max(0,t-T)*4)*(t>T); w=sm(OP+.05,OP+.5,t); low=A(.02,.012,-2.24); h=grip(u,'r') if r>l else grip(u,'l'); th=mix(low,(post+h)/2,w); thread(u,line(post,th,.42*(1-g)*(1-w)+.012*(1-w),v,t)); 
    if w>.02: thread(u,line(th,h,.0,v*.5,t))
    for i in range(4): y=.775+.018*i; q=np.linspace(0,2*math.pi,10); 
    c=np.linspace(0,6*math.pi,10); thread(u,np.stack([.50+.047*np.cos(c),.77+.065*np.linspace(0,1,10),-.10+.047*np.sin(c)],1))
    return u,mix((.12,1.33,1.45),(.09,1.30,1.10),k),mix((.11,.70,-2.0),(.05,1.03,-2.4),sm(OP-.05,OP+.9,t)),52,mix(post,world(u,u['head']),sm(OP+.2,OP+.9,t))
WS=SAY['wall']
def frames(u,t,te=1.):
    hub=0
    for i,(x,y) in enumerate(((-.62,1.55+.76),(0,1.55+.76),(-.62,1.55),(0,1.55),(0,1.55-.76),(.62,1.55+.76))): a=A(x+.02,y-.31,.045); g=y-.385-.012*(i%3); q=curve(a,a+A(0,-.045,.03),A(a[0]-.10,g,.06),A(a[0]-.35,g-.03*(1-te),.06)); q[5:]=line(q[4],A(-1.5,g+.02,.10),.05*(1-te),n=6)[1:]; thread(u,q)
def wall(u,t,cam,b=1.): u.update(au=A(.020,.018,.032),ad=A(.014,.012,.018),fogc=A(.004,.003,.007),fogd=.06,glow=.0035); light(u,0,cam+A(-.34,-.02,-.30),W*.25*b*(1+.08*math.sin(t*10)+.05*math.sin(t*23)),2); light(u,1,cam+A(.6,.7,-.1),COLD*.045,0)
def s_wall(t):
    u=base(3); a=st['wall']; R=Z.REV; al=word(WS[2],'all together'); pb=sm(WS[2]['t']-.15,WS[2]['t']+1.5,t); r=sm(R-.02,R+.10,t); k=(t-a)/(R-a)
    c=mix(mix((-.10,1.72,1.30),(-.02,1.66,.92),min(1,k)),(.02,1.60,2.40),pb); ta=mix(mix((-.16,1.70,0),(-.02,1.60,0),min(1,k)),(0,1.55,0),pb); jolt=.02*math.exp(-max(0,t-R)*9)*math.sin((t-R)*60)*(t>R); ta=ta+A(jolt,jolt*.6,0)
    u['st'][:]=r; lk=sm(R-1.05,R-.85,t); u['look']=A(-.9*(1-lk)+.0*lk,-.2*(1-lk)); 
    for i in range(9): u['turn'][(i+10)%9]=.0+1.0*snap(t,al+.09*i,9)*(t>al)+.25*r
    frames(u,t,sm(al-.05,al+.05,t)); wall(u,t,c,(1.25+4.2*pb)*(1.-.75*math.exp(-abs(t-R)*14)*(t<R+.02))); u['sew']=-2.; u['glow']=.0035-.0029*pb; return u,c,ta,50+3*pb,A(ta[0],ta[1],-.05)
def s_empty(t):
    u=base(3); a=st['empty']; k=sm(a-.2,end['empty'],t); c=mix((.38,1.62,1.45),(.60,1.57,.78),k); ta=mix((.45,1.56,0),(.615,1.53,0),k); u['st'][:]=1; u['turn'][:]=1.; q=word(SAY['empty'][0],'still'); u['sew']=max(.012,sm(q-.25,end['empty']-.02,t)); frames(u,t); n=A(.62-.075+.15*u['sew'],1.53+.09*math.sin(u['sew']*6),-.13); u['th'][5]=curve(n,n+A(.05,-.08,.08),A(.70,1.30,.10),A(.45,1.10,.18),A(-.2,1.05,.30)); wall(u,t,c,1.35); return u,c,ta,48,A(.62,1.55,-.15)
YK=Z.YANK; WE=Z.Haul(st['end']+.10,.78,.17)
def s_end(t):
    u=base(0); a=st['end']; room(u,t,1.,1.); T=min(t,YK-.12); f=max(0,WE.x(T)-WE.x(a)); (r,rh,rg),(l,lh,lg)=haul(Z.Haul(a+.1,.78,.36),T,.40); s=sm(word(SAY['end'][0],'or tonight')-.1,word(SAY['end'][0],'pulls'),t); j=t-YK; e=0 if j<0 else 1-math.exp(-j*17)*math.cos(j*19); wind=sm(YK-.42,YK-.06,t)*(1-min(1,e))
    z=-.72+f-.05*wind; root=A(0,0,z); cam=mix((.05,1.30,1.02),(.03,1.33,.92),(t-a)/(YK-a)); look=A(.01,1.30,-.4)
    if j>=0: root=A(.0,-.02,.30*e-.10); 
    stand(u,t,root,0,.20+.12*e,(.03*math.sin(t*1.1)+(.03*math.sin(t*77) if j>=0 else 0),-.03+.06*wind-.05*e,.04+.24*s-.14*e+(.02*math.sin(t*91) if j>=0 else 0)),(.07+.09*rh+.10*e,1.10+.10*rh,max(.12,r)),(-.05-.09*lh-.10*e,1.10+.10*lh,max(.12,l)),rg,lg); u['eye']=.7+.6*s+.9*max(0,e); u['mouth']=max(0,min(1.15,1.05*e)) if j>=0 else 0
    g=grip(u,'r') if r>l else grip(u,'l'); g2=grip(u,'l') if r>l else grip(u,'r'); thread(u,line(g,cam+A(.05,-.20,-.05),.0,.006*math.exp(-((T-a-.1)%.78)*6),t)); thread(u,line(g,g2,.03+.05*abs(rh-lh)))
    lamp=1-.55*s; room(u,t,lamp,1-.3*s); light(u,1,(-.42,.98,z+.72) if j<0 else (-.40,1.12,root[2]+.62),mix(W,A(.9,.8,.75),.4)*(.085*(1-.3*s) if j<0 else .075),2 if j>=0 else 0)
    if j>=0: q=.030*math.exp(-j*6); look=mix(look,(.0,1.44,-.4),min(1,max(0,e)))+A(q*math.sin(t*97),q*math.cos(t*83),0); cam=A(.02,1.40,.98)
    return u,cam,look,46 if j<0 else 44,world(u,u['head']+A(0,0,.1))

def CAM(sc,t,ro,ta,fov):
    ro=np.array(ro,float); ta=np.array(ta,float)
    if sc=='hook': ro+=A(.16,-.26,-.10); ta+=A(-.17,.02,0)
    elif sc=='who': fov-=5; ro+=A(.06,-.10,0)
    elif sc=='sign': ro+=A(.55,-.62,-.05); ta+=A(.05,-.02,0)
    elif sc=='tie': ro+=A(-.22,-.30,-.32); ta+=A(.10,.02,0)
    elif sc=='know': ta+=A(-.09,0,0)
    elif sc=='walk': ro+=A(.20,-.40,-.12); ta+=A(.10,-.02,0)
    elif sc=='wall': ro[2]=min(ro[2],1.98)
    elif sc=='end' and t<YK: ro+=A(.14,-.16,-.08); ta+=A(-.12,.02,0)
    return ro,ta,fov
def rv(t):
    # reveal: she rocks with her back to us, sewing. the thread stops. her head turns all the way round, and the lenses light up
    u=base(0); H=3.1; b=sm(.9,2.6,t); g=snap(t,H,12,.35)*(t>=H); room(u,t,1.-.45*sm(2.2,H,t),1.1); tt=min(t,2.5); rk=.060*math.sin(tt*2.6)*(1-sm(2.1,2.6,t)); sit(u,t,(.02,0,-.42),2.15,rk,(.10*math.sin(tt*.8)-1.78*g,.22-.16*g,.03+.30*sm(H+.9,H+1.7,t)),(.10+.03*sew(tt),.78+.20*sew(tt),.33),(-.055,.735,.31),.95,.65); u['needle']=1.; u['eye']=1.5*g; u['sr']=u['sr']*A(.70,1,1)+A(0,-.035,.01); u['sl']=u['sl']*A(.70,1,1)+A(0,-.035,.01)
    n=grip(u,'r',.085); lap=world(u,(0.02,.71,.33)); thread(u,curve(n,n+A(.05,-.02,.05),lap+A(.08,.0,.06),lap)); thread(u,curve(lap,lap+A(.10,-.25,.12),A(.62,.02,-.6),A(.50,.022,.30),A(.05,.022,.35),A(-.10,.022,.9)))
    for i,y in enumerate((1.80,1.10)): f=A(.80,y-.30,-1.55); thread(u,curve(f,f+A(-.04,-.25,.10),lap+A(.12,.0,-.35),lap+A(.03,.02,0)))
    h=world(u,u['head']); light(u,1,h+A(.02,-.10,.62),mix(W,A(.9,.8,.75),.5)*.085*g,2); light(u,2,h+A(.5,.5,-.6),COLD*.30,0); q=.02*math.exp(-max(0,t-H)*7)*(t>=H); k=(t-H)/2.4
    if t<H: return u,mix((1.15,1.00,1.45),(.66,1.18,.62),sm(0,H,t)),mix((.05,.95,-.45),(.06,1.10,-.42),t/H),46,h
    return u,h+mix((.42,-.02,.74),(.27,.0,.46),k)+A(q*math.sin(t*80),q*math.cos(t*70),0),h+A(0,-.02,-.05),42,h
def shot(t):
    sc='rv' if t>=100 else [s for s in order if st[s]<=t+1e-6][-1]; u,ro,ta,fov,foc=globals()['s_'+sc](t) if sc!='rv' else rv(t-100); ro,ta,fov=CAM(sc,t,ro,ta,fov); n=lambda a,f:math.sin(t*f+a)*.6+math.sin(t*f*2.3+a*3)*.4; h=.0035; ro=ro+h*A(n(0,1.1),n(2,1.4),0); ta=ta+h*A(n(4,1.7),n(6,1.3),0)
    if u['sc']==2 and u['pov']: u['npe']=0
    u.update(ro=ro,ta=ta,fov=math.radians(fov),time=t); lp=np.zeros(9); lc=np.zeros(9); lf=np.zeros(3)
    for i,(p,c,f) in u.get('L',{}).items(): lp[3*i:3*i+3]=p; lc[3*i:3*i+3]=c; lf[i]=f
    u.update(lp=lp,lc=lc,lflag=lf); v=[]
    for n_,k in F: x=np.ravel(np.asarray(u[n_],float)); assert len(x)==k,(sc,n_,len(x),k); v.append(x)
    return sc,np.concatenate(v).astype('f4'),ro,ta,math.radians(fov),float(np.linalg.norm(foc-ro)),u
