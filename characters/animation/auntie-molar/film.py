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
def myhand(l,x,y,s,pinch,rot):
    """your hand, from the lower right, thumb and finger closing on the thread"""
    k='#0b0c16'; l.push(T(x,y)@Rz(rot)@Sc(s)); l.limb([(900,790),(560,500),(330,300),(210,190)],170,96,'#2a3157'); l.limb([(214,196),(196,178)],112,108,'#3d4678'); l.limb([(190,176),(120,108)],74,84,k)
    o=16*(1-pinch); f=lambda q,w:(l.finger(q,w+4,'#5a659c'),l.finger(q,w,k))
    for i,q in enumerate(([(150,150),(60,150),(22,120),(48,92)],[(140,120),(42,106),(8,74),(38,56)],[(128,94),(36,60),(4,34),(26,18)])): f(q,34-i*2)
    l.el(128,112,54,50,k); f([(136,70),(74,10-o),(20,-20-o*1.4),(-10,-2-o)],32); f([(150,118),(92,66+o*.5),(36,36+o),(-6,12+o)],34); l.pop()

def warp(bg,z,cx,cy,X=540,Y=700): M=T(X,Y)@Sc(z)@T(-cx,-cy); return warpbg(bg,M),M
def cen(fx,fy,z,X=540,Y=700): return T(X,Y)@Sc(z)@T(-fx,-fy)
room=lambda:once('room',lambda:bgr(np.clip(bgcode()*1.28,0,1)))
def puffs(d,t,n=40,k=.5): motes(d,t,k)
def tint(d,m): return np.ascontiguousarray((d.astype('f4')*np.array(m[::-1],'f4')).clip(0,255).astype('u1'))
def sparkle(d,x,y,r,a):
    if a<=.01: return
    l=Fig(np.eye(3)); c=(x,y); q=r*.09
    for th in (0,90): l.push(T(x,y)@Rz(th)); l.poly([(-r,0),(-q,-q),(0,-q*1.2),(q,-q),(r,0),(q,q),(0,q*1.2),(-q,q)],'#fff6d8',a); l.pop()
    l.lay(d,None); glow(d,x,y,r*1.5,.7*a,GOLD)
# ---- bed pieces
def pillow(l,x,y,s=1.,rot=0,k=('#e6bcd2','#b98aa8','#f6d9e7')):
    l.push(T(x,y)@Rz(rot)@Sc(s)); l.blob([(-250,70),(-262,0),(-235,-72),(-120,-88),(0,-80),(120,-90),(236,-74),(262,0),(250,72),(120,90),(0,82),(-120,90)],k[0]); l.line([(-225,-58),(-110,-74),(0,-66),(112,-76),(222,-60)],5,k[2])
    for a in ([(-190,20),(-100,-10),(-30,14)],[(60,40),(130,4),(200,26)],[(-90,60),(-30,34),(40,60)],[(-236,62),(-205,40)],[(236,62),(205,42)],[(-236,-62),(-206,-44)],[(236,-64),(206,-44)]): l.line(a,4,k[1])
    l.pop()
def quilt(l,y0,yb=1960,k='#4a1f4c',sway=0):
    l.blob([(-60,y0+30),(180,y0-14+sway),(540,y0+14),(900,y0-14-sway),(1140,y0+30),(1160,yb+80),(-80,yb+80)],k); l.blob([(-60,y0+30),(180,y0-14+sway),(540,y0+14),(900,y0-14-sway),(1140,y0+30),(1120,y0+96),(540,y0+84),(-40,y0+96)],'#c993b4')
    for i in range(9):
        for r in range(6): x=20+i*140+(r%2)*60; y=y0+160+r*75; l.poly([(x,y-13),(x+4,y-4),(x+13,y),(x+4,y+4),(x,y+13),(x-4,y+4),(x-13,y),(x-4,y-4)],'#8d4f86')
    for x0 in (160,420,700,930): l.line([(x0,y0+96),(x0+25,y0+230),(x0+5,yb)],7,'#361438')
# ---- 1 she leans over you with the coin
def s_hook(t):
    u=t/end['hook']; e=SAY['hook'][0]; q=sm(word(e,'pillow')-.45,word(e,"don't")-.1,t); sp=sm(word(e,"don't")-.05,word(e,"don't")+.2,t); z=1.72+.10*u+.10*sp
    bg,_=warp(room(),1.18+.05*u,540,620,540,660); d=cv2.GaussianBlur(bg,(0,0),6); M=cen(540,505,z,540,640); y=835-10*math.sin(t*2.2)+34*q; tl=-5+2*math.sin(t*1.5)-7*sp
    front(d,M,t,.12*abs(math.sin(t*9))*(t%1.3<.5),tilt=tl,turn=.12*math.sin(t*1.2),look=(3*q,4*q),op=.10*sp,brow=.4*sp,low=False,hands=[('limp',350+8*math.sin(t*1.7),790-14*sp,-64,.95,{'front':1,'sp':15,'cu':5,'bend':-1,'U':230,'F':230}),('pinch',700+5*math.sin(t*1.9)-4*q,y-30,-62+5*math.sin(t*2)-5*q,1.0+.14*q,{'front':1,'bend':1,'spin':math.cos(.5*math.sin(t*2.6)),'U':230,'F':230})])
    l=Fig(np.eye(3)); l.blob([(-60,1990),(-60,1760),(200,1680),(540,1712),(880,1676),(1140,1770),(1140,1990)],'#8d6080'); l.line([(-20,1758),(200,1698),(540,1728),(880,1694),(1100,1760)],10,'#d9a9c4'); l.lay(d,None); puffs(d,t); return d
# ---- 2 who she is, then who she was
def shop_bg():
    random.seed(12); b=grad([(0,'#3a2018'),(.45,'#8a5230'),(.7,'#5d341f'),(1,'#1f110c')]); l=L(); l.el(540,560,420,420,'#ffb35a'); b=add(b,l,150,.45); l=L()
    for x in range(-20,W,120): l.rect(x,0,4,1300,'#3b2116',.5)
    for y in (420,660,900):
        for x0,x1 in ((-20,300),(780,1100)):
            x=x0+30
            while x<x1-50:
                kd=random.randrange(3); w=random.uniform(54,76); h=random.uniform(84,128)
                if kd<2:
                    l.rect(x,y-h,w,h,'#c98a4e'); l.rect(x+5,y-h+6,w-10,h-8,'#7d4a2a'); hh=h*random.uniform(.4,.8)
                    for r in range(int(hh/11)): [l.el(x+12+i*(w-24)/3,y-8-r*11,9,5.5,random.choice(('#e9b84c','#c9973a','#f2c65a'))) for i in range(4)]
                    l.rect(x-4,y-h-14,w+8,18,'#2c1710'); l.line([(x+10,y-h+14),(x+10,y-16)],4,'#ffe7bd',.55)
                else:
                    for s_ in range(3):
                        for r in range(random.randrange(4,10)): l.el(x+12+s_*25,y-6-r*8,12,5,'#e9b84c' if r%2 else '#a87726')
                x+=w+random.uniform(14,26)
            l.rect(x0,y,x1-x0,20,'#2a150e'); l.line([(x0,y+2),(x1,y+2)],3,'#a9673a')
    b=over(b,l,1.6); l=L()
    l.line([(350,0),(350,118)],5,'#1c0f0a'); l.line([(730,0),(730,118)],5,'#1c0f0a'); l.rect(286,112,508,128,'#1f110b'); l.rect(296,122,488,108,'#c9973a'); l.rect(302,128,476,96,'#28150d'); c=l.c; c.select_font_face('Special Elite'); c.set_font_size(72); w=c.text_extents('MOLAR COINS')[2]; c.set_font_size(72*440/w); w=440; c.move_to(540-w/2,196); l.col('#f2c65a'); c.show_text('MOLAR COINS')
    return bgr(over(b,l,.7))
def counter(l,t,stack,slide,cold=0):
    top,fr=('#7a4a2b','#3d2114') if not cold else ('#7d8fb5','#39456b'); l.rect(-20,1130,1120,44,top); l.line([(-20,1133),(1100,1133)],5,'#d79a5c' if not cold else '#dbe8ff'); l.rect(-20,1174,1120,800,fr)
    for x in (40,390,740): l.rect(x,1230,300,700,'#2c160d' if not cold else '#2b3557'); l.rect(x,1230,300,5,'#6b3d24' if not cold else '#6f83b3')
    # scales, rocking
    a=6*math.sin(t*1.7)*(1-cold); l.limb([(175,1130),(175,850)],14,10,'#c9973a' if not cold else '#9fb4dc'); l.el(175,1128,60,12,'#a87726' if not cold else '#8196c4'); l.el(175,842,13,13,'#f2c65a' if not cold else '#dbe8ff'); r=math.radians(a); p0=(175-110*math.cos(r),856-110*math.sin(r)); p1=(175+110*math.cos(r),856+110*math.sin(r)); l.line([p0,p1],9,'#e9b84c' if not cold else '#b7c8ea')
    for p in (p0,p1): l.line([(p[0]-38,p[1]+128),p,(p[0]+38,p[1]+128)],3,'#c9973a' if not cold else '#9fb4dc'); l.blob([(p[0]-50,p[1]+126),(p[0]+50,p[1]+126),(p[0]+26,p[1]+150),(p[0]-26,p[1]+150)],'#e9b84c' if not cold else '#b7c8ea')
    gc=('#e9b84c','#a87726') if not cold else ('#b9c6dd','#7386ad')
    for x,n in ((905,9),(965,6),(845,stack)):
        for i in range(n): l.el(x,1122-i*13,30,10,gc[1]); l.el(x,1118-i*13,30,10,gc[0])
def s_shop(t):
    a=start['shop']; e1,e2=SAY['shop']; cut=e2['t']-.10
    if t<cut:
        u=(t-a)/(cut-a); op_=sm(a+.05,a+.75,t); ov=.10*math.sin(max(0,t-a-.75)*9)*math.exp(-max(0,t-a-.75)*4); M=cen(540,690,1.16+.10*u,540,690); d,_=warp(room(),1.06+.05*u,540,700,540,700)
        glow(d,540,620,760,.35*op_,PGLOW); front(d,M,t,1.15*(1-op_)+ov,look=(0,2),turn=.3*(1-op_),low=True,hands=[('limp',300-20*op_,1090,112,1.,{'sp':14}),('pinch',745+20*op_,1040,35,.92,{'flip':-1,'spin':math.cos(t*2)})])
        puffs(d,t); return d
    u=(t-cut)/(end['shop']-cut); M=cen(540,700,1.04+.10*u,540,720); d=warpbg(once('shop',shop_bg),M); nv=word(e2,'never'); k=int(max(0,(min(t,nv-.2)-cut-.12)/.34)); fr=min(1,max(0,((min(t,nv-.2)-cut-.12)/.34)%1)); stack=3+k
    pay=sm(nv-.1,nv+.75,t); hx_=845-95; hy=1118-13*stack-60-50*math.sin(math.pi*fr)
    if t>nv-.2: hx_=845-95+(585-750)*pay; hy=1118-13*stack-60+(1085-(1118-13*stack-60))*pay
    B=M@T(0,70); front(d,B,t,wings=False,crown=0,young=1,teeth=tset(gaps=False),tilt=3*math.sin(t*1.6),turn=.55*(1-pay)*1+.0,look=(4*(1-pay),8*(1-pay)+2),rims=AMB,eyes=.5,low=False,hands=[])
    l=Fig(M); counter(l,t,stack,0); l.lay(d,None)
    l=Fig(M); arm(l,(468,830),(345,1092),215,215,56,24,1); limp(l,345,1092,128,.8,13,4); l.lay(d,AMB)
    cx=lambda x:x; l=Fig(M); arm(l,(612,830),(hx_,hy),215,215,56,24,-1); pinch(l,hx_,hy,18+70*pay,.66,True,.9,1 if pay<.4 else 1,46); l.lay(d,AMB)
    glow(d,*xy(M,hx_+95*(1-pay),hy+60*pay),150,.35,GOLD); puffs(d,t,k=.6); return d
AMB=[(-9,-5,'#ffc27a',.75,7),(9,-5,'#ff9d52',.6,7)]; ICE=[(-9,-5,'#d8ebff',.8,7),(9,-5,'#a9c8f5',.6,7)]
# ---- 3 the night of the freeze
def s_sign(t):
    a=start['sign']; u=(t-a)/(end['sign']-a); tk=word(SAY['sign'][0],'froze')+.05; M=cam(None,1.04+.12*u,540,1000)@shake(t,[tk],9); d=warpbg(once('town',lambda:tint(town_bg(),(1.02,.92,1.08))),M)
    n='4' if t<tk else '3'; draw(d,once('sg'+n,lambda:(random.seed(3),spr(lambda l:(signs(l,n=n),l.blob([(200,1768),(260,1728),(330,1712),(410,1732),(470,1768)],'#dcebf5'),l.blob([(620,1768),(680,1728),(750,1712),(830,1732),(890,1768)],'#dcebf5')),[(-5,-6,'#cfe6f5',.5,5)]))[1]),M@T(0,-330)@about((540,1100),Sc(1.10))); 
    f=max(0,1-abs(t-tk)*6); 
    if f>0: glow(d,*xy(M,715,810),300,.7*f)
    snow(d,t*1.6,1.2,330,2.4); return d
# ---- 4 the cold takes her smile
def s_cold(t):
    a=start['cold']; e=SAY['cold'][0]; u=(t-a)/(end['cold']-a); g0=word(e,'took')-.15; gone=(t-g0)/.95*22; z=1.5+.42*sm(a,end['cold'],t); M=cen(540,520,z,540,660); bg=warpbg(once('shopc',lambda:cv2.GaussianBlur(tint(cv2.cvtColor(cv2.cvtColor(shop_bg(),cv2.COLOR_BGR2GRAY),cv2.COLOR_GRAY2BGR),(.95,1.25,1.95)),(0,0),5)),cen(540,520,1.2+.1*u,540,600)); d=bg
    n=22-max(0,gone); te=tset(n,False); glow(d,540,560,620,.30)
    front(d,M,t,wings=False,crown=0,young=1,teeth=te,tilt=-3+2.2*math.sin(t*31)*.25,op=.35*sm(g0+.2,g0+1.,t),brow=-.5-2.2*sm(g0,g0+.5,t),look=(0,5*sm(g0+.3,g0+.8,t)),rims=ICE,low=False,eyes=.6,hands=[('limp',405,770+30*(1-sm(g0+.5,g0+1.1,t)),-62,.8,{'front':1,'U':220,'F':220,'bend':-1}),('limp',675,770+30*(1-sm(g0+.5,g0+1.1,t)),-118,.8,{'front':1,'U':220,'F':220,'bend':1,'flip':-1})])
    l=Fig(M); seq=[k for k in sorted(tset(None,False),key=lambda k:(abs(k[1]-(5.5 if k[0]==0 else 4.5)),k[0]))]
    for j,k in enumerate(seq):
        s_=(gone-(21-j))/22*.95
        if 0<s_<1.3: x,y=tpos(*k); v=random.Random(j); px_=x+(v.uniform(-60,200))*s_+30*math.sin(s_*5+j); py_=y+20-170*s_*v.uniform(.4,1.1)+40*s_*s_; l.push(T(px_,py_)@Rz(260*s_*v.uniform(-1,1))@Sc(max(.05,1-s_*.75))); l.rect(-6,-9,12,19,'#f4f8ff',1-s_*.7); l.pop()
    l.lay(d,None); fr=once('frost',frost); draw(d,fr,about((540,900),Sc(1.5-.5*sm(a,g0+.9,t))),.95); snow(d,t*1.8,1.1,330,2.6); return d
def frost():
    random.seed(4); l=L()
    def br(x,y,a,n,w):
        if n==0 or w<1: return
        q=(x+math.cos(a)*n,y+math.sin(a)*n); l.line([(x,y),q],w,'#e6f2ff',.8)
        for s in (-1,1): [br(x+(q[0]-x)*f,y+(q[1]-y)*f,a+s*1.05,n*.42,w*.6) for f in (.35,.65)]
        br(q[0],q[1],a+random.uniform(-.2,.2),n*.66,w*.75)
    for i in range(34):
        s=random.randrange(4); p=(random.uniform(0,W),0) if s==0 else (random.uniform(0,W),H) if s==1 else (0,random.uniform(0,H)) if s==2 else (W,random.uniform(0,H)); br(p[0],p[1],math.atan2(960-p[1],540-p[0])+random.uniform(-.5,.5),random.uniform(50,105),5)
    return Spr(l,None)
# ---- 5 she builds a new one
SEQ=[k for k in sorted(tset(),key=lambda k:(abs(k[1]-(5.5 if k[0]==0 else 4.5)),k[0])) if k not in GAPS]
PUT0=start['buy']+.15; PUTP=.205; PUTS=[PUT0+PUTP*(i+1) for i in range(0,16)]
def s_buy(t):
    a=start['buy']; u=(t-a)/(end['buy']-a); i=(t-PUT0)/PUTP+1; n=max(3.,min(19,3+i)); done=sm(PUTS[-1],PUTS[-1]+.25,t); z=2.5-.55*sm(a+.2,PUTS[-1]+.4,t); M=cen(540,520,z,540,640+20*done); bg,_=warp(room(),1.35,540,560,540,600); d=cv2.GaussianBlur(bg,(0,0),6)
    k=min(18,max(3,math.ceil(n)-1)); x,y=tpos(*SEQ[k],0,.30); f=n-math.floor(n) if n<19 else 1; far=math.sin(math.pi*min(1,f)) ; hx_=x+(112+46*far)+120*done; hy=y+150+46*far+190*done; r,ii=SEQ[k]
    front(d,M,t,.1,teeth=tset(n),op=.30*(1-done),tilt=-3+6*done+1.5*math.sin(t*3),look=(0,7*(1-done)),brow=.3*done,low=False,hands=[('limp',385,800,-66,.8,{'front':1,'bend':-1,'U':220,'F':220}),('pinch',hx_,hy,-128,.80,{'front':1,'coin':False,'U':230,'F':230,'bend':1})])
    if done<.5:
        ang=math.radians(-128); cx,cy=hx_+.8*(158*math.cos(ang)+4*math.sin(ang)),hy+.8*(158*math.sin(ang)-4*math.cos(ang)); l=Fig(M); tooth(l,cx,cy,.62,'#fff6f2',.3); l.lay(d,None)
    for p in PUTS:
        if 0<=t-p<.16: q=SEQ[min(18,int(3+(p-PUT0)/PUTP+1+.01)-1)]; X_=tpos(*q,0,.3); sparkle(d,*xy(M,X_[0],X_[1]+8),70*(1-(t-p)/.16)+20,1-(t-p)/.16)
    if t>PUTS[-1]+.15:
        for g_i,g in enumerate(GAPS): pass
    l=Fig(M); jar(l,770,1010,.9,6); l.lay(d,None) if z<0 else None
    puffs(d,t); return d
# ---- 6 the walk
def hall_bg():
    random.seed(21); BW,BH=3500,1920; y=np.linspace(0,1,BH); pos=[0,.3,.64,.645,1]; cs=np.array([hx(c) for c in ('#6d3a70','#a8649d','#b778a8','#5a2f5c','#1f0e24')]); g=np.stack([np.interp(y,pos,cs[:,i]) for i in range(3)],1)[...,::-1]; d=(np.repeat(g[:,None],BW,1)*255).astype('u1').copy(); l=WL(BW,BH)
    for x in range(0,BW,90):
        for yy in range(40,1160,120): o=45 if (yy//120)%2 else 0; l.el(x+o,yy,5,5,'#c98bbb'); l.line([(x+o-14,yy),(x+o+14,yy)],2,'#bd80b0'); l.line([(x+o,yy-14),(x+o,yy+14)],2,'#bd80b0')
    d=lap(d,l.bgra()); gl=WL(BW,BH); l=WL(BW,BH)
    def arch(l,x,y,w,h,k,a=1): c=l.c; c.new_path(); c.move_to(x,y+h); c.line_to(x,y+w/2); c.arc(x+w/2,y+w/2,w/2,math.pi,0); c.line_to(x+w,y+h); c.close_path(); l.col(k,a); c.fill()
    for i,x in enumerate(range(140,BW,640)):
        arch(gl,x-10,120,440,860,'#ffb8dc'); arch(l,x-26,104,472,900,'#4a2450'); arch(l,x,130,420,860,'#f7b3d5')
        if i%2==0: l.el(x+290,330,62,62,'#fff3f9'); l.el(x+264,316,56,56,'#f7b3d5')
        for _ in range(14): r=random.uniform(2,4); l.el(x+random.uniform(40,380),random.uniform(260,800),r,r,'#ffffff')
        l.rect(x+203,130,14,860,'#4a2450'); l.rect(x,560,420,12,'#4a2450'); l.rect(x-50,986,520,24,'#5d3060')
        gl.poly([(x,1245),(x+420,1245),(x+620,1600),(x+40,1600)],'#a8609a')
    l.rect(0,1196,BW,44,'#4a2450'); l.line([(0,1198),(BW,1198)],3,'#d59ac6')
    for yy in (1290,1360,1460,1600,1800): l.line([(0,yy),(BW,yy)],3,'#2a1230',.8)
    for x in range(0,BW,230): l.line([(x,1240),(x+(x%3-1)*10,1290)],2,'#2a1230'); l.line([(x+110,1290),(x+110,1360)],2,'#2a1230'); l.line([(x+40,1360),(x+40,1460)],3,'#2a1230')
    s=cv2.GaussianBlur(cv2.resize(gl.bgra(),None,fx=.25,fy=.25),(0,0),14); s=cv2.resize(s,(BW,BH)); d=(d.astype('f4')+s[...,:3]*.42).clip(0,255).astype('u1'); d=lap(d,l.bgra()); gg=WL(BW,BH)
    for x in range(140,BW,640): gg.poly([(x+10,1245),(x+410,1245),(x+600,1560),(x+60,1560)],'#ffb8dc',.25)
    return lap(d,cv2.GaussianBlur(gg.bgra(),(0,0),8))
NEAR=word(SAY['walk'][0],'fast')-.15
def s_walk(t):
    bg=once('hall',hall_bg); w=WALK; a=start['walk']; k=.80; near=t<NEAR; X=(w.x(t)-w.x(a))*k; off=int(round(X))+60; d=np.ascontiguousarray(bg[:,off:off+W].copy()); px0=400; pin=sm(STOP+.1,end['walk'],t)
    stop=t>=w.stop; tr=.95-1.15*sm(STOP,STOP+.11,t); fl=(.5+.5*math.sin(t*41))*(.55+.45*math.sin(t*6.3)) if not stop else .15
    V=np.eye(3)
    if near: zz=2.15; V=T(480,1120)@Sc(zz)@T(-px0-10,-1236)
    elif t>STOP: V=T(540,640)@Sc(1+.55*pin)@T(-540-(px0+40-540)*pin,-640-(360-640)*pin*.6)
    if near or t>STOP: d=warpbg(d,V)
    M=V@T(px0,1236)@Sc(k)@T(-540,-1640)
    sh=once('shd',lambda:spr(lambda l:l.el(540,960,210,24,'#1a0820',.7),bl=12))
    for aa,l_ in w.feet(t): draw(d,sh,V@T(px0+aa*k,1240)@Sc(.34*(1-.4*l_))@T(-540,-960),1-.5*l_)
    draw(d,sh,V@T(px0-20,1242)@Sc(1.0,.9)@T(-540,-960),.55)
    b1,b2=math.sin(2*math.pi*w.ph(t)),math.cos(2*math.pi*w.ph(t)); hs=[(735,905+10*b1,74+6*b2),(800,850+12*b2,60+7*b1)]
    side(d,M,t,w,flutter=fl,turn=tr,tilt=(-4*sm(STOP,STOP+.12,t)+2*b1*(not stop)),hands=hs,lag=26+6*b2 if not stop else 8,look=(6*(1-sm(STOP,STOP+.08,t)),0),op=0)
    for i,la in enumerate(w.lands(a,t)): # a little dust at each tap
        q=(t-la)/.28
        if 0<=q<1: x0=px0+.56*w.D*k-(w.x(t)-w.x(la))*k; [px.dot(d.ctypes.data,W,H,*xy(V,x0+(j-2)*16*q*2,1236-22*q*(1+j%2)),(4+8*q)*km(V),90*(1-q)) for j in range(5)]
    # the end of your bed slides into view
    wx=(w.x(STOP)-w.x(a))*k-X; bx=735+wx*1.15
    if bx<W+60:
        j=10*jolt(t,CREAK-.02,1,13,4.5); l=Fig(V@T(bx,0)); l.blob([(40,1250),(50,1010),(120,965+j*.6),(230,935-j),(330,950-j*1.3),(460,900),(620,900),(620,1500),(40,1500)],'#3a173d'); l.blob([(44,1060),(60,1000),(120,960+j*.6),(230,930-j),(330,945-j*1.3),(460,895),(620,890),(620,950),(460,960),(330,1005-j),(230,990-j),(120,1016),(60,1050)],'#c993b4'); l.limb([(38,1262),(38,900)],34,30,'#1f0c24'); l.el(38,880,26,26,'#1f0c24'); l.rect(34,1130,640,60,'#1f0c24'); l.rect(44,1190,18,62,'#1f0c24'); l.lay(d,PINK,gain=.8)
    puffs(d,t); return d
PAYE=SAY['pay'][0]
# ---- 7 she pays first
def sleeper(l,x,y,br=0):
    """an adult asleep on their back, seen from the side, blanket up to the chin"""
    l.push(T(x,y)); sk,ln='#2b1730','#7a4f72'
    l.blob([(-170,58),(-196,6),(-176,-54),(-120,-84),(-60,-78),(-20,-30),(-30,40),(-90,84)],'#2a1630')
    l.blob([(-104,64),(-112,0),(-96,-54),(-60,-74),(-30,-70),(-10,-62),(10,-96),(24,-98),(30,-68),(38,-56),(50,-70),(58,-58),(64,-66),(74,-50),(84,-58),(104,-46),(108,-16),(92,16),(96,70),(0,96)],sk)
    l.blob([(-128,70),(-148,0),(-132,-58),(-92,-84),(-48,-84),(-58,-50),(-76,-20),(-70,18),(-84,70)],'#2a1630')
    l.line([(-36,-40),(-24,-32),(-10,-38)],5,ln); l.line([(-44,-58),(-28,-64),(-16,-58)],5,'#3a2038'); l.line([(56,-54),(44,-44)],4,ln); l.el(-46,16,15,22,'#3d2343'); l.line([(-46,6),(-40,16),(-46,26)],4,ln)
    for p in ([(-150,-30),(-110,-66),(-64,-70)],[(-156,6),(-116,-36),(-80,-40)],[(-140,44),(-108,4),(-82,-4)]): l.line(p,5,'#54335a')
    l.blob([(70,20),(110,-22),(200,-44+br),(330,-40+br),(420,0),(420,96),(200,100),(70,92)],sk); l.line([(120,-10),(210,-26+br),(300,-24+br)],5,'#54335a')
    l.blob([(300,20),(330,-52+br),(440,-62+br),(560,-40),(700,10),(720,250),(330,250),(296,150)],'#5b2a5e'); l.line([(306,70),(308,6),(338,-44+br),(440,-54+br),(560,-34),(690,14)],13,'#c993b4'); l.pop()
def s_pay(t):
    a=start['pay']; e=SAY['pay'][0]; u=(t-a)/(end['pay']-a); M0=cam(None,1.03+.17*u,600,900); bg,_=warp(room(),1.25,540,700,540,560); d=cv2.GaussianBlur(warpbg(bg,M0),(0,0),4)
    dn=sm(a,word(e,'pays'),t); sl=sm(word(e,'pays')+.05,word(e,'first')+.25,t); up=sm(word(e,'first')+.45,word(e,'first')+1.0,t); dl=sm(word(e,'deal')-.15,word(e,'deal')+.25,t)
    B=M0@T(150,60+30*dn)@Sc(.98)@T(-0,0); ln=-11*dn+8*up; tl=-10*dn+6*up
    front(d,B,t,.35-.25*dl+.05*math.sin(t*30)*(t%.9<.2),lean=ln,tilt=tl,turn=-.5*(1-dl),look=(-5*(1-dl),9*(1-dl)),op=.12*dl,low=False,hands=[])
    l=Fig(M0); quilt(l,1215); l.lay(d,None); l=Fig(M0); pillow(l,355,1120,1.18,-2); l.lay(d,[(-5,-6,'#ffe6f2',.5,6)]); l=Fig(M0); br=3*math.sin(t*1.9); sleeper(l,300,1040,br); l.lay(d,PINK,gain=.7)
    # her arm comes over, the coin goes under the pillow's edge
    S0=xy(np.linalg.inv(M0)@B@about((540,1050),Rz(ln)),612,765); cx,cy=790-280*sl,(1020+110*dn)+62*sl+14*math.sin(math.pi*sl); cx-=0; hx_,hy=cx+118+150*up,cy-104-210*up; ang=139
    if up<.05:
        l=Fig(M0); coin(l,cx,cy,44,.95,20); l.lay(d,None); glow(d,*xy(M0,cx,cy),170,.5,GOLD)
    l=Fig(M0); l.el(S0[0],S0[1],30,32,K)
    if up<.02: arm(l,S0,(hx_,hy),250,250,56,24,-1); pinch(l,hx_,hy,ang,1.,False,1,-1)
    else:
        mo=xy(np.linalg.inv(M0)@B@about((540,1050),Rz(ln))@about((540,600),Rz(tl)),tpos(0,8,-.5*(1-dl),.12*dl)[0],518); tp=14*max([0]+[math.exp(-abs(t-x)*16) for x in TAPS]); fx,fy=mo[0]+26-tp,mo[1]+10-tp*.3
        wx,wy=fx+118,fy+92; hx2,hy2=(cx+118)*(1-up)+wx*up,(cy-104)*(1-up)+wy*up; arm(l,S0,(hx2,hy2),200,200,56,24,-1); g=139+80*up
        l.push(T(hx2,hy2)@Rz(g)); l.el(4,0,30,24,K); fingers(l,[[(0,16),(50,40),(66,10),(40,-4)],[(0,8),(58,30),(80,4),(52,-10)],[(0,-2),(60,14),(86,-8),(60,-20)]],13); fingers(l,[[(0,-12),(52,-26),(104,-14),(148,0)]],12.5); fingers(l,[[(-6,18),(20,52),(58,52)]],13); l.pop()
    l.lay(d,PINK)
    l=Fig(M0); S1=xy(np.linalg.inv(M0)@B@about((540,1050),Rz(ln)),468,765); l.el(S1[0],S1[1],30,32,K); arm(l,S1,(560,860),200,200,56,24,1); limp(l,560,860,105,.85,13,7); l.lay(d,PINK)
    pk=8*math.sin(math.pi*sl); l=Fig(M0); l.blob([(46,1172),(200,1180),(355,1178-pk),(500,1180-pk),(594,1172-pk*.5),(606,1196),(590,1216),(480,1228),(355,1216),(215,1226),(60,1210)],'#e6bcd2'); l.line([(56,1174),(200,1182),(355,1180-pk),(500,1182-pk),(592,1175-pk*.5)],3,'#c397b2'); l.lay(d,None); l=Fig(M0); quilt(l,1262); l.lay(d,None)
    if sl>.6: q=(sl-.6)/.4; glow(d,*xy(M0,510,1182),130+16*math.sin(t*5)+70*dl,(.45+.3*dl)*q,GOLD)
    puffs(d,t); return d
# ---- 8 I spent mine
HUDY=262
def hud(d,ts,t,y=HUDY,r=56,dx=150,pulse=()):
    """three coins counted along the top"""
    l=Fig(np.eye(3)); 
    for i,t0 in enumerate(ts): (t>=t0) and l.el(540+(i-1)*dx+3,y+7,r+5,r+5,'#12060f',.5)
    for i,t0 in enumerate(ts):
        if t>=t0: q=min(1,(t-t0)/.22); s=1+.5*(1-q)+(.16*max(0,1-abs(t-pulse[i])*5) if len(pulse)>i else 0); coin(l,540+(i-1)*dx,y,r*s,math.cos(4*(1-q)*1.57))
    l.lay(d,None)
    for i,t0 in enumerate(ts):
        q=t-t0
        if 0<=q<.35: glow(d,540+(i-1)*dx,y,190,.9*(1-q/.35),GOLD)
SP=word(SAY['spent'][0],'spent'); SPIN=SP+.18
M1,M2=SAY['more']; T2=word(M1,'second'); T3=word(M2,'third')
def vend_bg():
    random.seed(5); b=grad([(0,'#2b1a4a'),(.5,'#4a2b73'),(1,'#1a0f2e')]); l=L(); l.rect(-20,0,660,1920,'#160b25'); l.rect(0,30,612,1860,'#3b2a66')
    for r in range(6):
        y=330+r*270; l.rect(0,y,612,16,'#20123a')
        for i in range(5): x=30+i*118; k=random.choice(('#c65b9a','#e6a24e','#5aa6b8','#8d6fd0','#d8d0e8')); h=random.uniform(120,170); l.blob([(x,y),(x,y-h*.7),(x+22,y-h*.8),(x+24,y-h),(x+56,y-h),(x+58,y-h*.8),(x+80,y-h*.7),(x+80,y)],k,.85); l.rect(x+4,y-h*.5,72,26,'#f4e8f4',.7)
    b=over(b,l,5); l=L(); l.rect(612,0,40,1920,'#0f0719'); l.rect(652,0,460,1920,'#5b3a8c'); l.rect(652,0,8,1920,'#8f66c9'); l.rect(706,250,320,230,'#170c28'); l.rect(716,260,300,210,'#2c6f6a'); c=l.c; c.select_font_face('Special Elite'); c.set_font_size(64); c.move_to(744,388); l.col('#b9fff0'); c.show_text('1 COIN')
    l.rect(736,610,260,330,'#2c1a47'); l.rect(746,620,240,310,'#9a7fc4'); l.rect(754,628,224,294,'#6d4fa0'); l.rect(852,668,20,190,'#07030c'); l.rect(846,662,4,202,'#d9c8f2'); l.rect(872,662,4,202,'#3b2560')
    for i in range(9): l.el(770+i%3*95,1060+i//3*95,32,32,'#2c1a47'); l.el(770+i%3*95,1056+i//3*95,30,30,'#a98fd6')
    return bgr(over(b,l,.8))
def s_spent(t):
    a=start['spent']; u=(t-a)/(end['spent']-a); M=cam(None,1.04+.10*u,760,760)@shake(t,[SPIN],6); d=warpbg(once('vend',vend_bg),M); g=sm(SPIN+.10,SPIN+.50,t)
    # her face in the glass, where your reflection should be
    if g>0: r=d.copy(); front(r,M@T(306,700)@Sc(1.18)@T(-540,-520),t,.2,tilt=4,low=False,hands=[],turn=.25,look=(5,0)); m=np.zeros((H,W),'f4'); m[:, :]=0; x1=int(xy(M,606,0)[0]); m[:,:x1]=.80*g; d=np.ascontiguousarray((d*(1-m[...,None])+r*m[...,None]).astype('u1'))
    l=Fig(M); l.poly([(60,0),(210,0),(-10,700),(-10,300)],'#ffffff',.06); l.poly([(420,0),(600,0),(240,1900),(60,1900)],'#ffffff',.05); l.lay(d,None)
    q=sm(a+.1,SPIN,t); cx=980-118*q; cy=790-25*q; i_=sm(SPIN-.06,SPIN+.05,t); aw=sm(SPIN+.06,SPIN+.45,t)
    if i_<1: l=Fig(M); coin(l,cx-12*i_,cy-26,54,.55*(1-i_)+.06,0); l.lay(d,None); glow(d,*xy(M,cx,cy-26),170,.5,GOLD)
    l=Fig(M); myhand(l,cx+14+120*aw,cy-6+150*aw,.9,1,14); l.lay(d,[(-7,-7,'#ffd0ea',.8,6)],k=1.); hud(d,[SPIN+.02],t); puffs(d,t,k=.2); return d
# ---- 9 a second coin, then a third
def sheet_bg():
    random.seed(77); b=grad([(0,'#8d5f95'),(.5,'#a874a4'),(1,'#5d3766')]); l=L()
    for i in range(26): x,y=random.uniform(-100,1000),random.uniform(0,1900); w=random.uniform(200,520); p=[(x,y),(x+w*.4,y+random.uniform(-50,50)),(x+w,y+random.uniform(-40,60))]; l.line(p,random.uniform(10,26),'#c795c0',.35); l.line([(q[0]+6,q[1]+16) for q in p],random.uniform(8,20),'#5d3766',.4)
    return bgr(over(b,l,7))
def s_more(t):
    a=start['more']; cut=M2['t']-.12; two=t>=cut; a0=cut if two else a; e1=end['more'] if two else cut; u=(t-a0)/(e1-a0); td=T3 if two else T2; lf=sm(td-.55,td-.05,t); M=cam(None,1.02+.10*u+(.12 if two else 0),540,900)@shake(t,[td],4); d=warpbg(once('sheet',sheet_bg),M)
    # where the coins lie
    CP=[(540,960)]; l=Fig(M); l.blob([(300,830),(780,830),(860,1010),(780,1110),(300,1110),(220,1010)],'#3d1f45',.45*lf); l.lay(d,None,op=1)
    if lf>.02:
        l=Fig(M)
        for x,y in CP: l.el(x+8,y+14,92,88,'#2a1230',.5); coin(l,x,y,88,1,-12 if two else 10)
        l.lay(d,None); sh=max(0,1-abs(t-td-.05)*3); glow(d,*xy(M,*CP[0]),330,.35+.5*sh,GOLD); sparkle(d,*xy(M,CP[0][0]-38,CP[0][1]-46),90,sh)
    py,rot=930-330*lf,(-13 if not two else 12)*lf; l=Fig(M); l.push(T(14,30+40*lf)); pillow(l,540,py,1.5,rot,('#2a1230',)*3); l.pop(); l.lay(d,None,op=.4)
    if two: # long fingers hold the pillow up for you
        l=Fig(M); 
    l=Fig(M); pillow(l,540,py,1.5,rot); l.lay(d,[(-6,-7,'#fff0f7',.45,7)])
    if not two: l=Fig(M); myhand(l,800+10*lf,py+112+30*lf,.9,1,-4); l.lay(d,[(-7,-7,'#ffd0ea',.8,6)],k=1.)
    else:
        l=Fig(M); X_,Y_=250,py+20; arm(l,(-60,300),(X_-96,Y_-70),330,330,60,30,-1); limp(l,X_-96,Y_-70,38,1.25,11,6); l.lay(d,PINK)
    hud(d,[a-9,T2,T3],t)
    if two: # her wings cover the light
        o=sm(cut,cut+.5,t); s_=once('wsh',lambda:wshadow()); im=s_; draw(d,once('wsd',lambda:flat(s_)),T(540,900)@Rz(-8)@Sc(1.55)@T(-540,-760),.34*o)
    puffs(d,t); return d
def wshadow(): l=Fig(np.eye(3)); [wing(l,s,0) for s in (-1,1)]; l.el(540,470,125,160,'#000000'); l.rect(490,600,100,500,'#000000'); return Spr(l,None,bl=16)
def flat(s): q=Spr.__new__(Spr); q.x,q.y=s.x,s.y; q.m=[np.ascontiguousarray(np.dstack([m[...,:3]*0+np.array([12,4,10],'u1'),m[...,3]])) for m in s.m]; [im.__setitem__((slice(None),slice(None),slice(0,3)),(im[...,:3].astype('f4')*im[...,3:]/255).astype('u1')) for im in q.m]; return q
# ---- 10 count the gaps
CT=SAY['count']; N1=[CT[i]['t']+.05 for i in (1,2,3)]
def s_count(t):
    a=start['count']; L_=CT[4]; z=2.15+1.25*sm(a,N1[0]-.1,t)+.16*sm(N1[2],end['count'],t)-.0; pd=sm(word(L_,'she already')-.05,word(L_,'mine')+.1,t); M=cen(540,520+8*pd,z+.25*pd,540,610)@shake(t,[],4); bg,_=warp(room(),1.7,540,560,540,600); d=cv2.GaussianBlur(bg,(0,0),8)
    bl=1-max(0,1-abs(t-(a+1.1))*12); ls=sm(word(L_,'mine')-.05,word(L_,'mine')+.12,t)
    front(d,M,t,.08,tilt=1.2*math.sin(t*1.3)*(1-sm(N1[0]-.4,N1[0]-.1,t)),look=(0,0),lid=max(.05,bl),op=.06+.16*pd,brow=.6*pd,low=False,hands=[],nk=0)
    l=Fig(M); gp=[word(L_,'three gaps')+.14*i for i in range(3)]
    for i,g in enumerate(GAPS):
        if t>=N1[i]:
            x,y=tpos(*g,0,.06+.16*pd); y+=10 if g[0]==0 else 8; q=min(1,(t-N1[i])/.16); pu=.25*max(0,1-abs(t-gp[i])*6); r=15*(2.2-1.2*q+pu); c=l.c; c.new_path(); c.arc(x,y,r,0,7); l.col('#ffce6a',q); c.set_line_width(2.6); c.stroke()
            # the painted number beside it
            tx='123'[i]; c.select_font_face('Reenie Beanie'); c.set_font_size(46); w=c.text_extents(tx)[2]; ox,oy=((-14,-20),(14,-20),(-2,56))[i]; c.move_to(x+ox-w/2,y+oy); c.text_path(tx); l.col('#12060f',.9*q); c.set_line_width(5); c.stroke(); c.move_to(x+ox-w/2,y+oy); l.col('#ffd98a',q); c.show_text(tx)
    l.lay(d,None)
    for i,g in enumerate(GAPS):
        q=(t-N1[i])/.3
        if 0<=q<1: x,y=tpos(*g); glow(d,*xy(M,x,y+10),150,.8*(1-q),GOLD)
    c3=word(L_,'three coins'); hud(d,N1,t,1128,58,160,[c3+.14*i for i in range(3)])
    puffs(d,t); return d
# ---- 11 under your pillow
EE=SAY['end'][0]; BURST=HITS[1]
def s_end(t):
    a=start['end']; u=(t-a)/(end['end']-a); on=word(EE,'or tonight'); ck=word(EE,'check'); sk=.50*sm(on+.02,on+.5,t)+.5*sm(ck-.02,ck+.30,t); M0=cam(None,1.04+.05*u+.12*sm(ck,BURST,t),540,1120)@shake(t,[a],7); d=warpbg(room(),M0); glow(d,540,620,760,.3*(1-sk),PGLOW)
    sp=sm(a-.05,a+.35,t); B=M0@T(0,40+900*sk)@Sc(1.12)@T(-60,-60)
    if sk<1: front(d,B,t,.75-.9*sp+.5*sk,tilt=5*math.sin(t*2)-6*sm(a+.5,a+.8,t),op=.15*sp,look=(0,8),brow=.5,low=False,hands=[('limp',300-60*sp,760-60*sp,-112,1.05,{'sp':17,'cu':4,'flip':-1}),('limp',780+60*sp,760-60*sp,-68,1.05,{'sp':17,'cu':4})])
    rb=sm(ck-.05,BURST-.05,t); bu=sm(BURST-.02,BURST+.22,t); tw=math.sin(t*38)*5*rb*(t%.5<.3)
    l=Fig(M0); l.blob([(-40,1100),(-30,985),(60,955),(1020,955),(1110,985),(1120,1100),(1120,1400),(-40,1400)],'#1a0a1e'); l.line([(-30,982),(60,958),(1020,958),(1110,982)],4,'#8d4f86'); l.lay(d,None)
    l=Fig(M0); quilt(l,1240); l.lay(d,None); pg=.25+.75*rb; glow(d,*xy(M0,540,1215),330+60*rb,pg*(1-bu),GOLD)
    l=Fig(M0); l.el(540,1205,250*(.6+.4*rb),24+34*rb,'#1a0812'); l.lay(d,None); 
    if rb>.15: l=Fig(M0); [l.el(540+s*40,1202,12*min(1,rb*1.5),11*min(1,rb*1.5),'#fff3f8') for s in (-1,1)]; [l.el(540+s*40,1204,4,4,'#000000') for s in (-1,1)]; l.lay(d,None); [glow(d,*xy(M0,540+s*40,1202),60,.6,DOT) for s in (-1,1)]
    l=Fig(M0); pillow(l,540+tw,1120-72*rb-190*bu,1.35,-1+2*rb*math.sin(t*7)-16*bu); l.lay(d,[(-5,-6,'#ffe6f2',.5,6)])
    if bu>0:
        z=.5+5.2*bu**1.6; l=Fig(np.eye(3)); hx_,hy=540+40*bu,1210-40*bu; l.limb([(540,1230),(hx_,hy+120*bu)],60,60+60*z,K); pinch(l,hx_-10*z,hy+60*z,-94,z*.9,False); l.lay(d,PINK,k=min(3,z)); cx,cy=hx_-20,hy-90*z; l=Fig(np.eye(3)); coin(l,540+(cx-540)*(1-bu),cy*(1-bu)+900*bu,46*z*(1+2.6*bu)+60*sm(BURST+.2,BURST+.4,t),math.cos(3.1*(1-bu)),8); l.lay(d,None); glow(d,540+(cx-540)*(1-bu),cy*(1-bu)+900*bu,110*z,.22*(1-.6*bu),GOLD)
    puffs(d,t); return dim(d,1-sm(BURST+.36,BURST+.42,t))
# ---------------- captions
FORCE={"It's from":[2],"She ran the":[5,3,3,3],"So she's":[3,3],"She comes":[4,1,2],"Now count":[2,5],"Three coins. Three":[2,2,2,3],"The next night":[3,5]}
def chunks():
    out=[]
    for e in EV:
        if e['kind']!='say': continue
        ws=e['text'].split(); cost=[len(w)+(5 if w[-1] in ',.:?' else 1.5) for w in ws]; tot=sum(cost)-3; cl=[[]]
        for i,w in enumerate(ws):
            cl[-1].append(i)
            if w[-1] in ',.?' and i<len(ws)-1: cl.append([])
        lines=[]; f_=next((v for k,v in FORCE.items() if e['text'].startswith(k) and sum(v)==len(ws)),None)
        if f_: z=0; cl=[]
        for n_ in f_ or (): lines.append(list(range(z,z+n_))); z+=n_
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
    d=np.ascontiguousarray(globals()['s_'+sc](t)); a=start[sc]; g=1.16*(1 if sc in (order[0],'cold','buy','pay','count','more','end') else sm(a-.03,a+.1,t))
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
