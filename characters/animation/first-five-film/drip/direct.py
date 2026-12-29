"""Captain Drip, film look. Every pose, camera and light, on the narrator's clock (steps.py)."""
import numpy as np, math
from fields import F
import steps as Z
from steps import sm,word,SAY,st,end,order,TOT
FPS=24; A=lambda *a:np.array(a,float); W=A(1.,.52,.18); COLD=A(.58,.80,1.10); TEAL=A(.16,1.,.85)
def mix(a,b,k): return np.asarray(a,float)*(1-k)+np.asarray(b,float)*k
def ik(a,b,l0,l1,pole):
    d=b-a; L=np.linalg.norm(d); m=min(L,(l0+l1)*.998); d=d/L; b=a+d*m; x=(l0*l0-l1*l1+m*m)/(2*m); h=math.sqrt(max(l0*l0-x*x,1e-6)); p=pole-d*np.dot(pole,d); return a+d*x+p/np.linalg.norm(p)*h,b
def snap(t,t0,f=9,z=.32):
    u=t-t0; return 0. if u<=0 else 1-math.exp(-u*f)*math.cos(u*f*1.9*(1-z))
def base(sc):
    u={n:(np.zeros(k) if k>1 else 0.) for n,k in F}; u.update(sc=sc,thr=.019,glow=.004,fogd=.03,exp=1.,mv=A(-.10,.34,-.93),md=A(-.34,.52,-.80),moonvis=1.,lflag=A(0,0,0),tglow=1.,tint=1.,up=A(0,1,0),hip=A(0,.92,0),ft=A(0,0,0),drops=[]); u['th']=np.full((3,10,3),99.); return u
def light(u,i,pos,col,flag=0): u.setdefault('L',{})[i]=(np.asarray(pos,float),np.asarray(col,float),flag)
def rotL(u,p): c,s=math.cos(u['yaw']),math.sin(u['yaw']); p=np.asarray(p,float); return A(p[0]*c+p[2]*s,p[1],-p[0]*s+p[2]*c)
def world(u,p): return u['root']+rotL(u,p)
def H_(u): return u['hip']+u['up']/np.linalg.norm(u['up'])*.745
def Hb(u):
    a,b,g=u['hr']; X,Y,Q=A(math.cos(a),0,-math.sin(a)),A(0,1,0),A(math.sin(a),0,math.cos(a)); Y2=Y*math.cos(b)+Q*math.sin(b); Z2=Q*math.cos(b)-Y*math.sin(b); return X*math.cos(g)+Y2*math.sin(g),Y2*math.cos(g)-X*math.sin(g),Z2
def hw(u,p): X,Y,Q=Hb(u); return world(u,H_(u)+X*p[0]+Y*p[1]+Q*p[2])
def body(u,t,root,yaw,lean=0.,side=0.,hy=0.,hr=(0,0,0),wr=None,wl=None,gr=.35,gl=.35,tw=0.,feet=None,pole=None):
    b=.004*math.sin(t*1.7); u.update(show=1.,root=np.asarray(root,float),yaw=yaw,hip=A(side*.35,.92+hy+b,0),up=A(side*.6,1,lean),tw=tw,hr=np.asarray(hr,float),gr=gr,gl=gl)
    up=u['up']/np.linalg.norm(u['up']); tx=np.cross(up,A(math.sin(tw),0,math.cos(tw))); tx/=np.linalg.norm(tx); d=lambda s:A(s*.36,.98+hy+.02*math.sin(t*1.5+s),.10+lean*.45)
    for q,s,w in (('r',1,wr),('l',-1,wl)):
        S=u['hip']+tx*s*.205+up*.405; e,w2=ik(S,np.asarray(d(s) if w is None else w,float),.285,.275,A(s*1.,-.55,-.45) if pole is None or s<0 else pole); u['e'+q],u['w'+q]=e,w2
    for q,s,f in (('r',1,(feet or [(.05,0,0),(-.05,0,0)])[0]),('l',-1,(feet or [(.05,0,0),(-.05,0,0)])[1])):
        hj=u['hip']+A(s*.10,-.03,0); an=A(s*.115,.125+f[1],f[0]-.02); k,a=ik(hj,an,.41,.41,A(s*.25,0,1)); u['k'+q],u['a'+q],u['p'+q]=k,a,f[2]
def walk(u,t,w,root,yaw,hr=(0,0,0),lean0=.05):
    p=w.ph(t); f=p%1; s=1 if math.floor(p)%2==0 else -1; y=w.y(t); y1=w.y(t-.22); side=.075*s*math.sin(math.pi*sm(.0,.9,f)); L=-(y1)*1.7  # arms and head trail behind the body, as if water held them
    fl=[w.foot(t,0),w.foot(t,1)]; sw=.16*math.sin(math.pi*(p-.25)); lift=.03+.12*max(0,y+.02)/.07*.5+.05*max(0,-(y-y1))/.04
    body(u,t,root,yaw,lean0+.05*math.cos(2*math.pi*f),side,y,(hr[0]+.05*math.sin(math.pi*(p-.2)),hr[1]+.10*(y1-y)/.05*.6,hr[2]-side*.9),(.40+.05*lift,.99+y1+lift,.10-sw),(-.40-.05*lift,.99+y1+lift,.10+sw),.22,.22,.13*math.sin(math.pi*(p-.25)),fl)
def curve(*c,n=10):
    c=[np.asarray(x,float) for x in c]; out=[]
    for q in np.linspace(0,1,n):
        p=c
        while len(p)>1: p=[p[i]*(1-q)+p[i+1]*q for i in range(len(p)-1)]
        out.append(p[0])
    return np.array(out)
def hose(u,*pts):
    a=hw(u,(.080,.222,-.076)); o=hw(u,(.100,.30,-.105))-a; o/=np.linalg.norm(o); out=curve(a,a+o*.30,*pts,n=28)
    for k in range(3): u['th'][k]=out[9*k:9*k+10]
    u['nth']=3
def drip(u,t,rate=1.,floor=0.):
    pts=[hw(u,(.17*math.sin(a),-.17,.17*math.cos(a))) for a in (-1.2,-.5,.3,1.0,2.4)]+[world(u,u['wr']+A(0,-.12,0)),world(u,u['wl']+A(0,-.12,0)),world(u,u['er']),world(u,u['el'])]
    for i,p in enumerate(pts):
        T=.62+.37*((i*7)%5)/4; q=((t+i*.31)*rate)%T; h=max(.05,p[1]-floor); f=.5*9.8*max(0,q-.12)**2
        if f<h:
            for k in range(3): u['drops'].append((p+A(0,-f+.013*k*(1+4*q),0),.0032-.0007*k))
def hand_in(u,i,w,e,g,on=1): u['ih'][8*i:8*i+8]=(*w,*e,g,on)
# ---------------------------------------------------------------- scenes: uniforms, camera, target, field of view, focus point
def flood(u,t,k=1.): u.update(au=A(.016,.055,.052),ad=A(.012,.045,.042),fogc=A(.010,.060,.054),fogd=.085,glow=.010); light(u,0,(0,1.5,-7.1),TEAL*A(1.6,1,1)*6.5*k,1)
def s_hook(t):
    u=base(0); flood(u,t); k=t/end['hook']; s=max(math.exp(-max(0,t-x)*7)*(t>=x) for x in Z.SLAPS); near=sm(Z.SLAP-.12,Z.SLAP+.03,t)
    body(u,t,(0,0,-.55),0,.04,.02*math.sin(t*.9),0,(.10*math.sin(t*.55+.3)*(1-near),.03+.02*math.sin(t*.8)+.03*s,.02*math.sin(t*.7))); u['face']=1; u['ft']=A(math.pi+.35*math.sin(t*.9)-.25*near,.03,.06*math.sin(t*1.1))
    u['fish']=1.; a=t*1.1+3.3; u['fishp']=A(.075*math.cos(a),-.062+.010*math.sin(t*2),.135); u['fish']=1.+(0 if math.sin(a)<0 else 3.0); u['tglow']=1.+.35*s; u['tglow']*=1+.03*math.sin(t*13)
    if t>Z.SLAP-.16: q=sm(Z.SLAP-.16,Z.SLAP,t); r=(1-math.exp(-max(0,t-Z.SLAPS[0]-.14)*14))*sm(Z.SLAPS[1],Z.SLAPS[1]-.16,t) if t<Z.SLAPS[1] else 0; z=.168-.075*(1-q)-.050*r; hand_in(u,0,(.034,-.050-.06*(1-q),z-.010),(.052,-.200,z-.034),.02)
    hose(u,(.25,2.35,-.75),(.55,2.25,-.6),(.62,2.9,-.9)); drip(u,t,floor=.4); jolt=.010*s
    light(u,1,(-.75,1.95,.55),W*.34,2); light(u,2,(.75,1.35,.35),COLD*.10,0); cam=mix((.03,1.60,.66),(.01,1.625,.36),k**.9)+A(jolt*math.sin(t*90),jolt*math.cos(t*80),0); return u,cam,mix((.0,1.60,-.5),(0,1.625,-.5),k),49,hw(u,(0,0,.15))
def s_who(t):
    u=base(0); flood(u,t,1.1); a=st['who']; k=(t-a)/(end['who']-a); w=Z.W_WHO; z=-2.35+w.x(t)-w.x(a); walk(u,t,w,(0,0,z),0,(.0,.05,0)); q=t*1.6; u['fishp']=A(.06*math.sin(q),-.02,.13); u['fish']=1.+(0 if math.cos(q)>0 else math.pi); u['tglow']=1.15
    hose(u,(.22,2.30,z-.6),(.50,2.05,z-1.5),(.45,2.55,z-2.6),(.40,2.85,z-3.4)); drip(u,t,floor=.4); light(u,1,(-.62,1.9,z+1.35),W*.42,2); light(u,2,(.8,1.0,z+1.1),COLD*.12,0)
    return u,mix((.10,1.02,1.75),(.02,1.10,1.55),k),mix((0,1.12,-2.2),(0,1.22,-1.4),k),47,world(u,A(0,1.5,.15))
def lake(u,t): u.update(mc=COLD*1.05,md=A(-.30,.46,-.84),mv=A(.10,.27,-.95),au=A(.050,.072,.112),ad=A(.020,.030,.045),fogc=A(.010,.016,.026),fogd=.050,glow=.004)
def s_sign(t):
    u=base(1); lake(u,t); a=st['sign']; c=Z.CUT_S; u['hole']=1.
    if t<c:
        k=(t-a)/(c-a); u['sign']=1.; light(u,0,(.35,1.10,.35),W*.30*(1+.06*math.sin(t*12)),2); light(u,1,(.62,.15,-.10),TEAL*.05,0); return u,mix((-.04,1.31,1.52),(-.10,1.32,1.66),sm(0,1,k)),mix((-.08,1.36,-.75),(-.10,1.36,-.75),sm(0,1,k)),48,A(-.1,1.4,-.7)
    k=(t-c)/(end['sign']-c); q=max(0,t-c-.25); y=-.30-1.75*(q/(end['sign']-c-.25))**1.25; body(u,t,(.62,y,-.10),math.pi+.55,.10,.03*math.sin(t*2.3),0,(0,.18,.04*math.sin(t*2)),mix((.40,1.30,.20),(.30,1.80,.10),sm(-.2,.7,q)),mix((-.40,1.30,.20),(-.30,1.78,.10),sm(-.1,.8,q)),.1,.1); u['face']=1; u['ft']=A(0,0,0); u['tglow']=.55
    h=hw(u,(.082,.225,-.078)); hose(u,h+A(.05,.75,.1),h*A(1,0,1)+A(.25,1.0-.1*k,.35),A(1.05,-.35,.55),A(1.25,.03,1.05),A(1.75,.02,1.5)); light(u,0,(1.05,1.0,.75),W*.34*(1+.06*math.sin(t*12)),2); light(u,1,(.62,.02,-.10),TEAL*.16,0)
    return u,mix((-.35,1.55,1.75),(-.05,1.42,1.30),k),mix((.60,.80,-.2),(.62,.35,-.12),k),46,A(.62,.8,0)
def s_under(t):
    u=base(2); a=st['under']; k=(t-a)/(end['under']-a); e1=Z.UN[1]; u.update(au=A(.020,.080,.075),ad=A(.006,.022,.020),fogc=A(.006,.075,.068),fogd=.15,glow=.004,ray=.16); rec=sm(Z.BK[0]-.02,Z.BK[0]+.22,t); s=max([math.exp(-max(0,t-x)*6)*(t>=x) for x in Z.BK])
    wr=A(.19,1.37,.40); 
    for x in Z.KN: q=sm(x-.20,x-.10,t)-1.0*sm(x-.09,x,t); p=math.exp(-abs(t-x)*20); wr=wr+A(-.03,.06*max(0,q),-.09*max(0,q)+.115*p)
    lift=sm(a-.9,a+1.2,t)*(1-rec); wr=mix((.40,1.02,.12),wr,lift); back=.42*rec
    body(u,t,(-.02,.02+.05*rec,-.88+back),math.pi,.10*lift-.16*rec,.02*math.sin(t*1.2),.015*math.sin(t*1.4),(.0,-.10*lift-.42*rec,0),mix(wr,(.52,1.22,.10),rec),mix((-.42,1.08,.10),(-.52,1.20,.10),rec),1. if rec<.1 else .1,.2,pole=A(.35,-1.,-.1)); u['face']=1; u['tglow']=.8
    h=hw(u,(.082,.225,-.078)); hose(u,h+A(.1,.7,.25),h+A(.35,1.3,.1),(.6,3.6,-.4),(.4,4.6,-.7)); u['knk']=sum(.05*(t>x)*math.exp(-max(0,t-x)*2) for x in Z.KN)*3+sum((t>x)*(.55+.25*i)*(.55+.45*math.exp(-(t-x)*3)) for i,x in enumerate(Z.BK)); u['beast']=.62*sm(Z.KN[2]+.25,Z.BK[0]-.35,t)*.75+.6*sm(Z.BK[0]-.03,Z.BK[0]+.16,t)
    light(u,0,(.55,2.6,.9),TEAL*A(2.4,1,1)*.55,1); light(u,1,(-.85,1.75,-.45),W*.20,0); light(u,2,(0,2.2,-1.15),TEAL*.02,0); j=.022*s; q=(t-Z.CUT_U)/(end['under']-Z.CUT_U); cam=mix((-1.95,1.36,-.62),(-1.72,1.40,-.80),(t-a)/(Z.CUT_U-a)) if q<0 else mix((-.24,.92,2.35),(-.16,.90,2.75),q)
    u['fogd']=.10 if q<0 else .085
    if q>=0: light(u,0,(1.5,3.3,1.6),TEAL*A(2.4,1,1)*.55,1); light(u,1,(-1.3,1.5,1.2),W*.20,0); u['fogc']=A(.004,.040,.036)
    if q<0: light(u,1,(-1.0,2.05,-.95),W*.24,2)
    return u,cam+A(j*math.sin(t*71),j*math.cos(t*63),0),mix((0,1.40,-1.17),(0,1.41,-1.24),k) if q<0 else A(0,1.86,-1.4),52,world(u,u['wr']) if q<0 else world(u,A(0,1.5,0))
def s_walk(t):
    u=base(1); lake(u,t); u['mv']=A(-.42,.23,-.88); a=st['walk']; w=Z.W_WALK; k=(t-a)/(end['walk']-a); x=w.x(t)-w.x(a)-1.55; n=SAY['walk'][1]['t']; g=sm(n-.55,n+.40,t); yaw=math.pi/2-.42; d=A(math.sin(yaw),0,math.cos(yaw)); r=A(-1.1,0,-1.75)+d*(w.x(t)-w.x(a)); walk(u,t,w,r,yaw,(-.05*(1-g)+.10*g,.10,0)); u['fish']=1.+math.pi*.0; q=t*1.5; u['fishp']=A(.060*math.sin(q),-.005+.02*math.sin(t*2.1),.12); u['fish']=1.+(0 if math.cos(q)>0 else math.pi); u['tglow']=1.6; u['tint']=.7
    i=0; right=A(math.cos(yaw),0,-math.sin(yaw))
    for j in range(math.floor(w.ph(t))-8,math.floor(w.ph(t))+1):
        s=1 if j%2==0 else -1; p=A(-1.1,0,-1.75)+d*(w.S*(j+.42)-w.x(a))+right*s*.115; u['fp'][4*i:4*i+4]=(p[0],p[2],yaw,1.); i+=1
    u['nf']=i; hp=hw(u,(0,0,.2)); h=hw(u,(.082,.225,-.078)); hose(u,h+A(-.25,.30,-.15),h+A(-.65,-.5,-.35),A(r[0]-1.0,.03,r[2]-.75),A(r[0]-2.6,.03,r[2]-1.0)); drip(u,t); light(u,0,r+A(1.25,1.75,1.2),W*.62,2); light(u,1,r+A(.75,1.0,1.4),COLD*.22,0)
    far=r+A(1.05,1.05,3.30); near=hp+rotL(u,Hb(u)[2])*.82+A(.02,-.03,0); ta=mix(r+A(.12,.66,0),hw(u,(0,-.02,.1)),g); return u,mix(far,near,g),ta,46,mix(world(u,A(0,1.3,.1)),hp,g)
def bed(u,t,door=1.,moon=1.): u.update(mc=COLD*2.3*moon,md=A(.10,.50,-.86),au=A(.034,.044,.072),ad=A(.016,.020,.028),fogc=A(.006,.010,.016),fogd=.035,ray=.010*moon,glow=.006); light(u,0,(-.75,1.75,-3.7),A(.55,1.05,1.15)*2.6*door,2)
FPT=[(-.60+.13*(1 if i%2 else -1)+.045*i,-2.05+.33*i,.10+.05*(i%2),1) for i in range(8)]
def prints(u,t):
    for i,(p,x) in enumerate(zip(FPT,Z.STEPS)): u['fp'][4*i:4*i+4]=(p[0],p[1],p[2],sm(x-.02,x+.07,t))
    u['nf']=8
def s_foot(t):
    u=base(3); bed(u,t,1.35); u['bedon']=1.; prints(u,t); a=st['foot']; k=(t-a)/(end['foot']-a); 
    for i,(p,x) in enumerate(zip(FPT,Z.STEPS)):
        for j in range(4):
            q=t-x-.03*j
            if 0<q<.34: an=j*1.7+i; u['drops'].append((A(p[0]+math.sin(an)*(.06+.5*q),.01+1.5*q-4.9*q*q,p[1]+math.cos(an)*(.06+.5*q)),.0045))
    light(u,1,(-.9,1.5,1.0),COLD*.16,0); light(u,2,(.4,.9,1.4),W*.05,0); return u,mix((-.62,1.22,1.85),(-.50,1.12,1.62),k),mix((-.02,.02,-.95),(.10,.0,-.40),k),60,A(-.3,0,mix([-1.6],[.0],k)[0])
def s_over(t):
    u=base(3); bed(u,t,1.5); u['bedon']=1.; prints(u,99); a=st['over']; k=(t-a)/(end['over']-a); r=sm(word(SAY['over'][0],'found')-.1,word(SAY['over'][0],'size'),t); yaw=.78; ln=.16+.20*k
    body(u,t,(.16,0,.36),yaw,ln,.02*math.sin(t*1.3),0,(.03,.16+.18*k,.16*sm(a+.3,a+1.1,t)),mix((.36,1.05,.25),(.06,1.22,.64),r),mix((-.36,1.05,.25),(-.40,1.10,.35),r),.04,.2); u['fish']=1.; q=t*1.3; u['fishp']=A(.06*math.sin(q),-.02,.12); u['fish']=1.+(0 if math.cos(q)>0 else math.pi); u['tglow']=1.5; u['wet']=.42; drip(u,t); hose(u,world(u,(.2,2.3,-.6)),(-.4,2.2,-.9),(-.62,1.4,-2.2),(-.62,.6,-3.0))
    light(u,1,(.35,1.15,1.45),W*.17,2); light(u,2,(-1.35,1.7,-.9),COLD*.42,0); return u,mix((1.02,.98,1.55),(.99,1.00,1.48),k),mix((.30,1.42,.55),(.33,1.42,.60),k),56,hw(u,(0,0,.2))
def me(u,t,back=0.,eye=1.,mouth=0.,yaw=0.,nod=0.): u['face']=1; u['eye']=eye; u['mouth']=mouth; u['ft']=A(math.pi*back+yaw,nod,.05*math.sin(t*.9))
def goldfish(u,t): q=t*1.2; u['fishp']=A(.078*math.sin(q),-.088+.006*math.sin(t*2.1),.124); u['fish']=1.+(0 if math.cos(q)>0 else math.pi)
def s_glass(t):
    u=base(3); bed(u,t,1.2,.9); a=st['glass']; k=(t-a)/(end['glass']-a); T=Z.TURN; tr=snap(t,T,7.5,.42); s=max([math.exp(-max(0,t-x)*13)*(t>=x) for x in Z.TAP]); body(u,t,(0,0,-.55),0,.05,.012*math.sin(t*1.1),0,(.0,.03+.02*s,.03*math.sin(t*.7))); me(u,t,1-tr,1.1*sm(T+.10,T+.30,t),.12*sm(T+.4,T+.9,t),.05*math.sin(t*1.5),.02); u['tglow']=1.+.45*sm(T,T+.3,t); goldfish(u,t); drip(u,t); hose(u,(.25,2.35,-.75),(.5,2.2,-1.3),(-.3,1.8,-2.3),(-.62,.8,-3.0))
    P=A(.030,1.605,-.205); rest=A(.16,1.40,.02); q=sm(a+.15,Z.TAP[0]-.22,t); out=sm(Z.TAP[2]+.12,Z.TAP[2]+.55,t); w=mix(rest+A(.1,-.25,.12),P+A(.012,-.02,.105),q)
    for x in Z.TAP: b=max(0,1-abs(t-x)/.13); w=w+(P-(P+A(.012,-.02,.105)))*(b*b*(3-2*b))
    w=w+A(.20,-.40,.20)*out; u.update(pov=1. if t<Z.TAP[2]+.6 else 0.,pb=w,pa=w+mix((.17,-.27,.30),(.13,-.24,.32),q),pg=1.)
    light(u,1,(-.55,1.92,.30),W*.17,2); light(u,2,(.55,1.55,.55),A(.9,.85,.8)*.022,0); return u,mix((.02,1.67,.40),(.005,1.645,.13),sm(a,end['glass'],t)),mix((0,1.62,-.4),(0,1.635,-.4),k),50,hw(u,(0,0,.17))
def s_yours(t):
    a=st['yours']; c=Z.CUT_Y; s=max([math.exp(-max(0,t-x)*9)*(t>=x) for x in Z.POUND])
    if t<c:
        u=base(3); bed(u,t,1.2,.9); k=(t-a)/(c-a); body(u,t,(0,0,-.55),0,.05,0,0,(0,.03,0)); fl=sm(a+.10,a+.16,t); on=1. if math.sin((t-a)*70)>0 and t<a+.42 else 0.; hm=1. if t>a+.10 else 0.; me(u,t,0,1.15*(1-fl)+.7*on*fl*(t<a+.40),.16+.10*k+.05*math.sin(t*17)*hm,.05*math.sin(t*9)*hm,.02); u['hum']=0. if on and t<a+.40 else hm; u['fish']=1.; u['fishp']=A(-.078+.006*math.sin(t*3),-.030+.012*math.sin(t*2),.075); q=sm(a-.1,a+.55,t); z=.168-.05*(1-q); hand_in(u,0,(.050,-.034-.08*(1-q),z-.010),(.070,-.20,z-.034),.02); u['tglow']=1.5-.5*fl+.25*math.sin(t*31)*fl*(t<a+.5); drip(u,t); light(u,1,(-.55,1.92,.30),W*.20,2); light(u,2,(.55,1.55,.55),A(.9,.85,.8)*.05,0)
        return u,mix((.005,1.645,.10),(.0,1.64,.02),k),A(0,1.632,-.4),50,hw(u,(0,0,.15))
    u=base(4); bed(u,t,1.7,1.5); u['bedon']=2.; prints(u,99); k=(t-c)/(end['yours']-c); body(u,t,(.72,0,-1.55),.08,.0,0,0,(0,-.0,0)); u['hr']=A(0,.30,0); u['tglow']=.42+.25*s; u['tint']=1.; u['crack']=.75*sum((t>x)/6 for x in Z.POUND)
    for i,x0 in ((0,Z.POUND[0::2]),(1,Z.POUND[1::2])):
        p=max(max(0,1-abs(t-x)/.15) for x in x0); p=p*p*(3-2*p); g=1 if i==0 else -1; hand_in(u,i,(g*.052,-.058+.016*p,.098+.052*p),(g*.085,-.165,-.015),.95)
    j=.0035*s; q=t*1.4; u['fish']=0.; light(u,1,(.35,2.1,.1),COLD*1.3,2); light(u,2,(1.3,1.2,1.75),W*.10,0); cam=hw(u,(.0+j*math.sin(t*80),.030+j*math.cos(t*70),-.128+.010*k)); return u,cam,hw(u,(.0,-.022,.2)),70,hw(u,(0,0,.6))
def s_end(t):
    a=st['end']; k=(t-a)/(Z.J-a); s=max([math.exp(-max(0,t-x)*10)*(t>=x) for x in Z.RAP]); u=base(3); j=t-Z.J; lu=0 if j<0 else 1-math.exp(-j*19)*math.cos(j*17); q=sm(word(Z.EN,'he knocks')-.55,Z.RAP[0]-.20,t); bed(u,t,1.1*(1-.35*k),.9); cam=A(.0,1.50,.70)
    w=mix((.38,1.02,.10),(.085,1.45,.47),q)
    for x in Z.RAP: b=max(0,1-abs(t-x)/.15); b=b*b*(3-2*b); w=w+A(-.020,.012,.075)*b
    if j>=0: w=mix(w,(.34,1.45,.40),min(1,lu))
    root=A(0,-.02*k,-.62+.42*sm(0,.85,k)+.22*max(0,lu)); body(u,t,root,0,.10+.10*k+.10*max(0,lu),.02*math.sin(t*1.2),0,(.04*math.sin(t*.8)*(j<0),.10+.08*k-.12*max(0,min(1,lu)),.15*sm(a+.6,a+2.,t)*(j<0)+(.03*math.sin(t*83) if j>=0 else 0)),w,(-.40,1.05,.16),1. if j<0 else .2,.2)
    me(u,t,0,.8+.4*k-.25*(j>=0),.10+.12*k+(.9*min(1,max(0,lu)) if j>=0 else 0),.04*math.sin(t*1.3),.05); u['tglow']=1.2+.7*(j>=0); u['wet']=.5; u['fish']=1.+(j>=0)*1.; u['fishp']=A(-.072+.012*math.sin(t*1.3),.040+.010*math.sin(t*2),.095); drip(u,t); hose(u,world(u,(.25,2.35,-.35)),(.5,2.3,-1.3),(-.3,1.8,-2.3),(-.62,.8,-3.0))
    if j>=0: hand_in(u,0,(.062,-.052,.158),(.080,-.20,.124),.02); hand_in(u,1,(-.062,-.052,.158),(-.080,-.20,.124),.02); u['crack']=1.
    light(u,1,(-.50,1.80,.55),W*.20*(1-.35*k),2); light(u,2,(.6,1.3,.75),A(.9,.85,.8)*.05,0); J2=.012*s+(.022*math.exp(-j*5) if j>=0 else 0); look=mix(A(.0,1.50,-.4),hw(u,(0,-.01,.1)),1 if j>=0 else .55); u['lens']=sum(1. for x in Z.RAP if t>=x)+2*(j>=0)
    return u,cam+A(J2*math.sin(t*97),J2*math.cos(t*83),0),look,50,hw(u,(0,0,.17)) if j>=0 else mix(hw(u,(0,0,.17)),world(u,u['wr']),.25*q)

def CAM(sc,t,ro,ta,fov):
    ro=np.array(ro,float); ta=np.array(ta,float)
    if sc=='hook': ro+=A(.10,-.14,-.02); ta+=A(-.13,.0,0)
    elif sc=='who': ro+=A(-.18,-.42,-.15); ta+=A(.0,.06,0)
    elif sc=='sign' and t<Z.CUT_S: ro+=A(.62,-.45,-.10)
    elif sc=='walk':
        n=SAY['walk'][1]['t']; q=1-sm(n-.55,n+.10,t); ro+=A(-.12,-.72,-.55)*q; ta+=A(.10,.16,0)*q
    elif sc=='over': ro+=A(-.05,-.16,0); ta+=A(.05,.03,0)
    elif sc=='glass': ta+=A(-.05,0,0)*(1-sm(Z.TAP[2],Z.TURN,t))
    elif sc=='end' and t<Z.J: ro+=A(.10,-.12,-.05); ta+=A(-.08,.0,0)
    return ro,ta,fov
def rv(t):
    # reveal: black water in the hall. two knocks. a green light comes on inside the helmet as he rises out of it
    u=base(0); H=3.1; on=sm(1.7,1.85,t)*(.55+.45*(math.sin(t*41)>-.2))*(t<2.2)+(t>=2.2)*1.; up=sm(1.5,H,t); flood(u,t,.10+.95*sm(1.7,H,t)); y=-1.28*(1-up); body(u,t,(0,y,-1.1),0,.10*(1-up)+.03,.03*math.sin(t*1.3),0,(.0,.42*(1-up)+.02,.10*sm(H+.6,H+1.4,t)),gr=.15,gl=.15); u['tglow']=.02+1.25*on; q=t*1.2; u['fishp']=A(.07*math.sin(q),-.03,.13); u['fish']=1.+(0 if math.cos(q)>0 else math.pi)
    u['face']=1; u['ft']=A(math.pi,.03,0); hose(u,(.25,2.35+y*.3,-1.4),(.55,2.25,-1.6),(.62,2.9,-2.4)); drip(u,t,floor=.4); h=hw(u,(0,0,.17)); g=(t>=H); light(u,1,h+A(-.75,.55,.95),W*(.40*g),2); light(u,2,h+A(.8,-.1,.6),TEAL*.10*on,0); s=.02*math.exp(-max(0,t-H)*7)*g; k=(t-H)/2.4
    if t<H: return u,mix((.35,.62,1.05),(.12,.80,.75),sm(0,H,t)),mix((0,.72,-1.2),(0,1.45,-1.1),sm(.8,H,t)),46,h
    return u,mix((.55,.98,.55),(.42,1.12,.25),k)+A(s*math.sin(t*80),s*math.cos(t*70),0),mix((.02,1.38,-1.1),(.02,1.46,-1.1),k),48,h
def shot(t):
    sc='rv' if t>=100 else [s for s in order if st[s]<=t+1e-6][-1]; u,ro,ta,fov,foc=globals()['s_'+sc](t) if sc!='rv' else rv(t-100); ro,ta,fov=CAM(sc,t,ro,ta,fov); n=lambda a,f:math.sin(t*f+a)*.6+math.sin(t*f*2.3+a*3)*.4; h=.0035 if u['sc']!=4 else .0006; ro=ro+h*A(n(0,1.1),n(2,1.4),0); ta=ta+h*A(n(4,1.7),n(6,1.3),0)
    u.update(ro=ro,ta=ta,fov=math.radians(fov),time=t); lp=np.zeros(9); lc=np.zeros(9); lf=np.zeros(3)
    for i,(p,c,f) in u.get('L',{}).items(): lp[3*i:3*i+3]=p; lc[3*i:3*i+3]=c; lf[i]=f
    u.update(lp=lp,lc=lc,lflag=lf); v=[]
    for n_,k in F: x=np.ravel(np.asarray(u[n_],float)); assert len(x)==k,(sc,n_,len(x),k); v.append(x)
    return sc,np.concatenate(v).astype('f4'),ro,ta,math.radians(fov),float(np.linalg.norm(foc-ro)),u
