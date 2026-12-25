import sys,inspect,math,random,ctypes,numpy as np,cv2
sys.path.insert(0,'../../art-code')
from make2 import *
import make2
cv2.setNumThreads(1)
px=ctypes.CDLL('./px.so'); V_=ctypes.c_void_p;F=ctypes.c_float;I=ctypes.c_int
px.over.argtypes=[V_,V_,I,F]; px.add.argtypes=[V_,V_,I,F]; px.finish.argtypes=[V_,V_,I,ctypes.c_uint32,F]; px.dot.argtypes=[V_,I,I,F,F,F,F]
RIM=[(-10,-8,'#d6efff',.75,8),(10,-4,'#9cc9e6',.45,7)]
def bgr(b): return np.ascontiguousarray((np.clip(b,0,1)[...,::-1]*255).astype('u1'))
class Spr:
    def __init__(s,l=None,rims=RIM,tex=.09,seed=4,raw=None,bl=0):
        if raw is None:
            c,a=l.arr()
            if bl: c,a=blur(c,bl),blur(a,bl)
            if rims is not None:
                z=np.zeros((H,W,3),'f4'); c=np.clip(char(z,l,rims,tex,seed),0,1)
            raw=np.dstack([c[...,::-1],a])
        im=(np.clip(raw,0,1)*255).astype('u1'); ys,xs=np.where(im.max(2)>0)
        s.x,s.y=max(0,xs.min()-2),max(0,ys.min()-2); im=im[s.y:ys.max()+3,s.x:xs.max()+3]
        s.m=[np.ascontiguousarray(im)]
        for _ in range(2): s.m.append(np.ascontiguousarray(cv2.resize(s.m[-1],None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA)))
def T(x,y): return np.array([[1,0,x],[0,1,y],[0,0,1.]])
def Rz(d): a=math.radians(d); return np.array([[math.cos(a),-math.sin(a),0],[math.sin(a),math.cos(a),0],[0,0,1.]])
def Sc(x,y=None): return np.diag([x,x if y is None else y,1.])
def about(p,M): return T(*p)@M@T(-p[0],-p[1])
def draw(d,s,M,op=1,light=False,clip=None):
    k=math.sqrt(abs(np.linalg.det(M[:2,:2])))
    if op<=.004: return
    lv=0 if k>.6 else 1 if k>.3 else 2; im=s.m[lv]; q=s.m[0].shape[1]/im.shape[1]; q2=s.m[0].shape[0]/im.shape[0]
    A=M@T(s.x,s.y)@Sc(q,q2); h,w=im.shape[:2]
    P=(A@np.array([[0,w,w,0],[0,0,h,h],[1,1,1,1.]]))[:2]
    x0,y0=np.maximum(0,np.floor(P.min(1))-1).astype(int); x1=int(min(W,P[0].max()+2)); y1=int(min(H,P[1].max()+2))
    if clip: x0,y0,x1,y1=max(x0,clip[0]),max(y0,clip[1]),min(x1,clip[2]),min(y1,clip[3])
    if x1<=x0 or y1<=y0: return
    A=T(-x0,-y0)@A; o=np.ascontiguousarray(cv2.warpAffine(im,A[:2],(int(x1-x0),int(y1-y0)),flags=cv2.INTER_LINEAR)); r=np.ascontiguousarray(d[y0:y1,x0:x1]); n=r.shape[0]*r.shape[1]
    if light: o=np.ascontiguousarray(o[...,:3]); px.add(r.ctypes.data,o.ctypes.data,n*3,op)
    else: px.over(r.ctypes.data,o.ctypes.data,n,op)
    d[y0:y1,x0:x1]=r
def cam(bg,z,cx,cy):   # zoom keeping (cx,cy) fixed-ish inside frame
    M=np.array([[z,0,cx*(1-z)],[0,z,cy*(1-z)],[0,0,1.]]); return M
def warpbg(bg,M): return np.ascontiguousarray(cv2.warpAffine(bg,M[:2],(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE))
def light(shapes,bl): 
    l=L(); [l.el(*q) for q in shapes]; c,a=l.arr(); c=blur(c,bl) if bl else c; return Spr(raw=np.dstack([c[...,::-1],np.ones((H,W,1),'f4')*(c.max(2,keepdims=True)>.004)]))
# ---------- slice the picture's own drawing code into parts
src=inspect.getsource(make2.sentry); lines=[x[4:] for x in src.split('\n')[1:]]
def sec(a,b):
    i=next(n for n,x in enumerate(lines) if x.strip().startswith(a)); j=next(n for n,x in enumerate(lines) if n>i and x.strip().startswith(b)); return '\n'.join(lines[i:j])
def part(*codes,left=None):
    random.seed(21); l=L(); g=dict(globals()); g.update(l=l,c=l.c)
    for c in codes: exec(c,g)
    return l
def bgcode():
    g=dict(globals()); exec('\n'.join(lines[:next(n for n,x in enumerate(lines) if x.strip().startswith('# cape'))]),g); return g['b']
GATE=bgcode()
capec=sec('# cape behind','# wind-up'); capec=capec.replace('l=L(); ','')
FR={}
FR['cape']=Spr(part(capec),[(-9,-7,'#d2ecff',.6,8)],.06,2)
FR['shaft']=Spr(part("l.limb([(440,760),(220,560)],26,22,'#101725')\nl.el(184,494,30,30,'#101725')"),[(-9,-7,'#d2ecff',.6,8)])
kl=L()   # key bow drawn upright, spun by squashing it
for s_ in (-1,1): kl.el(540+s_*82,960,86,64,'#101725'); kl.el(540+s_*82,960,48,30,'#7c9ab5')
kl.el(540,960,40,40,'#101725'); kl.el(540,960,13,13,'#8fb0c8'); FR['key']=Spr(kl,[(-6,-8,'#d2ecff',.7,6)])
body=sec('# body: low','# carved').replace('l=L()','pass',1); cut=body.index('l.blob([(300,640)')
legc=body[:cut]
for s_,n in ((-1,'legL'),(1,'legR')): FR[n]=Spr(part(legc.replace('for s in (-1,1):','for s in (%d,):'%s_)))
FR['torso']=Spr(part(body[cut:],sec('# carved','# head: tall')))
FR['head']=Spr(part(sec('# head: tall','# arms')),RIM)
arms=sec('# arms','# axe'); axe=sec('# axe','# fist'); fist=sec('# fist','b=char')
def half(l,left):
    l.s.flush(); a=np.frombuffer(l.s.get_data(),'u1').reshape(H,W,4)
    if left: a[:,540:]=0
    else: a[:,:540]=0
    l.s.mark_dirty(); return l
FR['armL']=Spr(half(part(arms,fist),True)); FR['armR']=Spr(half(part(arms,axe),False))
EYES=[(490,456,19,7,'#c9f3ff',1,24),(590,456,19,7,'#c9f3ff',1,-24)]
FR['eyes']=light(EYES,0); FR['eyeglow']=light(EYES+[(490,456,40,12,'#8fdcff',1,24),(590,456,40,12,'#8fdcff',1,-24)],22)
def tick(f,n=3):  # wind-up motion: jerks forward in n clicks
    k=math.floor(f*n); u=min(1,(f*n-k)/.5); u=u*u*(3-2*u); return (k+u)/n
def front(d,M,ph,t,eye=1,turn=0,keyr=None,op=1,still=False):
    k=math.floor(ph); f=tick(ph-k); s=-1 if k%2 else 1; lift=0 if still else math.sin(math.pi*f)
    rock=(-s)*3.0*lift*-1; jit=0 if still else .5*math.sin(t*47)*math.exp(-6*(ph-k))
    B=M@about((540-s*120,1780),Rz(-s*2.6*lift+jit))
    kr=t*2.2 if keyr is None else keyr
    draw(d,FR['cape'],B@about((560,680),np.array([[1,.05*math.sin(t*1.9)-.03*s*lift,0],[0,1+.012*math.sin(t*3.1),0],[0,0,1.]])),op)
    draw(d,FR['shaft'],B,op); c=math.cos(kr); c=math.copysign(max(.12,abs(c)),c)
    draw(d,FR['key'],B@T(184,494)@Rz(-45)@Sc(.95,.95*c)@T(-540,-960),op)
    for n,ss in (('legL',-1),('legR',1)):
        u=lift if ss==s else 0; draw(d,FR[n],(B if u else M@about((540-s*120,1780),Rz(-s*1.2*lift)))@about((540+ss*110,1190),Sc(1+.05*u,1-.17*u)),op)
    draw(d,FR['torso'],B,op)
    HM=B@about((540,560),Rz(turn+(-s*-1.8*lift)))@T(turn*1.2,0); draw(d,FR['head'],HM,op)
    draw(d,FR['armL'],B@about((285,660),Rz((5 if s>0 else -4)*lift)@Sc(1,1-(.12*lift if s>0 else 0))),op)
    draw(d,FR['armR'],B@about((800,660),Rz(-1.5*lift))@T(0,-(46*lift if s<0 else 0)),op)
    fl=.85+.15*math.sin(t*9)*math.sin(t*5.3)
    draw(d,FR['eyeglow'],HM,eye*fl*1.3*op,True); draw(d,FR['eyes'],HM,min(1,eye)*op,True)
# ---------- side view
SD={}
random.seed(5)
l=L(); hem=[(170,1470),(215,1400),(240,1530),(300,1440),(330,1580),(390,1470),(430,1590),(480,1480),(530,1500)]
l.poly(samp([(500,610),(420,800),(330,1080),(250,1280),(170,1470)])+hem+[(560,1100),(560,640)],'#0b0f1c')
for i in range(6): l.line([(500-i*6,680),(440-i*18,1000),(500-i*52,1450)],5,'#1e2c47')
SD['cape']=Spr(l,[(-9,-7,'#d2ecff',.6,8)],.06,2)
def leg(k):
    l=L(); l.blob([(470,1150),(620,1150),(632,1350),(622,1560),(616,1690),(500,1690),(484,1500),(466,1330)],k)
    l.blob([(484,1500),(640,1490),(638,1680),(740,1725),(752,1786),(480,1786)],'#080b13')
    for y in (1530,1600,1665): l.line([(490,y),(636,y-6)],9,'#26354a'); l.rect(575,y-16,26,26,'#7f97ad')
    l.line([(545,1200),(550,1330),(545,1470)],4,'#26354a'); return l
SD['leg']=Spr(leg(K)); SD['legf']=Spr(leg('#03040a'),[(10,-4,'#9cc9e6',.3,7)])
l=L(); l.blob([(440,640),(520,585),(610,590),(672,680),(680,820),(640,980),(636,1110),(690,1330),(600,1310),(520,1335),(410,1320),(452,1110),(432,960),(420,800)],K)
for i in range(6):
    y=720+i*62; l.line([(560,y+14),(620,y+2),(664-i*6,y-22)],9,'#34465d'); l.el(655-i*6,y-14,12,12,'#8ba4ba'); l.el(560,y+14,9,9,'#8ba4ba')
l.rect(446,1090,196,52,'#1a2434'); l.blob([(590,1070),(650,1075),(656,1118),(648,1162),(590,1166),(580,1118)],'#7f97ad'); l.line([(620,1095),(620,1142)],10,'#bfe9ff')
for x in (480,540,610): l.line([(x,1160),(x-6,1310)],4,'#26354a')
l.line([(520,760),(500,830),(528,880),(506,940)],4,'#8fd8ff',.8); SD['torso']=Spr(l)
l=L(); l.limb([(550,620),(560,540)],110,100,K)
l.blob([(470,400),(640,400),(656,440),(692,486),(664,505),(664,520),(650,600),(610,640),(560,628),(520,560),(480,520)],'#0a0f19')
l.line([(560,470),(556,606)],5,'#3c5168'); l.poly([(600,522),(662,520),(655,560),(604,562)],'#8ba7bd')
for q in range(6): l.line([(608+q*10,521),(608+q*9,561)],4,'#070a12')
l.line([(600,541),(660,540)],4,'#070a12'); l.poly([(590,424),(660,446),(650,428),(590,400)],'#1b2638')
for q in range(9): x=580+q*9; l.poly([(x-7,618),(x+4,690+random.uniform(-20,26)),(x+7,612)],'#b6daec')
l.blob([(452,410),(430,300),(436,170),(480,92),(552,66),(620,92),(656,170),(658,300),(648,410),(550,428)],K)
for _ in range(240):
    x=random.uniform(442,646); y=random.uniform(92,395); g=random.uniform(18,38); l.limb([(x,y),(x-6,y+g*.5),(x-14,y+g)],4,1,random.choice(['#141c2b','#1c283b','#0b101a','#263750']))
for i in range(44):
    a=math.pi*(1+i/43); x,y=545+112*math.cos(a),235+165*math.sin(a); l.limb([(x,y),(x+14*math.cos(a)-5,y+16*math.sin(a))],8,1.5,K)
l.line([(452,404),(560,424),(658,402)],16,'#7f97ad'); l.poly([(622,250),(646,300),(638,372),(620,392),(606,300)],'#7f97ad'); SD['head']=Spr(l)
E2=[(634,458,17,7,'#c9f3ff',1,16)]; SD['eyes']=light(E2,0); SD['eyeglow']=light(E2+[(634,458,36,12,'#8fdcff',1,16)],22)
def arm(k):
    l=L(); l.limb([(540,680),(520,850),(545,1040)],108,80,k); l.poly([(486,930),(604,930),(594,1050),(496,1050)],'#0d1420')
    for q in range(3): l.line([(492,955+q*34),(600,950+q*34)],7,'#4d6680')
    l.rect(484,1050,116,16,'#4d6680'); l.el(548,1100,46,46,k); [l.line([(520+i*17,1096),(522+i*17,1130)],3,'#34465d') for i in range(4)]
    l.blob([(462,690),(480,610),(550,585),(620,612),(636,700),(550,745)],'#0b101b')
    for q in range(3): l.line([(474+q*6,690-q*26),(550,712-q*34),(626-q*6,692-q*28)],6,'#4d6680')
    for q in range(4): l.poly([(486+q*34,618),(500+q*32-20,480+abs(q-1)*40),(516+q*34,612)],'#9fcbe4')
    for q in range(6): l.poly([(486+q*22,722),(494+q*22,776+(q*31)%40),(502+q*22,724)],'#a9d3ea')
    return l
SD['arm']=Spr(arm(K))
l=L(); l.limb([(690,980),(330,330)],26,26,'#0a0d15')
for i in range(6): t_=i/5; l.el(690-340*t_,980-614*t_,15,15,'#5b7389')
c=l.c; c.save(); c.translate(372,406); c.rotate(math.radians(-29)); c.translate(-850,-535)
l.blob([(836,470),(900,470),(975,380),(1040,360),(1064,520),(1040,690),(975,660),(900,600),(836,600)],'#1a2536'); l.blob([(985,392),(1040,360),(1064,520),(1040,690),(985,650),(1012,520)],'#c4e4f5'); l.poly([(840,478),(740,540),(840,592)],'#1a2536'); l.poly([(836,440),(850,290),(864,440)],'#c4e4f5'); c.restore()
l.limb([(600,700),(700,840),(690,960)],90,64,K); l.el(690,968,42,40,K); SD['axe']=Spr(l)
l=L(); l.limb([(470,850),(330,850)],28,24,'#101725'); SD['shaft']=Spr(l)
A_=19.; LEG=600.; STEP=2*LEG*math.sin(math.radians(A_))
def side(d,M,ph,t,eye=1,op=1,clip=None,flip=False):
    """M maps rig space where ground y=1786 and foot world-x runs along x. ph in steps; body moves STEP per step."""
    k=math.floor(ph); f=tick(ph-k); th=A_*(1-2*f); x=k*STEP-LEG*math.sin(math.radians(th))+LEG*math.sin(math.radians(A_)); drop=LEG*(1-math.cos(math.radians(th)))
    lift=math.sin(math.pi*f); jit=.6*math.sin(t*47)*math.exp(-6*(ph-k)); B=M@T(x,drop)@about((550,1180),Rz(1.5*math.sin(2*math.pi*f)+jit)); G=M@T(x,drop)
    dr=lambda n,X,o=1,li=False: draw(d,SD[n],X,o*op,li,clip)
    sw=-A_+2*A_*f+13*math.sin(math.pi*f**1.6)
    st=G@about((550,1180),Rz(-th)); sg=G@about((550,1180),Rz(-sw)@Sc(1,1-.05*lift))
    dr('axe',B@about((600,700),Rz(1.5*math.sin(math.pi*(k+f)))))
    dr('cape',B@about((520,640),np.array([[1,-.10+.05*math.sin(t*2.1)-.03*lift,0],[0,1,0],[0,0,1.]])))
    near_st=(k%2==0); dr('legf',sg if near_st else st)
    dr('leg',st if near_st else sg)
    dr('shaft',B); c=math.cos(t*2.4); c=math.copysign(max(.12,abs(c)),c); draw(d,FR['key'],B@T(322,850)@Rz(90)@Sc(.85,.85*c)@T(-540,-960),op,False,clip)
    dr('torso',B); HM=B@about((555,560),Rz(2.5*math.sin(math.pi*(k+f)))); dr('head',HM)
    a=22*math.cos(math.pi*(k+f)); dr('arm',B@about((545,680),Rz(a)))
    fl=.85+.15*math.sin(t*9)*math.sin(t*5.3); draw(d,SD['eyeglow'],HM,eye*fl*1.3*op,True,clip); draw(d,SD['eyes'],HM,min(1,eye)*op,True,clip)
    return x
if __name__=='__main__':
    b=bgr(GATE); o=[]
    for ph in (0.02,.5): d=b.copy(); front(d,cam(b,.8,540,1786),ph,1.3+ph); o.append(d)
    for ph in (0.02,.4,.9): d=b.copy(); side(d,cam(b,.8,540,1786)@T(-200*ph,0),ph,1.3+ph); o.append(d)
    cv2.imwrite('rig.jpg',np.hstack([cv2.resize(x,(400,711),interpolation=cv2.INTER_AREA) for x in o]))
