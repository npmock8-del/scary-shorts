from base import *
import make
src=inspect.getsource(make.nan); LN=[x[4:] for x in src.split('\n')[1:]]
ix=lambda a,frm=0:next(n for n,x in enumerate(LN) if n>=frm and x.strip().startswith(a))
def section(a,b,rep=()):
    s='\n'.join(LN[ix(a):ix(b)])
    for x,y in rep: assert x in s,x; s=s.replace(x,y)
    return compile(s,a,'exec')
def bgcode():
    g=dict(globals()); exec('\n'.join(LN[:ix('# portraits')]+LN[ix('# floor'):ix('# chair')]),g); return g['b']
# her own drawing code, cut into pieces
CHAIR=section('# chair','# dress',[("l=L(); k='#07070c'","k='#07070c'")]); DRESS=section('# dress','# head'); HEAD=section('# head','# glasses',[("l.limb([(530,900),(552,830),(560,790)],80,66,K)","pass"),("for _ in range(10)","for _ in range(0)")]); FACE=section('# glasses','# collar')
COLLAR=compile(LN[ix('# collar')+1],'collar','exec'); SHAWL=section('sh=[','# patchwork',); QUILT=section('# patchwork','# arms')
def run(l,code): random.seed(7); g=globals(); g['l']=l; g['c']=l.c; g['k']='#07070c'; exec(code,g)
mat=lambda M:C.Matrix(M[0,0],M[1,0],M[0,1],M[1,1],M[0,2],M[1,2])
km=lambda M:math.sqrt(abs(np.linalg.det(M[:2,:2])))
def xy(M,x,y): v=M@np.array([x,y,1.]); return float(v[0]),float(v[1])
def blobl(r,col,p=2.2):
    y,x=np.mgrid[0:H,0:W].astype('f4'); q=np.clip(1-np.hypot(x-540,y-960)/r,0,1)**p; c=np.array(hx(col),'f4')[::-1]; return Spr(raw=np.dstack([q[...,None]*c,(q[...,None]>.003).astype('f4')]))
GLOW=blobl(520,'#a9c0ff'); DOT=blobl(60,'#ffffff',1.6); RED=blobl(520,'#ff3a40')
def glow(d,x,y,r,op,s=None): draw(d,s or GLOW,T(x,y)@Sc(r/(60 if s is DOT else 520))@T(-540,-960),op,True)
COLD=[(-9,-5,'#b4caf5',.85,7),(9,-6,'#93a8dc',.6,7)]
class Fig(L):
    """vector layer drawn fresh every frame, then edge-lit and laid on the picture"""
    def __init__(s,M): super().__init__(); s.M=M; s.c.set_matrix(mat(M)); s.st=[]
    def push(s,M): s.st.append(s.c.get_matrix()); s.c.transform(mat(M))
    def pop(s): s.c.set_matrix(s.st.pop())
    def lay(s,d,rims=COLD,k=None,op=1,gain=1.):
        s.s.flush(); a=np.frombuffer(s.s.get_data(),np.uint8).reshape(H,W,4); al=a[...,3]
        ys=np.flatnonzero(al.max(1)); xs=np.flatnonzero(al.max(0))
        if not len(ys): return
        y0,y1,x0,x1=ys[0],ys[-1]+1,xs[0],xs[-1]+1; a=a[y0:y1,x0:x1].copy(); k=k or km(s.M)
        if rims:
            f=2; A=a[...,3].astype('f4')/255; A=cv2.copyMakeBorder(A,40,40,40,40,cv2.BORDER_CONSTANT)
            # where the figure runs off the screen there must be no edge light
            if y1>=H: A[-40:]=A[-41]
            if x1>=W: A[:,-40:]=A[:,-41:-40]
            if x0<=0: A[:,:40]=A[:,40:41]
            if y0<=0: A[:40]=A[40]
            B=cv2.resize(A,None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA); th=cv2.GaussianBlur(cv2.resize(B,None,fx=.25,fy=.25,interpolation=cv2.INTER_AREA),(0,0),max(.8,20*k/8)); th=np.clip((cv2.resize(th,(B.shape[1],B.shape[0]))-.3)/.35,.22,1)
            add_=np.zeros(B.shape+(3,),'f4')
            for dx,dy,h,g,w in rims:
                sh=cv2.warpAffine(B,np.float32([[1,0,-dx*k/f],[0,1,-dy*k/f]]),(B.shape[1],B.shape[0])); r=np.clip(B-cv2.GaussianBlur(sh,(0,0),max(.6,w*k/f)),0,1)*B*th*g*gain; add_+=r[...,None]*np.array(hx(h)[::-1],'f4')
            add_=cv2.resize(add_,(A.shape[1],A.shape[0]),interpolation=cv2.INTER_LINEAR)*A[...,None]; add_=add_[40:-40,40:-40]*255
            a[...,:3]=np.minimum(a[...,:3]+add_,a[...,3:]).astype('u1')
        r=np.ascontiguousarray(d[y0:y1,x0:x1]); a=np.ascontiguousarray(a); px.over(r.ctypes.data,a.ctypes.data,r.shape[0]*r.shape[1],op); d[y0:y1,x0:x1]=r
INK='#3a4060'
def grip(l,x,y,th,s=1.,flip=1,open_=0.):
    """long thin fingers closed round the thread. th = thread direction in degrees; the palm is behind the thread"""
    l.push(T(x,y)@Rz(th)@Sc(s,s*flip))
    l.el(-4,20,40,24,K)
    for i in range(4):
        u=-34+i*21; o=open_
        q=[(u*.8,26),(u+4+10*o,-6-14*o),(u+10+30*o,-26-34*o),(u+14*(1-o)+58*o,-6*(1-o)-58*o)]+([(u+6,8)] if o<.3 else [])
        P=samp(q,8)
        for w,col in ((16.5,INK),(13,K)):
            for j in range(len(P)-1): l.c.move_to(*P[j]); l.c.line_to(*P[j+1]); l.c.set_line_width(w-6*j/len(P)); l.col(col); l.c.stroke()
    q=[(-38,18),(-52,-4),(-40,-24-10*open_),(-22,-26-20*open_)]; P=samp(q,8)
    for w,col in ((17,INK),(13.5,K)):
        for j in range(len(P)-1): l.c.move_to(*P[j]); l.c.line_to(*P[j+1]); l.c.set_line_width(w-5*j/len(P)); l.col(col); l.c.stroke()
    l.pop()
def arm(l,S,T_,U,F,w0=78,w1=32,bend=1):
    """shoulder to wrist with a real elbow"""
    dx,dy=T_[0]-S[0],T_[1]-S[1]; D=max(60,min(U+F-2,math.hypot(dx,dy))); a=math.atan2(dy,dx); b=math.acos(max(-1,min(1,(U*U+D*D-F*F)/(2*U*D)))); E=(S[0]+U*math.cos(a+b*bend),S[1]+U*math.sin(a+b*bend))
    m=lambda p,q,u:(p[0]+(q[0]-p[0])*u,p[1]+(q[1]-p[1])*u)
    p=[S,m(S,E,.55),(E[0]+(m(S,T_,.5)[0]-E[0])*.1,E[1]+(m(S,T_,.5)[1]-E[1])*.1),m(E,T_,.5),T_]; l.limb(p,w0,w1,K)
    ang=math.degrees(math.atan2(T_[1]-E[1],T_[0]-E[0])); 
    for q in (0,1): v=m(E,T_,.62+.1*q); l.el(v[0],v[1],w1*.62,7,INK,1,ang+90)
    return ang
def thread(d,P,w=6,sh=True,amp=0,t=0,col=((47,39,201),(116,122,240)),close=False):
    """red thread over screen points, with the twisted highlight. w may be (start,end)"""
    P=np.array(samp([tuple(p) for p in P],14),float) if len(P)>2 else np.array([np.array(P[0])+(np.array(P[1])-np.array(P[0]))*u for u in np.linspace(0,1,60)])
    if amp: n=len(P); nrm=np.array([-(P[-1]-P[0])[1],(P[-1]-P[0])[0]]); nrm=nrm/(np.hypot(*nrm)+1e-6); P=P+nrm*(amp*np.sin(np.linspace(0,math.pi*3,n))*math.sin(t*85))[:,None]
    w0,w1=w if isinstance(w,tuple) else (w,w); n=len(P)-1; q=lambda p:(int(p[0]*8),int(p[1]*8)); ww=[w0+(w1-w0)*i/n for i in range(n)]
    if sh:
        for i in range(n): cv2.line(d,q(P[i]+[2,4]),q(P[i+1]+[2,4]),(12,8,26),max(1,round(ww[i]+3)),cv2.LINE_AA,3)
    for i in range(n): cv2.line(d,q(P[i]),q(P[i+1]),col[0],max(1,round(ww[i])),cv2.LINE_AA,3)
    acc=0
    for i in range(n):
        acc+=np.hypot(*(P[i+1]-P[i]))
        if acc>ww[i]*2.6:
            acc=0; v=(P[i+1]-P[i])/(np.hypot(*(P[i+1]-P[i]))+1e-6); s=ww[i]*.42; cv2.line(d,q(P[i]-v*s+np.array([-v[1],v[0]])*s*.6),q(P[i]+v*s-np.array([-v[1],v[0]])*s*.6),col[1],max(1,round(ww[i]*.28)),cv2.LINE_AA,3)
def needle(l,x,y,ang,s=1.): l.push(T(x,y)@Rz(ang)@Sc(s)); l.limb([(0,0),(0,-190)],10,3,'#e6ebf5'); l.el(0,-12,3,8,'#20203a'); l.pop()
def profile(l,rot=0): l.push(about((550,850),Rz(rot))); run(l,HEAD); run(l,FACE); l.pop()
def neck(l,rot=0): l.limb([(530,900),(552,830),(560,790)],80,66,K)
# ---- side view, standing. feet stay flat on the ground line y=2010
GY=2010
def lean_(a): return about((520,GY),np.array([[1,-math.tan(math.radians(a)),0],[0,1,0],[0,0,1.]]))
def skirt(l,lag=0,wob=0):
    b=-lag; pts=[(385,960),(430,880),(520,850),(600,890),(640,990),(645,1130),(672,1300),(690,1600),(706+b*.1,1940),(690,2006),(540,2010),(360+b,2008),(292+b*1.3,1972),(330+b*.7,1650),(352+b*.25,1350),(348,1150)]
    l.blob(pts,K)
    for i,(x0,x1) in enumerate(((400,350),(450,430),(505,500),(560,575))): l.line([(x0,1260),((x0+x1)/2+b*.35-6+wob*(i%2),1600),(x1+b*.8,1975)],4,'#1d2036')
    l.push(T(545,1205)@np.array([[1,.02-.00025*lag,0],[0,1,0],[0,0,1.]])@Sc(.62,1.22)@T(-585,-1225)); run(l,QUILT); l.pop()
def shoes(l,dx=0):
    l.push(T(-188+dx,262)); l.blob([(790,1690),(850,1690),(925,1722),(934,1748),(790,1748)],K); l.pop()
    l.push(T(-300+dx,262)); l.blob([(790,1690),(850,1690),(925,1722),(934,1748),(790,1748)],K); l.pop()
def side(d,M,hands,lean=10,lag=0,head=0,TY=1075,thr=None,op=1,gain=1.,th=-2):
    """hands: [(x,y,closed)] far hand first, in her own coordinates. thr(d) draws the thread between the two arms"""
    Q=lean_(lean); l=Fig(M); S1=xy(Q,590,965); S0=xy(Q,555,985)
    x,y,g=hands[0]; a=arm(l,S1,(x-34,y+22),245,250,70,30); grip(l,x,y,th if g>.6 else th+a*.5*(1-g),1.,1,1-g); l.lay(d,op=op,gain=gain*.8)
    l=Fig(M); shoes(l); l.push(Q); skirt(l,lag); neck(l); profile(l,head); run(l,COLLAR); run(l,SHAWL); l.pop(); l.lay(d,op=op,gain=gain)
    if thr: thr(d)
    l=Fig(M); x,y,g=hands[1]; a=arm(l,S0,(x-34,y+22),250,255,82,32); grip(l,x,y,th if g>.6 else th+a*.5*(1-g),1.08,1,1-g); l.lay(d,op=op,gain=gain*1.1); return Q
# ---- front view. face centre is (0,0), floor is y=1290
def front_head(l,smile=0,glare=0):
    l.el(0,-196,66,58,K); [l.line([(-52,-206+i*18),(0,-236+i*20),(52,-204+i*18)],3,'#363a52') for i in range(3)]
    l.line([(-70,-262),(48,-130)],5,'#8b93ad'); l.el(-72,-265,10,10,'#c22f35'); l.line([(66,-250),(-60,-140)],5,'#8b93ad')
    l.blob([(-104,-60),(-96,-108),(-62,-146),(0,-160),(62,-146),(96,-108),(104,-60),(101,0),(86,56),(58,104),(26,128),(0,133),(-26,128),(-58,104),(-86,56),(-101,0)],K)
    for sd in (-1,1):
        l.blob([(sd*100,-34),(sd*116,-44),(sd*118,-10),(sd*102,16)],K)
        for i in range(7): l.line([(sd*(4+i*3),-154+i*3),(sd*(38+i*7),-136+i*5),(sd*(72+i*5),-92+i*7)],2,'#2b2e44')
        for i in range(3): l.line([(sd*(72+i*3),34+i*11),(sd*(52+i*2),44+i*12)],2.5,'#2a2d46')
        l.line([(sd*20,22),(sd*42,48),(sd*50,78)],2.5,'#2a2d46')
        l.line([(sd*76,-36),(sd*104,-44)],4,'#aeb9d2')
    random.seed(7); [l.line([(x,-150),(x+random.uniform(-14,14),-186-random.uniform(0,24))],2,K) for x in range(-60,70,14)]
    l.line([(-13,-34),(0,-40),(13,-34)],4.5,'#aeb9d2'); l.line([(-3,-20),(-9,18),(-17,34),(0,42),(17,34),(9,18)],3,'#3a3e5c')
    for sd in (-1,1):
        x=sd*44; l.el(x,-32,35,34,'#aeb9d2'); l.el(x,-32,30,29,'#1b2033' if not glare else '#2a2238')
        for a,b in ((1,1),(1,-1)): l.line([(x-15*a,-32-15*b),(x+15*a,-32+15*b)],5.5,'#d23a3f' if glare<.5 else '#ff5a55')
        l.line([(x-20,-46),(x-12,-54)],3,'#c9d4ee',.7)
    w=52+20*smile; f=lambda u:82+(-10-20*smile)*(u*u)
    l.line([(w*u,f(u)) for u in (-1,-.5,0,.5,1)],5.5,'#d23a3f')
    for q in range(9): u=-1+q*.25; l.line([(w*u-1,f(u)-13-(q%2)*3),(w*u+1,f(u)+13)],3.6,'#e0474a')
def front(d,M,t,ph,smile=0,glare=0,tilt=0,sway=0,op=1,gain=1.,thr=None,hold=None,legs=True,target=(0,1500)):
    """ph: hand over hand phase; each hand reaches at the viewer, closes, and drags the thread back to her chest"""
    l=Fig(M)
    if legs:
        for sd in (-1,1): l.blob([(sd*36,1262),(sd*96,1262),(sd*104,1300),(sd*66,1316),(sd*30,1300)],K)
    Q=about((0,1290),np.array([[1,-.05*sway,0],[0,1,0],[0,0,1.]])); l.push(Q)
    l.blob([(-120,200),(0,150),(120,200),(150,430),(170,700),(214,1040),(250,1268),(130,1290),(0,1280),(-130,1290),(-250,1268),(-214,1040),(-170,700),(-150,430)],K)
    for x0,x1 in ((-120,-205),(-90,-140),(120,205),(90,140)): l.line([(x0,520),((x0+x1)/2,900),(x1,1262)],4,'#1d2036')
    l.push(T(-112,500)@Sc(.86,1.5)@T(-558,-1225)); run(l,QUILT); l.pop()
    l.limb([(0,190),(0,100)],84,70,K)
    sh=[(-92,152),(0,176),(92,152),(168,196),(206,320),(202,470),(110,452),(0,500),(-110,452),(-202,470),(-206,320),(-168,196)]; l.blob(sh,'#0f0f1c'); c=l.c; c.save(); l.spl(sh); c.clip()
    for i in range(-30,31): l.line([(i*22-150,140),(i*22+150,510)],1.6,'#3c3f66'); l.line([(i*22+150,140),(i*22-150,510)],1.6,'#3c3f66')
    c.restore()
    for i in range(35): x=-202+i*11.9; y0=462-10*math.cos(x/60)+(24*(1-abs(x)/110) if abs(x)<110 else 0); l.line([(x,y0),(x-2,y0+34)],3,'#2c2e4c')
    l.push(T(0,0)@about((0,120),Rz(tilt))); front_head(l,smile,glare); l.pop()
    for i in range(13): a=math.pi*(.06+.88*i/12); X,Y=-92*math.cos(a),128+48*math.sin(a); l.el(X,Y,12,13,'#565a78'); l.el(X,Y+2,5,5,'#1a1b2b')
    l.pop(); l.lay(d,op=op,gain=gain)
    hs=[]
    for w,sd in ((0,-1),(1,1)):
        if hold: hx_,hy,sc,g=hold[w]
        else:
            q=(ph-w)%2; r=(1-sm_(0,1.1,q)) if q<1.1 else sm_(1.1,2,q); g=1 if q<1.15 else 1-math.sin(math.pi*(q-1.15)/.85); hy=350+300*r-(60*math.sin(math.pi*(q-1.1)/.9) if q>1.1 else 0); hx_=sd*(16+10*(1-r)+(52*math.sin(math.pi*(q-1.1)/.9) if q>1.1 else 0)); sc=1.05+.55*r
        hs.append((hx_,hy,sc,g,sd))
    if thr: thr(d,hs)
    for hx_,hy,sc,g,sd in sorted(hs,key=lambda h:h[2]):
        l=Fig(M); l.push(Q); S=(sd*158,262); el=(sd*(215-10*(sc-1)),300+(hy-262)*.62); l.limb([S,((S[0]+el[0])/2+sd*14,(S[1]+el[1])/2),el,((el[0]+hx_)/2+sd*14,(el[1]+hy)/2+16),(hx_+sd*24,hy+8)],80,40*sc,K); l.pop(); l.lay(d,op=op,gain=gain*1.15); l=Fig(M); l.push(Q); cap=[(S[0]-sd*70,S[1]-74),(S[0]-sd*10,S[1]-78),(S[0]+sd*46,S[1]-22),(S[0]+sd*58,S[1]+52),(S[0]+sd*6,S[1]+66),(S[0]-sd*60,S[1]+40)]; l.blob(cap,'#0f0f1c'); c=l.c; c.save(); l.spl(cap); c.clip(); [(l.line([(i*22-150,140),(i*22+150,510)],1.6,'#3c3f66'),l.line([(i*22+150,140),(i*22-150,510)],1.6,'#3c3f66')) for i in range(-14,15)]; c.restore(); l.pop(); l.lay(d,None,op=op); l=Fig(M); l.push(Q); l.limb([el,((el[0]+hx_)/2+sd*14,(el[1]+hy)/2+16),(hx_+sd*24,hy+8)],60,40*sc,K);
        for q in (0,1): v=(el[0]+(hx_+sd*24-el[0])*(.62+.1*q),el[1]+(hy+8-el[1])*(.62+.1*q)+12); l.el(v[0],v[1],24*sc,7,INK,1,62*sd if sd>0 else -62)
        grip(l,hx_,hy,90,sc,1 if sd<0 else -1,1-g) if True else None; l.pop(); l.lay(d,op=op,gain=gain*1.15)
    return hs
sm_=lambda a,b,x:(lambda u:u*u*(3-2*u))(min(1,max(0,(x-a)/(b-a))))
# ---- in her rocking chair
def seated(d,M,t,rock=0,hand_=0,head=0,face=None,op=1,smile=0,glare=0,thr=None):
    """rock in degrees; hand_ 0..1 lifts the needle hand; face: None for profile, else she is looking at you"""
    l=Fig(M); R=about((560,1772),Rz(rock)); l.push(T(rock*14,0)@R); run(l,CHAIR); run(l,DRESS); neck(l)
    if face is None: profile(l,head)
    run(l,COLLAR); run(l,SHAWL)
    if face is not None: l.push(T(584,716)@Rz(face)@Sc(1.02)); front_head(l,smile,glare); l.pop()
    run(l,QUILT); l.push(about((585,960),Rz(-9*hand_)))
    l.limb([(585,960),(690,1110),(760,1120),(800,1030)],78,30,K); needle(l,838,1010,19); grip(l,829,1003,-71,.92,-1)
    for y in (0,1): l.el(770-y*8,1100+y*14,18,9,'#3c3f5c')
    A=np.linalg.inv(l.M); mt=l.c.get_matrix(); eye=mt.transform_point(842,1000); tip=mt.transform_point(900,830); l.pop()
    l.limb([(560,1000),(620,1180),(700,1212),(752,1212)],74,30,K); make.hand(l,764,1215,8,105,12,K,15,5,16); l.pop(); l.lay(d,op=op); glow(d,tip[0],tip[1],60*km(M),.7,DOT); return eye
# ---- the pictures on her wall: people, joined by red stitches
def portrait(l,x,y,w,h,seed,look=0,near=0,t=0,empty=False,press=0,sewn=1.,cloth=None):
    """look 0..1: the heads turn from side to you; press: hands on the glass"""
    r=random.Random(seed); g=.052*w; l.rect(x-g*1.5,y-g*1.5,w+3*g,h+3*g,'#2e2417'); l.rect(x-g*1.2,y-g*1.2,w+2.4*g,h+2.4*g,'#6b5433'); l.rect(x-g*.55,y-g*.55,w+1.1*g,h+1.1*g,'#4a3a26'); l.rect(x,y,w,h,'#3b3550')
    for i in range(4): l.el(x+(i%2)*w+(-1 if i%2==0 else 1)*g*.3,y+(i//2)*h+(-1 if i<2 else 1)*g*.3,g*1.1,g*1.1,'#8a7046')
    c=l.c; c.save(); c.rectangle(x,y,w,h); c.clip(); l.el(x+w/2,y+h*.45,w*.5,h*.42,'#4c4666',.8)
    if empty:
        cx=x+w/2; P=[(cx-w*.40,y+h*1.02),(cx-w*.34,y+h*.74),(cx-w*.10,y+h*.62),(cx-w*.10,y+h*.55),(cx-w*.20,y+h*.38),(cx-w*.14,y+h*.20),(cx,y+h*.15),(cx+w*.14,y+h*.20),(cx+w*.20,y+h*.38),(cx+w*.10,y+h*.55),(cx+w*.10,y+h*.62),(cx+w*.34,y+h*.74),(cx+w*.40,y+h*1.02)]
        l.blob(P,'#2a2540',.75); S=samp(P,9)
        for i in range(0,len(S)-3,5): c.move_to(*S[i]); c.line_to(*S[i+2]); c.set_line_width(w*.017); l.col('#e9ecf7'); c.stroke()
    else:
        n=2 if near is not None else 1
        for j in (0,1):
            hh=(.40,.46)[(j+seed)%2]; cx=x+w*(.29+.42*j)+w*.012*math.sin(t*1.6+seed+j*2)*look; hy=y+h*hh-h*.006*math.sin(t*2.1+j); s=w/170*.86; col=('#8d849c','#7d7590','#978c98')[(seed+j)%3]
            l.blob([(cx-w*.29,y+h*1.02),(cx-w*.22,hy+h*.27),(cx,hy+h*.17),(cx+w*.22,hy+h*.27),(cx+w*.29,y+h*1.02)],('#0e0c15','#161225')[j]); l.limb([(cx,hy+20*s),(cx,hy+48*s)],22*s,22*s,'#6d6478')
            o=(1-look)*(1 if j==0 else -1)*10*s; kd=(seed*3+j)%4 # hair or hat, so each is a person
            if kd==0: l.el(cx,hy-10*s,39*s,44*s,'#17131f')
            if kd==2: l.blob([(cx-40*s,hy+44*s),(cx-42*s,hy-20*s),(cx,hy-54*s),(cx+42*s,hy-20*s),(cx+40*s,hy+44*s)],'#201823')
            o=(1-look)*(1 if j==0 else -1)*10*s; l.el(cx,hy,32*s,41*s,col); l.el(cx-9*s,hy-6*s,20*s,30*s,'#ffffff',.06)
            if kd==1: l.blob([(cx-30*s,hy+14*s),(cx-22*s,hy+27*s),(cx,hy+30*s),(cx+22*s,hy+27*s),(cx+30*s,hy+14*s),(cx+22*s,hy+44*s),(cx,hy+56*s),(cx-22*s,hy+44*s)],'#4d4459')
            if kd==1: l.rect(cx-44*s,hy-28*s,88*s,8*s,'#120f19'); l.rect(cx-27*s,hy-62*s,54*s,38*s,'#120f19')
            if kd==0: [l.line([(cx+o+e*4*s,hy+11*s),(cx+o+e*20*s,hy+15*s)],5*s,'#4a4155') for e in (-1,1)]
            if kd==3: l.blob([(cx-34*s,hy-12*s),(cx-26*s,hy-42*s),(cx+4*s,hy-50*s),(cx+32*s,hy-30*s),(cx+33*s,hy-8*s),(cx+10*s,hy-27*s)],'#1d1722')
            shut=1 if (t*.23+seed*.31+j*.17)%1<.02 else 0
            for ei,e in enumerate((-1,1)):
                ex=cx+o+e*13*s*(1-.25*(1-look)); ey=hy-7*s; q=6.5*s; v=min(1,max(0,sewn*4-ei*.8))
                if v<1: l.el(ex,ey,5.6*s,(4.6 if not shut else .9)*s,'#e4dfee',1-v); l.el(ex+o*.12,ey,3.*s,(3.6 if not shut else .9)*s,'#15111c',1-v); l.line([(ex-6*s,ey-9*s),(ex+6*s,ey-9*s)],1.6*s,'#2b2433',1-v)
                if v>0:
                    for z,a in enumerate((1,-1)): f=min(1,max(0,v*2-z)); f>0 and l.line([(ex-q,ey-q*a),(ex-q+2*q*f,ey-q*a+2*q*a*f)],3.4*s,'#d23338')
            v=min(1,max(0,sewn*4-1.8)); l.line([(cx+o-12*s,hy+19*s),(cx+o+12*s,hy+19*s)],2.4*s,'#3b2f3f',1-v)
            if v>0: l.line([(cx+o-17*s,hy+19*s),(cx+o-17*s+34*s*v,hy+19*s)],3*s,'#d23338'); [l.line([(cx+o-15*s+z*7.5*s,hy+14*s),(cx+o-15*s+z*7.5*s,hy+24*s)],2.8*s,'#d23338') for z in range(int(5*v+.01))]
        nv=min(1,max(0,sewn*4-2.6))
        for v in range(int(7*nv+.01)): yy=y+h*(.70+.045*v); l.line([(x+w*.455,yy-3),(x+w*.545,yy+5)],w*.016,'#e04248') # sewn together
        if nv>0: l.line([(x+w*.5,y+h*.68),(x+w*.5,y+h*(.68+.34*nv))],w*.010,'#e04248')
        if press>0:
            for j,(hx0,sd) in enumerate(((.13,-1),(.87,1))):
                px0,py0=x+w*hx0,y+h*(1.02-.17*press); l.limb([(px0+sd*w*.05,y+h*1.1),(px0,py0+w*.05)],w*.10,w*.07,'#7d7590'); make.hand(l,px0,py0,-90,w*.24,w*.026,'#8d849c',17,5,4)
    l.poly([(x+w*.06,y),(x+w*.26,y),(x+w*.02,y+h*.5),(x,y+h*.5),(x,y+h*.12)],'#cfd8ff',.07); c.restore()
    if cloth is not None and cloth<1: # a dust sheet over the last frame; it slides off
        f=cloth*cloth; X=lambda u:x+w*u; Y=lambda v:y+h*(v+f*2.6); g_=-.10+.0*f; P=[(X(-.13),Y(-.07)),(X(.2),Y(-.10)),(X(.55),Y(-.085)),(X(.85),Y(-.10)),(X(1.13),Y(-.07)),(X(1.10+.1*f),Y(.5)),(X(1.16-.2*f),Y(1.10)),(X(.9),Y(1.16)),(X(.66),Y(1.09)),(X(.4),Y(1.17)),(X(.15),Y(1.10)),(X(-.15+.2*f),Y(1.14)),(X(-.10-.1*f),Y(.5))]
        l.blob(P,'#777199'); 
        for u,u2 in ((.08,.0),(.27,.22),(.45,.5),(.63,.60),(.82,.9)): l.line([(X(u),Y(-.04)),(X((u+u2)/2+.02*math.sin(t*2+u*9)),Y(.5)),(X(u2),Y(1.08))],w*.022,'#565178',.8); l.line([(X(u+.05),Y(-.04)),(X((u+u2)/2+.05),Y(.5)),(X(u2+.05),Y(1.07))],w*.014,'#a29cc6',.7)
if __name__=='__main__':
    o=[]; bg=(np.ones((H,W,3))*np.array([190,150,140])).astype('u1')
    from steps import Haul
    w=Haul(0,1.2,340)
    for t in (2.42,2.8,3.3):
        d=bg.copy(); M=T(420,1235)@Sc(.62)@T(-540,-GY); h=[(750+x,1075-120*u,g) for x,u,g in w.hands(t)]
        side(d,M,h,w.lean(t),30,0,thr=lambda d:thread(d,[xy(M,1700,1050),xy(M,300,1078)],7)); o.append(d)
    for ph in (.1,.9): d=bg.copy(); M=T(540,480)@Sc(.75); front(d,M,0,ph,smile=.3); o.append(d)
    d=bg.copy(); seated(d,np.eye(3),0,2,.5); o.append(d); d=bg.copy(); seated(d,np.eye(3),0,-2,0,face=6); o.append(d)
    d=bg.copy(); l=Fig(np.eye(3)); portrait(l,60,300,420,560,1,1,0,1.,press=1); portrait(l,580,300,420,560,2,0); portrait(l,300,1000,420,560,3,empty=True); l.lay(d,None); o.append(d)
    cv2.imwrite('rig.jpg',np.vstack([np.hstack([cv2.resize(x,(480,853),interpolation=cv2.INTER_AREA) for x in o[i:i+4]]) for i in (0,4)]))
