import numpy as np, math
from fields import F
A=lambda *a:np.array(a,float); W=A(1.,.50,.155); COLD=A(.58,.80,1.10); TEAL=A(.62,1.,.98)
sm=lambda a,b,x:(lambda u:u*u*(3-2*u))(min(1,max(0,(x-a)/(b-a))))
def mix(a,b,k): return np.asarray(a,float)*(1-k)+np.asarray(b,float)*k
def ik(a,b,l0,l1,pole):
    d=b-a; L=np.linalg.norm(d); m=min(L,(l0+l1)*.998); d=d/(L+1e-9); b=a+d*m; x=(l0*l0-l1*l1+m*m)/(2*m); h=math.sqrt(max(l0*l0-x*x,1e-6)); p=pole-d*np.dot(pole,d); return a+d*x+p/(np.linalg.norm(p)+1e-9)*h,b
def snap(t,t0,f=9,z=.32):
    u=t-t0; return 0. if u<=0 else 1-math.exp(-u*f)*math.cos(u*f*1.9*(1-z))
def bez(*c,n=10):
    c=[np.asarray(x,float) for x in c]; o=[]
    for q in np.linspace(0,1,n):
        p=c
        while len(p)>1: p=[p[i]*(1-q)+p[i+1]*q for i in range(len(p)-1)]
        o.append(p[0])
    return np.array(o)
def base(sc):
    u={n:(np.zeros(k) if k>1 else 0.) for n,k in F}; u.update(sc=sc,scl=1.,exp=1.,lamps=1.,frz=1.,moonvis=1.,mv=A(.10,.27,-.95),md=A(-.30,.46,-.84),glow=.004,fogd=.03,lit=np.ones(16),signp=A(0,0,-.55),cape=A(0,.1,.6),lsz=0.,snow=0.,ap=8.,gain=2.3,pbl=0.,mask=0.); return u
def light(u,i,pos,col,flag=0): u.setdefault('L',{})[i]=(np.asarray(pos,float),np.asarray(col,float),flag)
def out(u,frost=0,gnd=1.): u.update(sc=1,gnd=gnd,mc=COLD*1.10,au=A(.050,.072,.112),ad=A(.020,.030,.045),fogc=A(.010,.016,.026)*(1+2*frost),fogd=.045+.04*frost,glow=.004,snow=1.,gain=2.2)
def world(u,p):
    p=np.asarray(p,float)*u['scl']; c,s=math.cos(u['yaw']),math.sin(u['yaw']); return u['root']+A(p[0]*c+p[2]*s,p[1],-p[0]*s+p[2]*c)
def local(u,w):
    p=(np.asarray(w,float)-u['root'])/u['scl']; c,s=math.cos(u['yaw']),math.sin(u['yaw']); return A(p[0]*c-p[2]*s,p[1],p[0]*s+p[2]*c)
SK=1.72 # the Sentry stands about 3.6 m tall
class March:
    """stiff legs, three clicks to every step. step k lands at t0+k*P"""
    def __init__(s,t0,P=.95,S=.62): s.t0=t0;s.P=P;s.S=S
    def ph(s,t): return (t-s.t0)/s.P
    def x(s,t): p=s.ph(t); f=p%1; k=math.floor(p); e=(sm(0,.30,f)+sm(.33,.62,f)+sm(.66,.97,f))/3; return s.S*(k+.35*f+.65*e)
    def foot(s,t,w):
        p=s.ph(t); k=2*math.floor((p-w)/2)+w; q=p-k; X=lambda j:s.S*(j+.5)
        if q<=1.0: return X(k)-s.x(t),0.,0.
        v=q-1.0; e=(sm(0,.30,v)+sm(.33,.62,v)+sm(.66,.94,v))/3; return X(k)+(X(k+2)-X(k))*e-s.x(t),.16*math.sin(math.pi*min(1,v))**.8,-.35*math.sin(math.pi*v)
def sentry(u,t,root,yaw,m=None,eye=1.,hr=(0,0,0),lean=0.,axe='rest',cape=.12,key=None,R=None,Lh=None,scl=SK,squat=0.):
    b=.004*math.sin(t*1.6); u.update(who=1,scl=scl,root=np.asarray(root,float),yaw=yaw,eye=eye,hr=np.asarray(hr,float),gr=1.,gl=.75,hasp=1.)
    sh=0.;tw=0.;f=0.
    if m: p=m.ph(t); f=p%1; s=1 if math.floor(p)%2==0 else -1; sh=.030*s*math.sin(math.pi*sm(0,1,f)); tw=.30*math.cos(math.pi*p); b+=-.022*math.exp(-f*10)*(1-math.exp(-f*60)); feet=[m.foot(t,0),m.foot(t,1)]
    else: feet=[(.03,0.,0.),(-.02,0.,0.)]
    S=1/scl if m else 1; hy=.80+b-squat; u['hip']=A(sh,hy,0); u['chest']=A(sh*.8,hy+.40,lean*.4); u['neck']=A(sh*.8,hy+.565,lean*.6); u['head']=A(sh*.8,hy+.665,lean*.8+.02)
    for q,s,ft in (('r',1,feet[0]),('l',-1,feet[1])):
        hj=u['hip']+A(s*.085,-.05,0); an=A(s*.105,.112+ft[1],ft[0]*S if m else ft[0]); k,a=ik(hj,an,.345,.345,A(s*.1,0,1)); u['k'+q],u['a'+q],u['p'+q]=k,a,ft[2]
    ang=(math.floor(t/.32)+sm(0,.45,(t/.32)%1))*math.pi/3 if key is None else key; u['key']=ang
    if axe=='rest': rh=A(.36+sh,.98,.20) if R is None else np.asarray(R,float); u['pa']=A(rh[0]+.01,.02,rh[2]+.02); u['pb']=A(rh[0]-.0,1.58,rh[2]-.02)
    elif axe=='carry': rh=A(.30+sh,.88,.20+.02*tw); u['pa']=rh+A(.02,-.42,.16); u['pb']=rh+A(.06,.98,-.26)
    else: rh=np.asarray(R,float); u['pa'],u['pb']=axe
    lh=A(-.33+sh,.74+b,.02+.26*tw) if Lh is None else np.asarray(Lh,float)
    for q,s,w,pl in (('r',1,rh,A(.6,-.8,-.5)),('l',-1,lh,A(-.6,-.5,-.6))):
        a=u['chest']+A(s*.262,.085,0); e,w2=ik(a,w,.27,.27,pl); u['s'+q],u['e'+q],u['w'+q]=a,e,w2
    u['cape']=A(-sh*1.2,cape,1.)
    h=world(u,u['head']+A(0,.02,.13)); return h
class Tip:
    """Old Wick: tips forward, the lantern swings ahead, then three quick steps catch him"""
    FR=(.50,.66,.82); SW=.15
    def __init__(s,t0,P=1.5,D=.95,stop=1e9): s.t0=t0;s.P=P;s.D=D;s.stop=stop
    def ph(s,t): return (min(t,s.stop)-s.t0)/s.P
    def x(s,t): p=s.ph(t); return s.D*(p-.085*math.sin(2*math.pi*(p-.12)))
    def lean(s,t): f=s.ph(t)%1; return sm(0,.48,f)*(1-sm(.60,.98,f))
    def feet(s,t):
        r=[]; k0=math.floor(s.ph(t))-3; pl=[(s.t0+(k+f+s.SW)*s.P,(k*3+j)%2) for k in range(k0,k0+7) for j,f in enumerate(s.FR)]
        for w in (0,1):
            q=[p[0] for p in pl if p[1]==w]; pr=[a for a in q if a<=t][-1]; nx=[a for a in q if a>t][0]; X=lambda a:s.x(a)+.10; d=s.SW*s.P*1.25; v=min(1,max(0,(t-(nx-d))/d)) if nx<s.stop+.4 else 0; e=v*v*(3-2*v); r.append((X(pr)+(X(nx)-X(pr))*e-s.x(t),.09*math.sin(math.pi*v)))
        return r
def wick(u,t,root,yaw,m=None,eye=1.,hr=(0,0,0),lean=0.,lift=0.,mode=0,mouth=0.,lsz=1.25,gaze=None,R=None,scl=1.12,bright=1.,hx=.20):
    b=.004*math.sin(t*1.7); u.update(who=3,scl=scl,root=np.asarray(root,float),yaw=yaw,eye=eye,hr=np.asarray(hr,float),mouth=mouth,hasp=1.,lsz=lsz,lmode=mode,gl=1.)
    sw=.10*math.sin(t*1.9); ln=lean; feet=[(.06,0.),(-.05,0.)]; bob=0.
    if m: L=m.lean(t); ln=.08+.23*L; sw=.34*math.sin(2*math.pi*(m.ph(t)-.22)); feet=m.feet(t); bob=-.05*L+.012*math.sin(m.ph(t)*6*math.pi)
    hy=.72+bob; u['hip']=A(0,hy,-.03+ln*.10); u['chest']=A(0,1.12+b+bob-.10*ln,-.02+ln*.48); u['neck']=u['chest']; u['head']=u['chest']+A(0,.045-.16*ln,.345+.05*ln); u['hem']=A(0,0,-.05-(.05*ln if not m else .10*math.sin(2*math.pi*(m.ph(t)-.4))))
    for q,s,f in (('r',1,feet[0]),('l',-1,feet[1])): u['a'+q]=A(s*.085,.062+f[1]/scl,f[0]/scl)
    rh=(u['chest']+A(hx,-.02+lift,math.sqrt(max(.05,.40-(hx-.13)**2))+.06*sw)) if R is None else np.asarray(R,float); ca=(m.ph(t)+.12)%1 if m else .2; cz=.34+(.0 if not m else .34*(1-ca)-.10); lh=A(-.27,.80+bob*.5,max(.25,cz*.9+.10))
    for q,s,w,pl in (('r',1,rh,A(.5,-1,-.1)),('l',-1,lh,A(-1,-.5,-.3))):
        a=u['chest']+A(s*.185,-.03,.10); e,w2=ik(a,w,.30,.32,pl); u['s'+q],u['e'+q],u['w'+q]=a,e,w2
    u['pb']=u['wl']+A(0,.045,.0); u['pa']=A(-.27,.0,cz+.10); 
    hd=world(u,u['wr']+A(0,-.030,.085)); u['lan']=hd+A(0,-.225*lsz,0); a=sw*.9; u['lsw']=A(a*.9,.12*math.sin(t*2.7),0); u['lyaw']=yaw
    # where the flame really is after the swing
    ce,se=math.cos(yaw),math.sin(yaw); off=A(se,0,ce)*(math.sin(a*.9)*.20*lsz); lp=u['lan']+off+A(0,.0,0); u['gaze']=lp+A(0,0,3) if gaze is None else np.asarray(gaze,float)
    fl=bright*(1+.07*math.sin(t*11)+.05*math.sin(t*17.3)+.03*math.sin(t*31)); light(u,0,lp,W*.62*fl,0); u['flame']=lsz*.92*(1 if mode<.5 and bright>.02 else 0); u['lpos']=lp; return world(u,u['head']+A(0,.0,.13))
def kid(u,t,root,yaw,HR,HL,hr=(0,0,0),eye=1.,mouth=0.,crouch=0.,look=(0,0),scl=1.12,dr=(0,-.35,1),dl=(0,-.35,1),nr=(0,-1,-.2),nl=(0,-1,-.2),gr=.25,gl=.25,bulge=.30,legs=1.,feet=None):
    b=.004*math.sin(t*2.0); hy=.42-.24*crouch; u.update(who=2,scl=scl,root=np.asarray(root,float),yaw=yaw,eye=eye,mouth=mouth,look=A(*look),hr=np.asarray(hr,float),gr=gr,gl=gl,hip=A(0,hy,-.02),chest=A(0,hy+.27+b,.03+.10*crouch),neck=A(0,hy+.39+b,.05+.15*crouch),head=A(0,hy+.515+b,.075+.20*crouch))
    for q,s in (('r',1),('l',-1)):
        hj=u['hip']+A(s*.06,-.03,0); f=A(s*.085,.05,.03+.10*crouch) if feet is None else np.asarray(feet[0 if s>0 else 1],float); k,a=ik(hj,f,.19,.19,A(s*.7,.2,1)); u['k'+q],u['a'+q]=k,a
    up=A(0,1,0)
    for i,(s,H,D,N) in enumerate(((1,HR,dr,nr),(-1,HL,dl,nl))):
        S0=world(u,u['chest']+A(s*.115,.045,.0)); H=np.asarray(H,float); D=np.asarray(D,float)/np.linalg.norm(D); mid=(S0+H)/2; side=world(u,A(s,0,0))-world(u,A(0,0,0)); side/=np.linalg.norm(side); L=np.linalg.norm(H-S0)
        c1=S0+side*bulge*.62*min(1,L)+A(0,.10*L,0); c2=mid+side*bulge*min(1,L)+up*(.42*bulge*L); c3=H-D*.30*min(1,L)+up*.05; u['th'][30*i:30*i+30]=bez(S0,c1,c2,c3,H).ravel(); u['hd'][6*i:6*i+6]=(*D,*N)
    return world(u,u['head']+A(0,.01,.10))
def pack(u,ro,ta,fov,t,foc,shake=1.):
    n=lambda a,f:math.sin(t*f+a)*.6+math.sin(t*f*2.3+a*3)*.4; h=.0035*shake; ro=np.asarray(ro,float)+h*A(n(0,1.1),n(2,1.4),0); ta=np.asarray(ta,float)+h*A(n(4,1.7),n(6,1.3),0); u.update(ro=ro,ta=ta,fov=math.radians(fov),time=t); lp=np.zeros(9); lc=np.zeros(9); lf=np.zeros(3)
    for i,(p,c,f) in u.get('L',{}).items(): lp[3*i:3*i+3]=p; lc[3*i:3*i+3]=c; lf[i]=f
    u.update(lp=lp,lc=lc,lflag=lf); v=[]
    for n_,k in F: x=np.ravel(np.asarray(u[n_],float)); assert len(x)==k,(n_,len(x),k); v.append(x)
    return np.concatenate(v).astype('f4'),ro,ta,math.radians(fov),float(np.linalg.norm(np.asarray(foc,float)-ro)),u
