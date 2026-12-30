"""Hollow Hank, film look. Every pose, camera and light, on the narrator's clock (steps.py)."""
import numpy as np, math
from fields import F
import steps as Z
from steps import sm,word,SAY,st,end,order,TOT
FPS=30; A=lambda *a:np.array(a,float); W=A(1.,.56,.22); COLD=A(.55,.78,1.10); SUN=A(1.,.46,.13); P2=A(1.25,0,.55)
def mix(a,b,k): return np.asarray(a,float)*(1-k)+np.asarray(b,float)*k
def ik(a,b,l0,l1,pole):
    d=b-a; L=np.linalg.norm(d); m=min(L,(l0+l1)*.998); d=d/L; b=a+d*m; x=(l0*l0-l1*l1+m*m)/(2*m); h=math.sqrt(max(l0*l0-x*x,1e-6)); p=pole-d*np.dot(pole,d); return a+d*x+p/np.linalg.norm(p)*h,b
def snap(t,t0,f=9,z=.32):
    u=t-t0; return 0. if u<=0 else 1-math.exp(-u*f)*math.cos(u*f*1.9*(1-z))
FULL=((-.150,-.03,0),)
def base(sc):
    u={n:(np.zeros(k) if k>1 else 0.) for n,k in F}; u.update(sc=sc,glow=.006,fogd=.03,exp=1.,mv=A(0,.13,-.99),md=A(-.10,.30,-.95),sunvis=1.,up=A(0,1,0),hip=A(0,.92,0),eyes=1.,p2=P2.copy(),jp=P2+A(0,1.725,-.02),dust=1.); return u
def light(u,i,pos,col,flag=0): u.setdefault('L',{})[i]=(np.asarray(pos,float),np.asarray(col,float),flag)
def rotL(u,p): c,s=math.cos(u['yaw']),math.sin(u['yaw']); p=np.asarray(p,float); return A(p[0]*c+p[2]*s,p[1],-p[0]*s+p[2]*c)
def world(u,p): return u['root']+rotL(u,p)
def head(u,p=(0,0,0)):
    a,b,g=u['hr']; X,Y,Q=A(math.cos(a),0,-math.sin(a)),A(0,1,0),A(math.sin(a),0,math.cos(a)); Y2=Y*math.cos(b)+Q*math.sin(b); Z2=Q*math.cos(b)-Y*math.sin(b); return world(u,u['hip']+u['up']/np.linalg.norm(u['up'])*.715+(X*math.cos(g)+Y2*math.sin(g))*p[0]+(Y2*math.cos(g)-X*math.sin(g))*p[1]+Z2*p[2])
def body(u,t,root,yaw,lean=0.,side=0.,hy=0.,hr=(0,0,0),wr=None,wl=None,gr=.25,gl=.25,tw=0.,feet=None,roll=0.,sk=None,fwd=(0,0)):
    b=.004*math.sin(t*1.7); u.update(show=1.,root=np.asarray(root,float),yaw=yaw,hip=A(side,.93+hy+b,0),up=A(roll,1,lean),tw=tw,hr=np.asarray(hr,float),gr=gr,gl=gl,sk=np.asarray(sk if sk is not None else (0,0,.0),float))
    up=u['up']/np.linalg.norm(u['up']); tx=np.cross(up,A(math.sin(tw),0,math.cos(tw))); tx/=np.linalg.norm(tx); fz=np.cross(tx,up)
    for q,s,w,fd in (('r',1,wr,fwd[0]),('l',-1,wl,fwd[1])):
        S=u['hip']+tx*s*.150+up*.425
        if w is None: w=S+tx*s*.585+fz*fd+A(0,.010*math.sin(t*1.3+s*2),0)
        e,w2=ik(S,np.asarray(w,float),.30,.30,A(0,-1.,-.2)); u['e'+q],u['w'+q]=e,w2
    for q,s,f in (('r',1,(feet or [(.05,0,0),(-.05,0,0)])[0]),('l',-1,(feet or [(.05,0,0),(-.05,0,0)])[1])):
        hj=u['hip']+A(s*.085,-.03,0); an=A(s*(.095 if len(f)<4 else f[3]),.095+f[1],f[0]-.02); k,a=ik(hj,an,.42,.42,A(s*.25,0,-1)); u['k'+q],u['a'+q],u['p'+q]=k,a,f[2]
def walk(u,t,w,root,yaw,hr=(0,0,0),lean0=.03,**k):
    p=w.ph(t); f=p%1; s=1 if math.floor(p)%2==0 else -1; y=w.y(t); y1=w.y(t-.10); rk=s*math.sin(math.pi*sm(-.1,1.1,f)); pl=p-.22; f2=pl%1; rl=(1 if math.floor(pl)%2==0 else -1)*math.sin(math.pi*f2)
    fl=[w.foot(t,0),w.foot(t,1)]; body(u,t,root,yaw,lean0+.09*math.sin(2*math.pi*(f-.15)),.055*rk,y,(hr[0]+.16*rl,hr[1]+.10*math.sin(2*math.pi*(f-.30))-.03,hr[2]-.30*rl),gr=.45+.2*math.sin(2*math.pi*f),gl=.45-.2*math.sin(2*math.pi*f),tw=.10*rk,feet=fl,roll=.17*rk,sk=(-.05*rl,0,-.05-.05*math.sin(2*math.pi*(f-.2))),**k); u['hat']=.12*rl
def corn(u,rows):
    c=np.zeros(98)
    for i,r in enumerate(rows[:14]): c[7*i:7*i+7]=r
    u['cp']=c; u['ncp']=float(len(rows))
def zr(z,lo=-30,hi=30,H=2.3,y0=-.1,s=None): return (0,z,lo,hi,H,abs(z)*3.7+lo if s is None else s,y0)
def xr(x,lo=-30,hi=30,H=2.3,y0=-.1): return (1,x,lo,hi,H,abs(x)*5.1+(x>0)*2,y0)
BACK=[zr(-2.5,H=1.55),zr(-3.3,H=1.75),zr(-4.3,H=1.9),zr(-5.6,H=2.05),zr(-7.4,H=2.2),zr(-10.5,H=2.5),zr(-16,H=2.9)]
def dusk(u,k=1.,front=1.):
    u.update(mc=SUN*2.4*k,md=A(-.16,.26,-.95),au=A(.085,.038,.040),ad=A(.060,.026,.014),fogc=A(.02,.006,.002),fogd=.029,glow=.003,posts=1.,birds=1.)
def night(u,k=1.): u.update(mc=COLD*1.15*k,md=A(.34,.42,-.84),mv=A(.10,.27,-.95),au=A(.050,.068,.105),ad=A(.020,.028,.042),fogc=A(.006,.010,.018),fogd=.060,glow=.004)
def jk(u,fill,out,g=.3,hood=1.,hp=0.,lift=0.):
    """the jacket on the second post. out: 0 sleeves hang, 1 sleeves along the bar"""
    u.update(jk=1.,jfill=fill,jh=hood,jhp=hp,jg=g); t=u['T']
    for q,s in (('r',1),('l',-1)):
        S=A(s*.15,-.04,0); a=(1-sm(0,1,out))*1.42+.03*math.sin(t*1.4+s)*(1-out)+lift*(s<0); d=A(s*math.cos(a),-math.sin(a),.05*(1-out)); a2=a+.10*(1-out); d2=A(s*math.cos(a2),-math.sin(a2),.10*(1-out)); u['je'+q]=S+d*.28; u['jw'+q]=S+d*.28+d2*.27
def crow(u,p,yaw,h=0.,flap=0.): u.update(crw=1.,crp=np.asarray(p,float),cryaw=yaw,crh=h,crf=flap)
hop=lambda t:1.1*math.copysign(min(1,abs(2.2*math.sin(t*1.9))),math.sin(t*1.9))*.5+.25*math.sin(t*.7)
HANG=[(.03,.02,.45),(-.02,-.03,.55)]
def onpost(u,t,hr=(0,0,0),dy=0.,feet=None,g=(.25,.25),**k): body(u,t,(0,.335+dy,0),0,.0,0,0,hr,gr=g[0],gl=g[1],feet=feet or [(.02+.02*math.sin(t*1.1),.0,.55),(-.01+.02*math.sin(t*1.1+1),.0,.60)],**k)
# ---------------------------------------------------------------- scenes: uniforms, camera, target, field of view, focus point
def s_hook(t):
    u=base(0); u['T']=t; dusk(u); corn(u,BACK); k=t/end['hook']; s=snap(t,Z.LOOK,11,.45); onpost(u,t,(mix(.75,.08,s),mix(-.18,.03,s),mix(.10,-.24,s)-.02*math.sin(t*2))); u['eyes']=.5+.8*sm(Z.LOOK,Z.LOOK+.15,t); q=sm(1.55,2.75,t); tw=math.exp(-max(0,t-Z.TWITCH)*5)*(t>Z.TWITCH)*math.sin((t-Z.TWITCH)*34); jk(u,.28,0.,hp=.55); rs=sm(Z.TWITCH-.02,Z.TWITCH+.12,t)*(1-.75*sm(Z.TWITCH+.35,Z.TWITCH+.75,t)); u['jwl']=u['jwl']+A(-.20*rs-.02*tw,.15*rs+.02*tw,.06*rs); u['jel']=u['jel']+A(-.075*rs,.035*rs,.01*rs)
    crow(u,(-.52,1.79,.0),.5,hop(t)); hd=head(u,(0,.03,0)); c0=mix((.22,1.98,1.02),(.20,1.97,.92),sm(0,1.6,t)); c1=A(1.02,1.60,2.42)+A(.03,.0,-.18)*sm(2.4,4.6,t); light(u,0,mix((-.5,1.75,1.25),(.6,1.7,1.9),q),W*mix([.42],[.95],q)[0],0); light(u,1,(.8,2.3,.9),COLD*.10,0)
    return u,mix(c0,c1,q),mix(hd+A(.035,.02,0),(1.17,1.50,.4),q),mix([47],[46],q)[0],mix(hd+A(0,0,.12),P2+A(0,1.5,.1),q)
def s_who(t):
    u=base(0); u['T']=t; dusk(u); corn(u,BACK+[zr(1.6,-4,-.62,H=.95,y0=-.25,s=3),zr(1.75,.95,4,H=1.0,y0=-.25,s=8)]); k=(t-st['who'])/(end['who']-st['who']); onpost(u,t,(.05*math.sin(t*.8),.02,-.23+.05*math.sin(t*1.2)),sk=(.03*math.sin(t*1.5),0,.03*math.sin(t*1.9))); jk(u,.12,0.,hp=.55)
    crow(u,(.50,1.79,.0),-.5,hop(t+2)); light(u,0,(-.9,1.9,2.6),W*.95,0); light(u,1,(1.4,1.2,2.4),COLD*.16,0); u['straw']=1.
    return u,mix((-.30,.62,4.05),(-.14,1.02,2.70),k),mix((.02,1.36,0),(.0,1.70,0),k),47,A(0,1.5,.1)
def s_sign(t):
    u=base(0); u['T']=t; dusk(u); corn(u,BACK); k=(t-st['sign'])/(end['sign']-st['sign']); u['sign']=1.; tl=sm(Z.FLIP+.5,Z.FLIP+1.0,t); tl=snap(t,Z.FLIP+.55,12,.5); onpost(u,t,(.95-.98*tl,.10+.12*tl,-.22+.36*tl)); u['eyes']=.45+.85*min(1,tl); light(u,0,(-.75,1.95,2.35),W*.85,0); light(u,1,(.9,2.2,1.4),W*.22,0)
    crow(u,mix((.30,1.79,.95),(.30,1.79,.95),0),-.35,hop(t+1)); return u,mix((-.16,1.50,4.10),(-.10,1.52,3.70),k),mix((-.09,1.34,.5),(-.09,1.40,.5),k),44,A(-.1,1.45,.95)
def s_freeze(t):
    u=base(1); u['T']=t; night(u,1.25); u['snow']=1.; u['posts']=1.; corn(u,BACK); a=st['freeze']; c=Z.CUT_F; w=math.sin(t*3.1)*.5+math.sin(t*7.3)*.3; u['eyes']=0.; onpost(u,t,(-.10+.03*w,.20,-.05+.05*w),sk=(-.10-.03*w,0,-.04)); u['hat']=-.10-.03*w
    if t<c:
        k=(t-a)/(c-a); light(u,0,(-1.3,1.5,2.4),COLD*.55,0); return u,mix((1.05,.75,3.6),(.62,1.05,2.85),sm(0,1,k)),mix((.0,1.40,0),(.0,1.68,0),sm(0,1,k)),46,A(0,1.6,.1)
    k=(t-c)/(end['freeze']-c); op=sm(Z.CURL-.1,Z.CURL+.95,t); q=sm(Z.WAKE-.55,Z.WAKE+.05,t); on=sm(Z.WAKE+.05,Z.WAKE+.13,t); u['gl']=1.25-1.15*op+.05*math.sin(t*9)*(1-op); u['eyes']=1.35*on; h=world(u,u['wl']); u['hr']=u['hr']+A(-.45*on+.35,.0,-.10); light(u,0,(-.55,1.95,1.1),COLD*.36,0); light(u,1,(-.35,1.55,.75),W*.16,0); hd=head(u,(0,.02,0))
    return u,mix(h+A(.02,.10,.92),(-.34,1.98,1.05),q),mix(h+A(-.03,-.04,0),hd,q),mix([42],[46],q)[0],mix(h+A(-.05,0,0),hd+A(0,0,.1),q)
def s_rule(t):
    u=base(0); u['T']=t; dusk(u); corn(u,BACK); a=st['rule']; c=Z.CUT_R; d=sm(Z.DOWN-.75,Z.DOWN,t); d2=sm(Z.DOWN-1.2,Z.DOWN-.12,t)
    onpost(u,t,(.05,.16*d2,-.20+.1*d),dy=-.30*d,feet=[(.04,.0,.55*(1-d2)),(-.04+.05*d,.13*math.sin(math.pi*d)+.0,.6*(1-d))]); u['hip']=u['hip']-A(0,.05*d*math.exp(-max(0,t-Z.DOWN)*4),0)
    if t<c:
        jk(u,.45,1.,hp=.40); k=(t-a)/(c-a); light(u,0,(-.7,.7,1.9),W*.60,0); light(u,1,(.9,1.9,2.2),W*.35,0); return u,mix((-.62,.34,2.25),(-.50,.42,2.35),k),mix((.0,.24,0),(.05,.34,0),sm(.2,1,k)),50,A(0,.35,.15)
    k=(t-c)/(end['rule']-c); body(u,t,(-.10,.035,.10),.35,.04,.0,0,(.55,.0,-.22+.05*math.sin(t*2)),feet=[(.06,0,0),(-.05,0,0)]); jk(u,.55,1.,hp=.40,g=.4,lift=.05*math.sin(t*2)); fl=sm(Z.CAW+.05,Z.CAW+.20,t); r=max(0,t-Z.CAW-.12); crow(u,P2+A(-.36,1.742,.0)+A(-.75*r,1.3*r+.5*r*r,.9*r),.1-.6*fl,hop(t)*(1-fl),fl); light(u,0,(.7,2.0,2.4),W*1.0,0); return u,mix((.84,1.50,3.25),(1.02,1.62,2.55),k),mix((.92,1.50,.3),(1.08,1.62,.4),k),48,P2+A(0,1.5,.1)
def s_walk(t):
    u=base(0); u['T']=t; dusk(u); u['posts']=0.
    if t<Z.CUT_W:
        a=st['walk']; k=(t-a)/(Z.CUT_W-a); w=Z.W_A; yaw=1.18; d=A(math.sin(yaw),0,math.cos(yaw)); r=A(-.72,.02,-.25)+d*(w.x(t)-w.x(a)); corn(u,BACK); walk(u,t,w,r,yaw,(-.35,.05,0)); light(u,0,r+A(.3,1.1,1.9),W*.62,0); light(u,1,r+A(1.4,.8,.9),W*.22,0); return u,A(r[0]*.92+.05,mix([.62],[.80],k)[0],3.55),A(r[0]*.96+.06,mix([.52],[.80],k)[0],0),mix([47],[54],k)[0],r+A(0,.8,0)
    a=Z.CUT_W; k=(t-a)/(end['walk']-a); w=Z.W_B; r=A(.02,.02,-2.0)+A(0,0,1)*(w.x(t)-w.x(a)); corn(u,[zr(-4.3-.0,H=1.75),zr(-5.0,H=1.9),zr(-6,H=2.0),zr(-7.4,H=2.2),zr(-10.5,H=2.5),zr(-16,H=2.9),xr(-1.02,-8,.9,H=1.55),xr(1.02,-8,.9,H=1.6),xr(-1.35,-8,2.,H=1.8),xr(1.4,-8,2.,H=1.8)]); walk(u,t,w,r,0.04,(0,.04,0)); light(u,0,r+A(-.6,1.5,2.0),W*.75,0); light(u,1,r+A(.8,2.0,1.6),W*.25,0); return u,A(.04,1.05,3.3),A(.0,mix([.62],[.98],k)[0],-1),44,r+A(0,1.6,.1)
def s_porch(t):
    u=base(2); u['T']=t; night(u,1.35); a=st['porch']; k=(t-a)/(end['porch']-a); corn(u,[zr(-3.6,H=2.0,y0=-.45),zr(-4.4,H=2.2,y0=-.45),zr(-5.6,H=2.4,y0=-.45),zr(-7.4,H=2.6,y0=-.45),zr(-10.5,H=2.8,y0=-.45),zr(-16,H=3.2,y0=-.45)]); g=sm(Z.GRAB-.55,Z.GRAB,t); cl=sm(Z.GRAB-.05,Z.GRAB+.18,t); pl=sm(Z.PULL,Z.PULL+.60,t); r=A(-.27,-.20,-1.95+1.15*sm(a-.3,Z.GRAB-.35,t)-.55*pl); sw=.10*math.sin((t-a)*3.9)*(1-g); jp=A(.30,1.17,.045)
    grab=A(.28,1.33,.02)+A(.02,.10,-.75)*pl; rr=grab-r+A(0,.05,0); wr=mix(A(.72,1.33+.05*math.sin(t*4),.10),rr,g); body(u,t,r,0.,.05+.22*g-.05*pl,.03*math.sin((t-a)*3.9),-.03*abs(math.sin((t-a)*3.9)),(.12*g,.10+.12*g,-.18+sw*1.5),wr=wr,gr=.15+1.0*cl,gl=.4,roll=sw,feet=[(.16*math.sin((t-a)*3.9)*(1-g)+.05,0,0),(-.16*math.sin((t-a)*3.9)*(1-g)-.05,0,0)]); wh=world(u,u['wr'])
    jk(u,.10,.0,hp=.50); u['jp']=jp if pl<=0 else mix(jp,wh+A(0,-.16,.02),sm(0,.12,pl)); u['jyaw']=.10+.06*math.sin(t*1.2)+.5*pl; u['eyes']=1.1; light(u,0,(.55,2.35,1.55),W*1.5,2); light(u,1,(-.6,1.5,.7),W*.20,0); u['fogd']=.075
    return u,mix((.12,1.50,2.05),(.06,1.52,1.75),sm(0,1,k)),mix((.04,1.32,-.3),(.0,1.36,-.4),k),mix([52],[50],k)[0],mix(jp+A(0,-.1,.05),head(u,(0,0,.1)),sm(Z.GRAB+.1,Z.PULL+.3,t))
def s_twist(t):
    u=base(0); u['T']=t; dusk(u,1.05); corn(u,BACK); k2=.10*(t-st['twist'])+.80*sm(Z.FING+.45,end['twist']+.1,t); cr=sm(Z.FING-.1,Z.FING+.5,t); l=snap(t,Z.LIFT,8,.5); jk(u,1.,1.,g=1.1-1.0*cr+.12*math.sin(t*21)*cr*(1-cr)*4,hp=.62*(1-l)); u['jp']=u['jp']+A(.004*math.sin(t*31)*cr*(1-cr)*4,.018*l,0); light(u,0,(.55,2.0,2.2),W*.62,0); light(u,1,(1.9,1.4,1.9),W*.20,0); return u,mix((.74,1.46,3.45),(1.10,1.68,1.98),k2),mix((.93,1.40,.4),(1.22,1.72,.5),k2),47,P2+A(0,1.6,.1)
def s_pov(t):
    u=base(0); u['T']=t; dusk(u,.60); u['md']=A(-.35,.40,-.85); q=sm(Z.PAN,Z.PAN+.55,t); corn(u,[xr(-3.4,H=1.7),xr(-4.4,H=1.9),xr(-6,H=2.1),xr(-9,H=2.4),zr(3.9,H=1.7),zr(4.6,H=1.85),zr(5.6,H=2.0),zr(7.2,H=2.2),zr(10,H=2.6)]); tw=sum(math.exp(-max(0,t-x)*7)*(t>x) for x in (Z.PV[0]['t']+.55,Z.PV[0]['t']+1.05)); jk(u,1.,1.,g=-.55+1.1*tw+.05*math.sin(t*3),hood=0.,lift=-.16); eye=mix(P2+A(.16,1.90,.40),P2+A(.10,1.96,.10),q); ln=sm(Z.LEAN-.15,Z.LEAN+.55,t); br=.008*math.sin(t*3.4)
    r=A(1.22,.02,1.62-.30*ln); body(u,t,r,math.pi,.08+.05*ln,.02*math.sin(t*1.3),-.02,(.0,-.04-.30*ln,-.12+.26*ln),gr=.3,gl=.3,feet=[(.05,0,0),(-.05,0,0)]); u['eyes']=1.2; hd=head(u,(0,.02,0)); look0=P2+A(-.62,1.60,-.02); light(u,0,(1.15,2.25,.70),W*.07*q,0); light(u,1,(.75,2.1,.5),W*.07*(1-q),0); u['rim']=1.; ang=q
    d0=look0-eye; d1=hd-eye; a0=math.atan2(d0[0],d0[2]); a1=math.atan2(d1[0],d1[2]); aa=a0+(a1-a0)*ang; pt=(d0[1]/np.hypot(d0[0],d0[2]))*(1-ang)+(d1[1]/np.hypot(d1[0],d1[2]))*ang; return u,eye+A(0,br,0),eye+A(math.sin(aa),pt+br,math.cos(aa)),62,mix(look0,hd+A(0,0,-.12),q)
def s_end(t):
    a=st['end']; j=t-Z.J; u=base(3); u['T']=t; u.update(mv=A(.02,.16,-.98),mc=COLD*1.4,md=A(.05,.30,-.95),au=A(.030,.038,.056),ad=A(.020,.022,.028),fogc=A(.010,.016,.026),fogd=.05,glow=.010); corn(u,[zr(-6.0,H=1.5),zr(-6.8,H=1.65),zr(-8,H=1.8),zr(-11,H=2.1)]); u['wear']=1.; tr=sm(Z.TURN,Z.TURN+.75,t); w=Z.W_E; go=max(0,t-w.t0); z0=-2.05; lu=0 if j<0 else 1-math.exp(-j*17)*math.cos(j*15)
    z=z0+max(0,-(w.x(t)-w.x(w.t0)))*(t>w.t0); 
    if j<0:
        if t>w.t0: walk(u,t,w,(0,0,z),math.pi,(math.pi*.995,-.05,0),-.02)
        else: body(u,t,(0,0,z0),math.pi,.0,.0,-.03+.008*math.sin(t*1.5),(math.pi*tr*.995,.10*(1-tr),.22*math.sin(math.pi*tr)-.0),gr=.3,gl=.3,feet=[(.04,0,0),(-.04,0,0)])
        u['eyes']=1.25*sm(Z.TURN+.3,Z.TURN+.5,t); cam=mix((.06,1.42,1.45),(.03,1.52,1.25),sm(a,Z.J,t)); hd=head(u,(0,0,0)); light(u,0,(-.45,2.1,.35),W*.55,0); light(u,1,(.5,1.6,1.0),COLD*.16,0); light(u,2,(0,2.2,-2.5),COLD*.55,0); return u,cam,mix((0,1.35,-1.6),hd+A(0,-.12,0),sm(Z.TURN,Z.J,t)),50,hd
    zj=z0-(w.x(Z.J)-w.x(w.t0)); r=A(0,mix([0],[.06],lu)[0],mix([zj],[.62],min(1.05,lu))[0]); body(u,t,r,math.pi,-.25,0,0,(math.pi+.02*math.sin(t*77),-.16,.12+.05*math.sin(t*61)),wr=(-.0+.42,1.42,-.42),wl=(-.42,1.42,-.42),gr=.35,gl=.35); u['mouth']=min(1,max(0,lu)); u['eyes']=1.8; J2=.026*math.exp(-j*5); hd=head(u,(0,-.01,0)); light(u,0,(-.35,1.95,1.15),W*.11,0); light(u,1,(.45,1.35,1.2),W*.03,0); light(u,2,(0,2.2,-2.0),COLD*.7,0); return u,A(.03+J2*math.sin(t*97),1.56+J2*math.cos(t*83),1.25),hd,52,head(u,(0,0,.12))
def shot(t):
    sc=[s for s in order if st[s]<=t+1e-6][-1]; u,ro,ta,fov,foc=globals()['s_'+sc](t); n=lambda a,f:math.sin(t*f+a)*.6+math.sin(t*f*2.3+a*3)*.4; h=.0035; ro=ro+h*A(n(0,1.1),n(2,1.4),0); ta=ta+h*A(n(4,1.7),n(6,1.3),0)
    u.update(ro=ro,ta=ta,fov=math.radians(fov),time=t); lp=np.zeros(9); lc=np.zeros(9); lf=np.zeros(3)
    for i,(p,c,f) in u.get('L',{}).items(): lp[3*i:3*i+3]=p; lc[3*i:3*i+3]=c; lf[i]=f
    u.update(lp=lp,lc=lc,lflag=lf); v=[]
    for n_,k in F: x=np.ravel(np.asarray(u[n_],float)); assert len(x)==k,(sc,n_,len(x),k); v.append(x)
    return sc,np.concatenate(v).astype('f4'),ro,ta,math.radians(fov),float(np.linalg.norm(np.asarray(foc)-ro)),u
