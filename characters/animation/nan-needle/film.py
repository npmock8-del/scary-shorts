import subprocess
from rig import *
from town import town_bg,signs
from steps import *
import cairocffi as cairo
FPS=30; start=st; I_=np.eye(3)
rn=np.random.default_rng(3); FL=rn.random((330,5)).astype('f4')
def snow(d,t,k=1.,n=330,wind=1.):
    for x,y,z,p,q in FL[:n]:
        s=.5+z*z*2.6; yy=((y+t*(.06+.16*z))%1)*(H+60)-30; xx=((x+t*wind*(.05+.10*z)+.012*math.sin(t*1.3+p*9))%1)*(W+60)-30; px.dot(d.ctypes.data,W,H,xx,yy,1.4+s*2.0,(80+130*q)*k*(.9 if z<.8 else .5))
def motes(d,t,k=.35):
    for x,y,z,p,q in FL[:60]: px.dot(d.ctypes.data,W,H,((x+.02*math.sin(t*.5+p*9)+t*.006)%1)*W,((y-t*.012*(1+z))%1)*1250,1.6+2*z,110*k*(1+q))
C1={}
def once(n,f):
    if n not in C1: C1[n]=f()
    return C1[n]
def spr(f,rims=None,bl=0,**k): l=L(); f(l); return Spr(l,rims,bl=bl,**k)
def shake(t,bs,g=8): a=sum(g*math.exp(-(t-b)*9)*math.sin((t-b)*45) for b in bs if b<=t<b+.8); return T(a*.25,a)
def dim(d,g): return cv2.convertScaleAbs(d,alpha=g)
def jolt(t,b,a=1.,f=26,k=7): return a*math.exp(-(t-b)*k)*math.sin((t-b)*f) if t>b else 0
class WL(L):
    def __init__(s,w,h): s.w,s.h=w,h; s.s=C.ImageSurface(C.FORMAT_ARGB32,w,h); s.c=C.Context(s.s); s.c.set_line_cap(C.LINE_CAP_ROUND); s.c.set_line_join(C.LINE_JOIN_ROUND)
    def bgra(s): s.s.flush(); return np.frombuffer(s.s.get_data(),'u1').reshape(s.h,s.w,4).copy()
def lap(d,s): a=s[...,3:].astype('u2'); return (d*(255-a)//255+s[...,:3]).clip(0,255).astype('u1')
room=lambda:once('room',lambda:dim(bgr(bgcode()),1.45))
# ---- 1 her face, first frame, with the thread running from her hands to you
def s_hook(t):
    u=t/end['hook']; j=jolt(t,TUG0,1,24,6); d=once('hbg',lambda:cv2.GaussianBlur(warpbg(room(),about((400,560),Sc(1.75))@T(135,120)),(0,0),5)).copy(); M=T(545,500-8*j)@Sc(1.34+.12*u)
    pull=sm(TUG0-.05,TUG0+.16,t)
    def thr(d,hs):
        a=xy(M,hs[0][0],hs[0][1]); b=xy(M,hs[1][0],hs[1][1]); thread(d,[a,((a[0]+b[0])/2,(a[1]+b[1])/2-3),b],9,amp=3*abs(j)); thread(d,[a,(a[0]-240,a[1]+230),(-60,1500)],(11,30),amp=9*abs(j)+1,t=t); thread(d,[b,(b[0]+70,b[1]+160),(b[0]+30,b[1]+420),(b[0]+90,1960)],(9,12))
    front(d,M,t,0,smile=.15+.6*pull,glare=max(0,1-abs(t-TUG0-.12)*4) if t>TUG0-.1 else 0,tilt=2.5*math.sin(t*1.7)-9*sm(TUG0,TUG0+.14,t),hold=[(-118+22*pull,300+20*math.sin(t*2.4)-26*pull,1.0,1),(112+14*pull,262-14*math.sin(t*2.4)-20*pull,1.0,1)],legs=False,thr=thr); motes(d,t); return d
# ---- 2 in her chair, sewing. The people in the pictures are tied to her needle, and one of them moves
PF=[(846,266,176,232,2),(846,590,176,232,1)]
def wallpics(d,M,t,looks):
    l=Fig(M); [portrait(l,x,y,w,h,s,lk,0,t,sewn=0) for (x,y,w,h,s),lk in zip(PF,looks)]; l.lay(d,None)
def s_who(t):
    a=start['who']; u=(t-a)/(end['who']-a); M=about((560,760),Sc(1.10-.06*u))@T(-46,0); d=warpbg(room(),M); e=SAY['who'][0]; m=word(e,'seamstress')+.2; wallpics(d,M,t,(0,sm(m,m+.18,t)))
    rk=3.2*math.sin((t-a)*2.6+.6); hd=.5+.5*math.sin((t-a)*5.2); L0=[]
    def go(): return seated(d,M,t,rk,hd,2*math.sin(t*2.6))
    ey=go()
    for i,(x,y,w,h,s) in enumerate(PF): p=xy(M,x+w*(.0 if i==0 else .3),y+h*1.0); thread(d,[p,(p[0]-46+30*i,p[1]+150-60*i),(p[0]*.35+ey[0]*.65-34+30*i,(p[1]+ey[1])/2+130),ey],4.5)
    thread(d,[ey,xy(M,905,1110),xy(M,868,1230),xy(M,945,1340),xy(M,962,1480),xy(M,800,1640),xy(M,640,1690),xy(M,560,1790),xy(M,600,1950)],(6,14)); motes(d,t); return d
# ---- small people of the town
def person(l,x,y,s,ph,run_=1.,kind=0,col='#0d1424',face=1):
    l.push(T(x,y)@Sc(s*face,s)); sw=math.sin(ph); k=col
    for q in (0,1):
        a=(sw if q else -sw)*34*run_; b=max(0,math.sin(ph+(0 if q else math.pi)+1.2))*62*run_; h=(0,-92); r=math.radians; kn=(h[0]+46*math.sin(r(a)),h[1]+46*math.cos(r(a))); f=(kn[0]+46*math.sin(r(a-b)),kn[1]+46*math.cos(r(a-b))); l.limb([h,kn,f],19,12,k); l.limb([f,(f[0]+15,f[1]+2)],11,9,k)
    ln=9*run_; l.push(about((0,-92),Rz(ln))); l.blob([(-21,-84),(-24,-130),(-20,-168),(0,-178),(20,-168),(23,-130),(24,-84),(0,-74)] if kind%2 else [(-34,-52),(-25,-110),(-20,-166),(0,-178),(20,-166),(24,-110),(34,-52),(0,-44)],k)
    for q in (0,1): a=(-sw if q else sw)*46*run_+8; r=math.radians; e=(34*math.sin(r(a)),-160+34*math.cos(r(a))); l.limb([(0,-162),e,(e[0]+30*math.sin(r(a+70*run_)),e[1]+30*math.cos(r(a+70*run_)))],14,9,k)
    l.el(2,-203,18,22,k); l.limb([(0,-182),(1,-192)],12,12,k)
    if kind==1: l.rect(-24,-214,52,5,k); l.rect(-14,-240,32,28,k)
    if kind==2: l.el(-15,-212,13,13,k)
    if kind==3: l.line([(-6,-180),(-40-8*sw,-172),(-62,-182+10*sw)],9,k)
    l.pop(); p=l.c.get_matrix().transform_point(0,-112); l.pop(); return p
town=lambda:once('town',lambda:dim(town_bg(),.98))
# ---- 3 the night of the freeze: everyone runs
def s_sign(t):
    a=start['sign']; u=(t-a)/(end['sign']-a); M=cam(None,1.03+.10*u,540,1000); d=warpbg(town(),M); M2=cam(None,1.03+.14*u,540,1050)
    for i,(x0,y,s,k) in enumerate(((-60,1190,.66,2),(-420,1176,.62,1))): l=Fig(M); person(l,x0+(t-a)*300+150,y,s,t*12+i*2.1,1,k,'#22344f'); l.lay(d,None)
    draw(d,once('sg',lambda:(random.seed(3),spr(lambda l:(signs(l,n='6'),l.blob([(200,1768),(260,1728),(330,1712),(410,1732),(470,1768)],'#dcebf5'),l.blob([(620,1768),(680,1728),(750,1712),(830,1732),(890,1768)],'#dcebf5')),[(-5,-6,'#cfe6f5',.5,5)]))[1]),M2@T(0,-215)@about((540,1100),Sc(.86)))
    for i,(x0,y,s,k) in enumerate(((60,1262,1.42,1),(-240,1250,1.35,0),(-560,1268,1.5,2),(-890,1255,1.4,3))):
        l=Fig(M); person(l,x0+(t-a)*430,y,s,t*11.5+i*1.7,1,k,'#070b15'); l.lay(d,[(-7,-4,'#cfe4fb',.8,4)],k=1.)
    g=1.2; snow(d,t*1.6,g,330,2.4); return d
# ---- 4 she ties a thread to every one of them
RUN=[(660,1112,.70,1,1.2),(790,1130,.82,2,0),(870,1106,.68,3,2.),(715,1180,1.10,0,3.1),(860,1200,1.25,1,4.),(955,1136,.86,0,5.2)]
def s_tie(t):
    a=start['tie']; e=SAY['tie'][0]; u=(t-a)/(end['tie']-a); M=cam(None,1.16+.10*u,560,960); d=cv2.GaussianBlur(warpbg(town(),M),(0,0),2.2); fz=sm(word(e,'nobody')-.1,word(e,'nobody')+.9,t); M=cam(None,1+.05*u,300,900)
    B=M@T(235,1262)@Sc(.63)@T(-540,-GY); pl=.5+.5*math.sin((t-a)*4.4); q=.5-.5*math.sin((t-a)*4.4); hs=[(975+70*q,1010-20*q,1),(850+90*pl,1090+30*pl,1)]; P=[xy(B,hs[0][0],hs[0][1]),xy(B,hs[1][0],hs[1][1])]
    order_=[word(e,'she tied')-.2,word(e,'red')-.1,word(e,'thread'),word(e,'every')-.1,word(e,'one of')+.05,word(e,'one of')+.22]; L_=[]
    for i,(x,y,s,k,p) in enumerate(RUN):
        slow=1-fz; ph=(t-a)*11*1+p if fz<=0 else (word(e,'nobody')-.1-a)*11+p+ (t-word(e,'nobody')+.1)*11*max(0,1-fz*.9)*.5; xx=x+(t-a)*9 if fz<=0 else x+(word(e,'nobody')-.1-a)*9; l=Fig(M); w=person(l,xx,y,s*1.12,ph,1-.45*fz,k,'#%02x%02x%02x'%tuple(int(p+(q-p)*fz) for p,q in zip((10,15,28),(150,196,226)))); L_.append((w,s,i))
        l.lay(d,[(-6,-4,'#d5e8ff',.7+.9*fz,4+8*fz)],k=max(.5,s))
    for w,s,i in L_:
        o=sm(order_[i],order_[i]+.28,t)
        if o<=0: continue
        h=P[i%2]; tip=(h[0]+(w[0]-h[0])*o,h[1]+(w[1]-h[1])*o); sag=(1-fz)*(26+14*math.sin(t*7+i)); thread(d,[h,((h[0]+tip[0])/2,(h[1]+tip[1])/2+sag),tip],(6,4),amp=2*fz,t=t)
        if o>=1: cv2.ellipse(d,(int(w[0]),int(w[1])),(max(4,int(24*s)),max(2,int(7*s))),0,0,360,(47,39,201),max(3,int(6*s)),cv2.LINE_AA)
    side(d,B,hs,8+3*math.sin((t-a)*4.4),10*math.sin(t*2),2*math.sin(t*2.2)); thread(d,[P[1],xy(B,800,1300),xy(B,860,1600),xy(B,800,1930),xy(B,860,2030),xy(B,1000,2010),xy(B,940,1975),xy(B,840,2010),xy(B,960,2052),xy(B,1090,2036)],6)
    snow(d,t*1.3,1.,330,1.8); 
    if fz>0: d=cv2.addWeighted(d,1-.16*fz,np.full_like(d,(255,232,205)),.24*fz,0)
    return np.ascontiguousarray(d)
# ---- 5 your bedroom: a thread comes in under the door
FLY=1010
def bed_bg(open_):
    random.seed(5); b=grad([(0,'#20243f'),(.5,'#34395e'),(.525,'#3a4068'),(.53,'#23223a'),(1,'#15131f')]); l=L()
    for x in range(-20,W,108): l.rect(x,0,50,1005,'#2b3054',.55)
    l.rect(0,960,W,50,'#161729'); l.line([(0,962),(W,962)],3,'#5a6494',.6)
    for i in range(-10,22): l.line([(540+(i-6)*80,1010),(540+(i-6)*330,1920)],3,'#0d0c16')
    for y in (1090,1210,1390,1640): l.line([(0,y),(W,y)],2,'#0d0c16',.5)
    l.rect(262,96,556,914,'#121322'); l.rect(296,130,488,880,'#cbd3ff' if open_ else '#4a5080')
    if not open_:
        l.rect(296,130,488,868,'#454a78'); [(l.rect(x,y,176,h,'#383d66'),l.rect(x,y,176,3,'#20233f'),l.rect(x,y,3,h,'#20233f'),l.rect(x+173,y,3,h,'#6c75ab'),l.rect(x,y+h-3,176,3,'#6c75ab')) for x in (338,566) for y,h in ((180,330),(580,360))]; l.el(740,590,17,17,'#b9a266'); l.el(736,585,6,6,'#fff3c8'); l.rect(296,998,488,12,'#e9ecff')
    l.poly([(296,1010),(784,1010),(1010,1500),(70,1500)],'#aeb9f0',.30 if open_ else .10); l.rect(870,330,150,190,'#1a1c30'); l.rect(882,342,126,166,'#4b5283'); l.blob([(890,500),(930,420),(960,455),(985,400),(1006,500)],'#2c3156')
    return bgr(over(b,l,1.2))
def hall_bg():
    b=grad([(0,'#7f8bc4'),(.3,'#aab4e6'),(.55,'#c4ccf5'),(1,'#8a93c4')]); l=L(); l.poly([(0,0),(W,0),(720,420),(360,420)],'#6a75ad'); l.poly([(0,0),(360,420),(360,900),(0,1500)],'#8f99d2'); l.poly([(W,0),(720,420),(720,900),(W,1500)],'#98a2da'); l.poly([(360,900),(720,900),(W,1500),(0,1500)],'#6d76a8'); l.rect(360,420,360,480,'#d3daff')
    for i in (0,1,2): l.line([(360-120*i,900+200*i),(720+120*i,900+200*i)],3,'#5a639a',.6)
    for x in (430,560): l.rect(x,470,90,200,'#eef1ff')
    return bgr(over(b,l,3))
def myhand(l,x,y,s,pinch,rot):
    """your hand, from the lower right, thumb and finger closing on the thread"""
    k='#0b0c16'; l.push(T(x,y)@Rz(rot)@Sc(s)); l.limb([(900,790),(560,500),(330,300),(210,190)],170,96,'#2a3157'); l.limb([(214,196),(196,178)],112,108,'#3d4678'); l.limb([(190,176),(120,108)],74,84,k)
    o=16*(1-pinch); f=lambda q,w:(l.finger(q,w+4,'#5a659c'),l.finger(q,w,k))
    for i,q in enumerate(([(150,150),(60,150),(22,120),(48,92)],[(140,120),(42,106),(8,74),(38,56)],[(128,94),(36,60),(4,34),(26,18)])): f(q,34-i*2)
    l.el(128,112,54,50,k); f([(136,70),(74,10-o),(20,-20-o*1.4),(-10,-2-o)],32); f([(150,118),(92,66+o*.5),(36,36+o),(-6,12+o)],34); l.pop()
def footboard(d):
    draw(d,once('foot',lambda:spr(lambda l:(l.blob([(-60,1980),(-60,1640),(300,1590),(640,1560),(900,1500),(960,1500),(960,1980)],'#1b1e36'),l.limb([(960,1980),(960,1120)],62,52,'#2a2f52'),l.el(960,1078,42,42,'#323860'),l.rect(922,1122,76,16,'#323860'),l.rect(922,1236,76,12,'#323860'),l.line([(-20,1690),(320,1640),(640,1612),(925,1552)],7,'#4a5388')),[(-7,-8,'#dbe2ff',.9,6)])),I_)
    [thread(d,[(931,1166+i*13),(960,1174+i*13),(989,1164+i*13)],11) for i in range(4)]
def s_pull(t):
    a=start['pull']; u=(t-a)/(end['pull']-a); j=sm(PULL,PULL+.16,t)*(1-sm(PULL+.30,PULL+.55,t))+sm(PULL+.62,PULL+.74,t); M=cam(None,1.22+.16*u+.05*j,560,1010); d=warpbg(once('bed0',lambda:bed_bg(False)),M); e=sm(a+.1,PULL-.15,t); hx_,hy=600+240*(1-e)+34*j,1130+150*(1-e)+58*j; hx_+=52*j; hy+=52*j; p=(hx_,hy); s0=xy(M,470,1004)
    tn=sm(PULL,PULL+.1,t); g=1-tn; w=[(s0[0],s0[1]),(430-30*g+90*tn,1060+4*g),(520+70*g-10*tn,1100+34*g),(560,1112+20*g*(1-e)+20*tn),p] if tn<1 else [s0,((s0[0]+p[0])/2,(s0[1]+p[1])/2),p]
    if e<.98: w=[s0,(400,1062),(590,1096),(505,1138),(600,1172)]; thread(d,w,(6,11)); thread(d,[(600,1172),(690,1210),(610,1260),(720,1330)],(11,17))
    else: thread(d,w,(6,11),amp=5*abs(jolt(t,PULL,1,30,6)),t=t); thread(d,[p,(p[0]+20,p[1]+90),(p[0]-60,p[1]+150),(p[0]+70,p[1]+260)],(11,17))
    l=Fig(I_); myhand(l,p[0],p[1],.92,sm(PULL-.35,PULL-.1,t),-6+7*j); l.lay(d,[(-7,-7,'#c3cdfa',.8,6)],k=1.); motes(d,t); return d
# ---- 6 far away, her chair stops
def s_know(t):
    a=start['know']; u=(t-a)/(end['know']-a); tn=a+.52; z=1.22+.34*sm(tn,end['know'],t); M=about((600,620),Sc(z))@T(-30,30)@shake(t,[tn],10); d=warpbg(room(),M); lk=sm(tn+.15,tn+.3,t); wallpics(d,M,t,(lk,lk)); rk=3.2*math.sin((t-a)*3+.3)*(1-sm(a+.15,a+.3,t))-4.5*sm(tn-.04,tn+.05,t); jk=jolt(t,a+.08,1,30,5)
    turned=t>=tn; ey=seated(d,M,t,rk,.9+.4*jk,-6*sm(a+.08,a+.2,t),face=(8-3*sm(tn,tn+.12,t)+2*math.sin(t*2)) if turned else None,smile=.8*sm(tn+.3,tn+.9,t),glare=max(0,1-abs(t-tn-.25)*3) if turned else 0)
    for i,(x,y,w,h,s) in enumerate(PF): p=xy(M,x+w*(.0 if i==0 else .3),y+h); thread(d,[p,(p[0]*.4+ey[0]*.6-20,(p[1]+ey[1])/2+30),ey],5)
    thread(d,[ey,(ey[0]+130,ey[1]+260),(1130,1420)],(7,16),amp=12*abs(jk)+1.2,t=t); motes(d,t); return d
# ---- 7 the walk: hand over hand across the frozen lake
def lake_bg():
    random.seed(61); BW,BH=3400,1920; y=np.linspace(0,1,BH); pos=[0,.25,.47,.545,.55,.66,1]; cs=np.array([hx(c) for c in ('#4a5a92','#8492c6','#c9cff0','#dfe2f8','#a9b6de','#b9c6ea','#5f6c9c')]); g=np.stack([np.interp(y,pos,cs[:,i]) for i in range(3)],1)[...,::-1]; d=(np.repeat(g[:,None],BW,1)*255).astype('u1').copy()
    l=WL(BW,BH); x=-60
    l.blob([(-100,1060)]+[(q,random.uniform(850,940)) for q in range(0,BW+200,240)]+[(BW+200,1060)],'#a3add6')
    while x<BW:
        w=random.uniform(90,170); h=random.uniform(90,190); l.rect(x,1056-h,w,h,'#8f9ac8'); l.poly([(x-10,1058-h),(x+w/2,1056-h-w*.6),(x+w+10,1058-h)],'#8f9ac8'); x+=w+random.uniform(20,220)
    d=lap(d,cv2.GaussianBlur(l.bgra(),(0,0),4)); l=WL(BW,BH)
    for i in range(46): # cracks in the ice and snow lying on it
        x,yy=random.uniform(0,BW),1070+random.random()**1.3*560; s=.4+(yy-1070)/420; P=[(x,yy)]; [P.append((P[-1][0]+random.uniform(40,110)*s,P[-1][1]+random.uniform(-16,16)*s)) for _ in range(4)]; l.line(P,1.4+1.8*s,'#eef2ff',.75)
        if i%2: l.el(random.uniform(0,BW),yy+20,random.uniform(90,220)*s,random.uniform(7,13)*s,'#e6eafc',.75)
    d=lap(d,l.bgra()); l=WL(BW,BH)
    for x in range(330,BW,860): # posts, so her speed can be seen
        l.limb([(x,1130),(x-6,960)],22,16,'#5a679c'); l.blob([(x-22,962),(x-6,944),(x+12,962)],'#f2f5ff'); l.limb([(x+250,1112),(x+246,985)],16,12,'#7280b4')
    return lap(d,l.bgra())
def s_walk(t):
    bg=once('lake',lake_bg); w=W_WALK; a=start['walk']; u=(t-a)/(end['walk']-a); cut=word(WS,'she pulls')-.06; near=t<cut; k=.645+.035*u; X=(w.x(t)-w.x(a))*.66; o=int(X)%2300; d=np.ascontiguousarray(bg[:,o:o+W].copy()); gy=1240 if not near else 1085; zz=1.62; d=warpbg(d,T(540-300*zz*1.0,gy-1240*zz)@Sc(zz)) if near else d; k=k*(zz if near else 1); M=T(300 if not near else 540,gy)@Sc(k)@T(-520,-GY)
    sp=(w.x(t+.02)-w.x(t-.02))/.04; ln=w.lean(t); hs=[(790+x,1075-125*z,g) for x,z,g in w.hands(t)]
    # the two grooves her shoes leave
    for q,(yy,ww) in enumerate(((GY-6,13),(GY+10,17))): p0,p1=xy(M,560,yy),(-20,xy(M,0,yy)[1]); cv2.line(d,(int(p0[0]),int(p0[1])),(int(p1[0]),int(p1[1])),(190,160,140),int(ww*k)+3,cv2.LINE_AA); cv2.line(d,(int(p0[0]),int(p0[1])+4),(int(p1[0]),int(p1[1])+4),(252,246,240),4,cv2.LINE_AA)
    draw(d,once('shd',lambda:spr(lambda l:l.el(540,960,330,30,'#2a3260',.55),bl=14)),T(*xy(M,540,GY+2))@Sc(k*1.15)@T(-540,-960))
    gr=max([math.exp(-(t-g)*9)*(t>=g) for g in w.grabs(a-1,t)]+[0]); ty=1075
    fx,fy=xy(M,2300,1010); hh=sorted(hs,key=lambda h:h[0]); held=[h for h in hs if h[2]>.95]; hb=min(held,key=lambda h:h[0])
    thr=lambda d:thread(d,[xy(M,hb[0],hb[1]),(fx,fy)],8,amp=7*gr+.8,t=t)
    side(d,M,hs,ln,20+sp*.17,-4+5*math.sin(2*math.pi*w.ph(t)),thr=thr)
    p=xy(M,hb[0],hb[1]); nx=xy(M,120-sp*.05,GY-8) if not near else xy(M,190-sp*.05,GY+4); thread(d,[p,xy(M,hb[0]-70,1330),xy(M,640,1690),xy(M,470,GY-20),xy(M,300,GY-2),nx],8)
    l=Fig(I_); needle(l,nx[0],nx[1],-82+4*math.sin(t*9),.9*k/.6); l.lay(d,None)
    for j in range(16): # snow thrown up by the hem and the dragging needle
        q=((t*2.6+j*.37)%1); r=FL[j]; bx=xy(M,(700 if j%2 else 330),GY)[0]; px.dot(d.ctypes.data,W,H,bx-150*q*(.4+r[0])*min(1,sp/300),gy-4-60*q*r[1]*min(1,sp/300),5+12*q,120*(1-q)*min(1,sp/250))
    snow(d,t,.6,170,-1.6); return d
# ---- 8 the thread tightens, the door opens
def s_door(t):
    a=start['door']; u=(t-a)/(end['door']-a); M=cam(None,1.02+.10*u,540,760); OP=D1['t']-.42; o=sm(OP,OP+.85,t); d=warpbg(once('bed1',lambda:bed_bg(True)),M); shut=once('bed0',lambda:bed_bg(False))
    # hallway behind the opening
    h=once('hall',hall_bg).copy(); Z=max(0,(t-W_DOOR.t0)/W_DOOR.P); adv=1-math.exp(-.33*max(0,Z+.05*math.sin(2*math.pi*Z)))
    if t>OP: k=.37+.185*adv; F_=T(540+10*math.sin(t*2),905+118*adv)@Sc(k)@T(0,-1290); draw(h,once('shd',lambda:spr(lambda l:l.el(540,960,330,30,'#2a3260',.55),bl=14)),T(540,907+118*adv)@Sc(k*1.1)@T(-540,-960)); hs=front(h,F_,t,max(0,Z),smile=.3+.5*adv,glare=.4,sway=math.sin(math.pi*Z),tilt=4*math.sin(math.pi*Z)); 
    q=np.dstack([h,np.full((H,W),255,'u1')])[130:1010,296:784]; s=Spr.__new__(Spr); s.x,s.y=296,130; s.m=[np.ascontiguousarray(q)]*3; draw(d,s,M)
    if o<1: # the door itself swings away, hinged on the left
        dw=np.ascontiguousarray(shut[130:1010,296:784]); kx=max(.02,1-.93*o); src=np.float32([[0,0],[488,0],[488,880],[0,880]]); x1=488*kx; dst=np.float32([[0,0],[x1,36*o],[x1,880-70*o],[0,880]])+np.float32([296,130]); im=np.dstack([cv2.convertScaleAbs(dw,alpha=1-.45*o),np.full(dw.shape[:2],255,'u1')]); MM=cv2.getPerspectiveTransform(src,dst); im=np.ascontiguousarray(cv2.warpPerspective(im,M@MM,(W,H),flags=cv2.INTER_LINEAR)); px.over(d.ctypes.data,im.ctypes.data,W*H,1.)
        if o>.05: pass
    # thread: slack on the floor, then it lifts and hums
    tt=sm(TIGHT-.05,TIGHT+.16,t); y0=1004; s0=xy(M,470,y0); e0=(938,1180)
    if o>.3 and t>OP: s0=(xy(M,*xy(F_,0,430))[0],min(xy(M,540,1000)[1],xy(M,*xy(F_,0,430))[1]))
    slack=[xy(M,470,1004),(400,1066),(600,1110),(480,1170),(730,1235),(800,1130),e0]; n=[(slack[0][0]+(s0[0]-slack[0][0])*i/6+0,0) for i in range(7)]; tight=[(s0[0]+(e0[0]-s0[0])*i/6,s0[1]+(e0[1]-s0[1])*i/6) for i in range(7)]; P=[(p[0]+(q[0]-p[0])*tt,p[1]+(q[1]-p[1])*tt) for p,q in zip(slack,tight)]
    thread(d,P,(6,17),amp=9*max(0,math.exp(-(t-TIGHT)*3)*(t>TIGHT))+1.5*tt+4*max([math.exp(-(t-g)*8)*(t>=g) for g in W_DOOR.grabs(OP,t)]+[0]),t=t); footboard(d); motes(d,t); return d
# ---- 9 the pictures on her wall
WP=[(70,250,268,400,2),(406,210,268,400,5),(742,250,268,400,1),(70,770,268,400,4),(406,730,268,400,3),(742,770,268,400,0)]
def wall_bg():
    b=grad([(0,'#2c2947'),(.5,'#4a4570'),(1,'#1d1a30')]); l=L()
    for x in range(-40,W,90):
        l.rect(x,0,44,1920,'#3d3960',.8)
        for y in range(60,1900,130): l.el(x+66,y,11,18,'#5b558a'); l.el(x+66,y-22,5,8,'#5b558a'); l.line([(x+66,y+18),(x+66,y+44)],2,'#5b558a')
    b=over(b,l,1); l=L(); [l.rect(x-10,y+2,w+44,h+44,'#07060f',.55) for x,y,w,h,_ in WP]; b=over(b,l,12); return bgr(b)
def pics(d,M,t,look,press,sewn=(1,)*6,cloth=None):
    l=Fig(M)
    for i,(x,y,w,h,s) in enumerate(WP): jj=(3*math.sin(t*37+i*2) if press[i]>.05 and press[i]<.95 else 0); portrait(l,x+jj,y,w,h,s,look[i],0,t,empty=(i==5),press=press[i],sewn=sewn[i],cloth=cloth if i==5 else None)
    l.lay(d,None)
def s_wall(t):
    a=start['wall']; e1,e2,e3=SAY['wall']; bg=once('wbg',wall_bg); v=sm(e3['t']-.25,e3['t']+.9,t); pan=sm(a,REV,t); z=1.75-.72*v+.05*(t-REV if t>REV else 0)*(1-v); cx,cy=(210+110*pan)*(1-v)+540*v,(405)*(1-v)+690*v; M=T(540,700-10*v)@Sc(z)@T(-cx,-cy)@shake(t,[REV],7); d=warpbg(bg,M)
    lk=[sm(REV+.02+.10*i,REV+.13+.10*i,t) for i in (0,1,4,2,3,5)]; tg=word(e3,'all together'); pr=[sm(tg+.12*i,tg+.12*i+.3,t) for i in (2,0,3,4,1,9)]; pr[5]=0; sw=[sm(REV+.05+.16*i,REV+.95+.16*i,t) for i in (0,1,4,2,3,5)]; pics(d,M,t,lk,pr,sw,0)
    for i,(x,y,w,h,s) in enumerate(WP):
        if i<5: p=xy(M,x+w*.5,y+h+10); nx=xy(M,-190,(735,712,700,1262,1240)[i]+16*i%23); tw=max(0,1-abs(t-tg-.1*i)*3); thread(d,[p,(p[0]-60,p[1]+26),((p[0]+nx[0])/2,(p[1]*.25+nx[1]*.75)+34*(1-sm(tg-.1,tg+.2,t))),nx],6*max(1,z*.75),amp=5*tw,t=t)
    motes(d,t); return d
def s_empty(t):
    a=start['empty']; u=(t-a)/(end['empty']-a); z=1.75+.55*u; M=T(540,690)@Sc(z)@T(-876,-965); d=warpbg(once('wbg',wall_bg),M); pics(d,M,t,[1]*6,[1,1,1,1,1,0],cloth=min(1,max(0,(t-a-.12)/.62))); x,y,w,h,_=WP[5]; p=xy(M,x+w*.5,y+h*.80); e=SAY['empty'][0]; q=sm(word(e,'still')-.1,word(e,'empty')+.2,t)
    # the thread leaves the outline's chest and comes to you
    c=(p[0]+(410-p[0])*q,p[1]+(1050-p[1])*q); l=Fig(I_); 
    if t>a+.5: thread(d,[p,((p[0]+c[0])/2+70*(1-q),(p[1]+c[1])/2+60*(1-q)),c],(8,8+26*q),amp=5*math.exp(-abs(t-word(e,'empty'))*4),t=t); 
    if t<a+.5: pass
    elif q<1: ang=math.degrees(math.atan2(c[1]-p[1],c[0]-p[0]+1e-6))+90; needle(l,c[0],c[1],ang if q>.02 else 180,1.0+.1*q)
    else: needle(l,c[0],c[1],196,1.1)
    l.lay(d,None); motes(d,t); return d
# ---- 10 she pulls back
def s_end(t):
    a=start['end']; e=SAY['end'][0]; P=W_END; Z=max(0,(t-P.t0)/P.P); n=sm(word(e,'she pulls'),YANK,t); y=sm(YANK-.20,YANK+.14,t); adv=Z+.13*math.sin(2*math.pi*(Z-.25)); z=1.02+.075*adv+.25*n+2.5*y; d=once('ebg',lambda:cv2.GaussianBlur(warpbg(room(),about((400,560),Sc(1.45))@T(135,60)),(0,0),4)); d=warpbg(d,cam(None,1+.02*adv+.3*y,540,560)); M=T(540,420+40*n+330*y)@Sc(z)@shake(t,P.grabs(a,t),5)
    gr=max([math.exp(-(t-g)*8)*(t>=g) for g in P.grabs(a,t)]+[0])
    def thr(d,hs): 
        h=sorted(hs,key=lambda h:-h[1]*(h[3]>.5)); q0=xy(M,h[0][0],h[0][1]); q1=xy(M,h[1][0],h[1][1]) if h[1][3]>.5 else q0; sl=[q1,(q1[0]+90,q1[1]+260),(q1[0]+40,q1[1]+560),(q1[0]+130,1960)]; thread(d,sl,(9,13)); (h[1][3]>.5) and thread(d,[q1,q0],9); thread(d,[q0,(540,1960)],(12,40),amp=10*gr+1.5,t=t)
    front(d,M,t,Z,smile=.35+.9*n,glare=.3+.7*n,tilt=5*math.sin(math.pi*Z)*(1-n),sway=math.sin(math.pi*Z),thr=thr,legs=False); motes(d,t)
    return dim(d,1-sm(YANK+.24,YANK+.30,t))
# ---------------- captions
def chunks():
    out=[]
    for e in EV:
        if e['kind']!='say': continue
        ws=e['text'].split(); cost=[len(w)+(5 if w[-1] in ',.:?' else 1.5) for w in ws]; tot=sum(cost)-3; cl=[[]]
        for i,w in enumerate(ws):
            cl[-1].append(i)
            if w[-1] in ',.?' and i<len(ws)-1: cl.append([])
        lines=[]
        for c in cl:
            L_=len(' '.join(ws[i] for i in c)); n=max(1,math.ceil(L_/24.5))
            if n==1: lines.append(c); continue
            best=None; import itertools
            for cut in itertools.combinations(range(1,len(c)),n-1):
                p=[c[x:y] for x,y in zip((0,)+cut,cut+(len(c),))]; q=max(len(' '.join(ws[i] for i in z)) for z in p)
                if best is None or q<best[0]: best=(q,p)
            lines+=best[1]
        for c in lines:
            t0=e['t']+(e['end']-e['t'])*sum(cost[:c[0]])/tot; t1=min(e['end'],e['t']+(e['end']-e['t'])*sum(cost[:c[-1]+1])/tot)+(.25 if c is lines[-1] else 0); out.append((0 if e is SAY['hook'][0] and c is lines[0] else t0,t1,' '.join(ws[i] for i in c).rstrip(',.')))
    return out
CH=chunks(); cc={}
def capimg(tx):
    if tx not in cc:
        s=cairo.ImageSurface(cairo.FORMAT_ARGB32,W,220); c=cairo.Context(s); c.select_font_face('Special Elite'); fs=92; c.set_font_size(fs); w=c.text_extents(tx)[2]
        if w>900: c.set_font_size(fs*900/w); w=900
        x=(W-w)/2; c.move_to(x,130); c.text_path(tx); c.set_source_rgba(0,0,0,.9); c.set_line_width(22); c.set_line_join(cairo.LINE_JOIN_ROUND); c.stroke(); a=np.frombuffer(s.get_data(),'u1').reshape(220,W,4); a[:]=cv2.GaussianBlur(a,(0,0),3)
        s.mark_dirty(); c.move_to(x,130); c.text_path(tx); c.set_source_rgb(.96,.93,.86); c.fill(); s.flush(); cc[tx]=a.copy()
    return cc[tx]



g_=np.mgrid[0:H,0:W]; vig=(np.clip(1.14-.62*(((g_[1]-W/2)/(W*.72))**2+((g_[0]-H*.47)/(H*.70))**2),.22,1)*255).astype('u1')
def frame(sc,t):
    d=np.ascontiguousarray(globals()['s_'+sc](t)); a=start[sc]; g=1.18*(1 if sc in (order[0],'know','wall','empty','end') else sm(a-.03,a+.1,t))
    if sc=='end': g*=1-sm(TOT-.30,TOT-.25,t)
    px.finish(d.ctypes.data,vig.ctypes.data,W*H,int(t*FPS)*7919+12345,g)
    for t0,t1,tx in CH:
        if t0<=t<t1: q=1-.05*(1-sm(t0,t0+.1,t)); im=np.ascontiguousarray(cv2.warpAffine(capimg(tx),np.float32([[q,0,W/2*(1-q)],[0,q,110*(1-q)]]),(W,220))); px.over(d.ctypes.data+1290*W*3,im.ctypes.data,W*220,1)
    return d
if __name__=='__main__':
    if sys.argv[1]=='still':
        o=[]
        for a in sys.argv[3:]: t=float(a); sc=[s for s in order if start[s]<=t][-1]; o.append(cv2.resize(frame(sc,t),(320,569),interpolation=cv2.INTER_AREA))
        n=6; o+= [o[0]*0]*((-len(o))%n); cv2.imwrite(sys.argv[2],np.vstack([np.hstack(o[i:i+n]) for i in range(0,len(o),n)]))
    else:
        for sc in sys.argv[1:]:
            i0=math.ceil(start[sc]*FPS-1e-6); i1=math.ceil(end[sc]*FPS-1e-6)
            p=subprocess.Popen(f'ffmpeg -y -loglevel error -f rawvideo -pix_fmt rgb24 -s {W}x{H} -r {FPS} -i - -vf scale=out_color_matrix=bt709:out_range=tv,format=yuv420p -c:v libx264 -preset veryfast -crf 18 -maxrate 14M -bufsize 20M -threads 1 -g 60 -colorspace bt709 -color_primaries bt709 -color_trc bt709 -video_track_timescale 30000 v_{sc}.mp4',shell=True,stdin=subprocess.PIPE)
            for i in range(i0,i1): p.stdin.write(cv2.cvtColor(frame(sc,i/FPS),cv2.COLOR_BGR2RGB).tobytes())
            p.stdin.close(); assert p.wait()==0; print(sc,i1-i0,flush=True)
