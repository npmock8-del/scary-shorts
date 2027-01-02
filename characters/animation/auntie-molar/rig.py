from kit import *
import kit
src=inspect.getsource(make2.molar); LN=[x[4:] for x in src.split('\n')[1:]]
def bgcode(n='# wings'):
    g=dict(globals()); i=next(k for k,x in enumerate(LN) if x.strip().startswith(n)); exec('\n'.join(LN[:i]),g); return g['b']
PINK=[(-9,-5,'#ffc4de',.62,7),(9,-5,'#ffc4de',.5,7)]; GOLD=blobl(520,'#ffce6a'); PGLOW=blobl(520,'#ff9fd0')
kit.INK='#5a3459'; INK='#5a3459'; C0,C1='#6d3a6c','#f3c9dd'
def tooth(l,x,y,s,k='#f6e6e4',rot=0):
    c=l.c;c.save();c.translate(x,y);c.rotate(rot);c.translate(-x,-y); l.spl([(x-13*s,y-14*s),(x-5*s,y-18*s),(x,y-14*s),(x+5*s,y-18*s),(x+13*s,y-14*s),(x+12*s,y+3*s),(x+8*s,y+20*s),(x+3*s,y+8*s),(x-3*s,y+8*s),(x-8*s,y+20*s),(x-12*s,y+3*s)]); l.col(k); l.c.fill(); l.line([(x-7*s,y-9*s),(x-8*s,y)],1.8*s,'#c99fae'); c.restore()
def coin(l,x,y,r,spin=1.,tilt=0):
    """gold coin with a tooth stamped on it. spin 1 = facing you, 0 = edge on"""
    l.push(T(x,y)@Rz(tilt)@Sc(max(.10,abs(spin)),1)); l.el(0,r*.07,r*1.01,r*1.01,'#7d5518'); l.el(0,0,r,r,'#e9b84c'); l.el(0,0,r*.86,r*.86,'#a87726'); l.el(0,0,r*.81,r*.81,'#f2c65a')
    for i in range(28): a=i*math.pi/14; l.line([(r*.89*math.cos(a),r*.89*math.sin(a)),(r*.97*math.cos(a),r*.97*math.sin(a))],r*.03,'#a87726')
    tooth(l,r*.03,r*.04,r/32,'#8f621c'); tooth(l,0,0,r/32,'#d29a35'); l.line([(-r*.62,-r*.2),(-r*.45,-r*.5),(-r*.15,-r*.66)],r*.07,'#fff0bd',.9); l.pop()
def wing(l,sd,flap=0,dark=0):
    """one wing from her picture. flap folds it toward the body"""
    l.push(T(540+sd*30,780)@Rz(sd*(-10*flap))@Sc(sd*(1-.42*max(0,flap)+.05*min(0,flap)),1-.05*flap)@T(-570,-780))
    X=lambda v:540+v
    up=[(X(30),760),(X(120),560),(X(300),400),(X(470),330),(X(520),420),(X(470),470),(X(500),560),(X(430),600),(X(440),690),(X(350),720),(X(330),800),(X(200),850)]
    lo=[(X(30),800),(X(180),840),(X(330),900),(X(400),1010),(X(340),1040),(X(350),1140),(X(270),1130),(X(240),1240),(X(170),1160),(X(80),1020)]
    for w,k in ((lo,'#260e2c'),(up,'#2f1336')): l.spl(w); l.col(k if not dark else '#1c0a22',.97); l.c.fill()
    V='#7d447b' if not dark else '#4c284c'
    for q in up[2:10]: l.line([(X(35),765),((X(35)+q[0])/2,(765+q[1])/2-26),q],4,V)
    for q in lo[2:9]: l.line([(X(35),805),((X(35)+q[0])/2,(805+q[1])/2),q],4,V)
    for x,y,r in ((X(330),520,48),(X(250),980,28)): l.el(x,y,r,r,C0); l.el(x,y,r*.7,r*.7,C1 if not dark else '#a87d94'); l.el(x,y,r*.33,r*.33,'#12060f')
    for hx_,hy,r in ((X(210),640,17),(X(390),620,12),(X(180),940,13)): l.el(hx_,hy,r,r*1.4,'#c97fab',.9 if not dark else .4)
    l.pop()
GAPS=((0,3),(0,8),(1,5))   # the three missing teeth: row, place
def tset(n=None,gaps=True):
    """how much of each tooth is showing. n: teeth already in place"""
    o={(0,i):1. for i in range(12)}; o.update({(1,i):1. for i in range(10)})
    if gaps: [o.__setitem__(g,0.) for g in GAPS]
    if n is not None:
        seq=[k for k in sorted(o,key=lambda k:(abs(k[1]-(5.5 if k[0]==0 else 4.5)),k[0])) if o[k]>0]
        for j,k in enumerate(seq): o[k]=min(1,max(0,n-j))
    return o
def tcol(r,i): return '#efdcd6' if r==0 else '#dcc2bc'
def tpos(r,i,turn=0,op=0):
    X=lambda x:538+(x-538)*(1-.14*abs(turn))+turn*46
    if r==0: t=i/11; return X(462+t*158),502+12*math.sin(t*3.14)
    t=i/9; return X(482+t*118),538+14*math.sin(t*3.14)+op*52
def head(l,turn=0,op=0,teeth=None,crown=1.,look=(0,0),lid=1.,brow=0,young=0,seed=51):
    """face centre (538,460). returns the two eye centres"""
    X=lambda x:538+(x-538)*(1-.14*abs(turn))+turn*46; teeth=teeth or tset(); r_=random.Random(seed)
    if young: l.el(538-turn*20,262,74,62,K); l.line([(470,236),(606,290)],6,'#c9a06a'); l.el(466,234,10,10,'#e9b84c')
    l.blob([(420,470),(432,380),(490,320),(560,316),(626,350),(654,430),(650,510),(610,580+op*40),(540,606+op*56),(466,580+op*40)],K)
    if not young:
        for i in range(48):
            a=math.pi*(1.02+i/47*.96); x,y=538+112*math.cos(a),430+108*math.sin(a); ln=r_.uniform(40,120); d=-1 if x<538 else 1; l.limb([(x,y),(x+d*30,y+10-ln*.2),(x+d*r_.uniform(30,70),y+ln*1.6)],9,1.5,K)
    else:
        for q in (-1,1): l.blob([(538+q*118,420),(538+q*104,350),(538+q*40,312),(538,330),(538+q*70,372)],'#17111c')
    if crown>0:
        cx=lambda x:x+turn*16
        l.push(T(0,-240*(1-crown))); l.line([(cx(436),362),(cx(490),322),(cx(538),312),(cx(590),322),(cx(644),366)],12,'#8a6a3c')
        for i in range(9): t=i/8; tooth(l,cx(440+t*200),350-52*math.sin(t*3.14)-14-8*math.sin(t*3.14),1.25+.5*math.sin(t*3.14),'#f6e6e4' if i%3 else '#d8b26a',3.14+(t-.5)*.9)
        l.pop()
    for q in (-1,1): l.el(X(538+q*48),438,30,33,'#170a16'); l.line([(X(538+q*82),398-brow*8),(X(538+q*46),392-brow*4),(X(538+q*16),410+brow*6)],5,'#6a3d6a')
    o=op*52
    l.blob([(X(446),494),(X(495),512),(X(540),516),(X(588),512),(X(634),488),(X(612),560+o*.8),(X(540),590+o),(X(470),560+o*.8)],'#1a0510')
    for (r,i),v in teeth.items():
        x,y=tpos(r,i,turn,op); w=(6.3 if r==0 else 5.6)*(1-.14*abs(turn)); h=20 if r==0 else 17
        if v<=0.02: continue
        y0,y1=(y,y+h*v) if r==0 else (y+h*(1-v),y+h)
        l.poly([(x-w,y0),(x+w,y0),(x+w*(.86 if r==0 else 1),y1-2),(x+w*.5,y1),(x-w*.5,y1),(x-w*(.86 if r==0 else 1),y1-2)],tcol(r,i)); l.line([(x-w*.45,y0+3),(x-w*.5,y1-5)],1.6,'#ffffff',.6)
    ey=[(X(490)+look[0],440+look[1]),(X(586)+look[0],440+look[1])]
    for x,y in ey: l.el(x,y,13,13*lid,'#fff3f8'); lid>.3 and l.el(x+2+look[0]*.5,y+3+look[1]*.5,4.5,4.5,'#000000')
    return ey
def fingers(l,Q,w,k=K,edge=INK):
    for q in Q: l.finger(q,w+3.5,edge)
    for q in Q: l.finger(q,w,k)
def pinch(l,x,y,ang,s=1.,c=True,spin=1.,flip=1,r=50):
    """hand with the coin held between thumb and first finger; ang = where the fingers point"""
    l.push(T(x,y)@Rz(ang)@Sc(s,s*flip)); l.el(6,0,34,30,K)
    fingers(l,[[(6,-20),(66,-104),(142,-128),(196,-96)],[(2,-22),(44,-116),(108,-164),(166,-158)],[(-4,-20),(20,-112),(66,-178),(122,-192)]],12)
    if c: coin(l,158,-4,r,spin,-ang*flip)
    fingers(l,[[(10,-14),(74,-76),(142,-82),(160,-38)],[(4,18),(62,60),(122,62),(152,32)]],14); l.pop()
def limp(l,x,y,ang,s=1.,sp=11,cu=9,flip=1):
    l.push(T(x,y)@Rz(ang)@Sc(s,s*flip)); l.el(4,0,30,24,K); Q=[]
    for i in range(5):
        a=(i-2)*sp; q=[(0,(i-2)*9)]; px_,py_=q[0]; L_=150*(1-.12*abs(i-1.7))*(.62 if i==4 else 1)
        for j in range(3): aa=math.radians(a+cu*j); px_+=math.cos(aa)*L_/3; py_+=math.sin(aa)*L_/3; q.append((px_,py_))
        Q.append(q)
    fingers(l,Q,12.5); l.pop()
def lace(l,x0,x1,y,n,sag=12,r=(16,11)):
    for i in range(n): t=i/(n-1); l.el(x0+(x1-x0)*t,y+sag*math.sin(t*3.14),r[0],r[1],'#4a264c')
def leg(l,hx_,hy,tx,lift,G,near=1):
    """two bones to a pointed toe. she is always on tiptoe"""
    ty=G-46*lift; an=(tx-26-14*lift,ty-58-10*lift); U,F=128,128; dx,dy=an[0]-hx_,an[1]-hy; D=min(U+F-1,math.hypot(dx,dy)); a=math.atan2(dy,dx); b=math.acos(max(-1,min(1,D/(2*U)))); kn=(hx_+U*math.cos(a-b),hy+U*math.sin(a-b))
    k=K if near else '#0a060e'; l.limb([(hx_,hy),kn],34,25,k); l.limb([kn,an],25,16,k); l.el(kn[0],kn[1],15,15,k)
    l.blob([(an[0]-15,an[1]-8),(an[0]+10,an[1]-10),(tx-8,ty-26),(tx+5,ty-3),(tx-4,ty+1),(an[0]+2,ty-20),(an[0]-10,ty-26)],k); l.line([(an[0]-12,ty-34),(an[0]-22,ty-6)],6,k)
    l.line([(an[0]-10,an[1]-4),(an[0]+9,an[1]-6)],4,INK)
def eyeglow(d,M,ey,k=1.):
    for e in ey: x,y=xy(M,*e); glow(d,x,y,34*km(M),.55*k,DOT)
def front(d,M,t,flap=0.,turn=0,tilt=0,op=0,teeth=None,look=(0,0),lid=1.,brow=0,crown=1.,wings=True,neck=0,hands=None,lean=0,gain=1.,young=0,ph=None,rims=PINK,G=1640,hem=1420,low=True,eyes=1.,nk=1.):
    """hands: [(kind,x,y,angle,scale,extra)] screen left first, in her own coordinates"""
    if wings:
        l=Fig(M); [wing(l,s,flap) for s in (-1,1)]; l.lay(d,[(-6,-6,'#ffc4de',.6,6),(6,-6,'#ffc4de',.45,6)] if rims is PINK else rims,gain=gain)
    B=about((540,1050),Rz(lean)); l=Fig(M); l.push(B)
    if low:
        for q in (-1,1): u=(max(0,math.sin(math.pi*(ph+(q>0)))) if ph is not None else 0); l.limb([(540+q*34,1300),(540+q*36,1480-30*u)],32,20,K); y=G-44*u; l.blob([(540+q*36-16,1470-30*u),(540+q*36+16,1470-30*u),(540+q*40+15,y-50),(540+q*40+5,y-6),(540+q*40,y+4),(540+q*40-5,y-6),(540+q*40-15,y-50)],K)
    w=170; l.blob([(448,740),(500,690),(580,690),(632,740),(622,880),(598,1000),(640,1150),(540+w,hem-20),(540+w*.6,hem+6),(540,hem+12),(540-w*.6,hem+6),(540-w,hem-20),(440,1150),(482,1000),(458,880)],K)
    for r in range(7): l.line([(478-r*2,880+r*18),(540,896+r*18),(602+r*2,880+r*18)],3,'#5a3459')
    for i in range(9): x0=490+i*13; l.line([(x0,1020),(x0+(x0-540)*.8,1240),(x0+(x0-540)*2.0,hem-10)],4,'#41204a')
    lace(l,540-118,540+118,1200,11); lace(l,540-162,540+162,1340 if hem>1400 else hem-70,14); lace(l,540-w,540+w,hem-12,15,16)
    l.limb([(540,740),(538,620-neck*.5),(535,560-neck)],48,38,K)
    if not young:
        for i in range(13): u=i/12; tooth(l,462+u*156,745+66*math.sin(u*3.14),.95,('#f6e6e4' if i!=5 else '#d8b26a') if nk==1 else '#33202f')
    else: l.blob([(470,700),(540,742),(610,700),(585,690),(540,712),(495,690)],'#3a2a36'); l.el(540,742,15,18,'#e9b84c'); l.el(540,742,9,11,'#8f621c')
    l.pop(); l.lay(d,rims,gain=gain)
    hs=hands if hands is not None else [('limp',262,1108,120,1.,{}),('limp',734,1200,70,1.,{})]
    def arms(l):
        for i,(kd,hx_,hy,a,s,ex) in enumerate(hs):
            sd=-1 if i==0 else 1; S0=(540+sd*72,760); l.el(S0[0],S0[1],30,32,K); arm(l,S0,(hx_,hy),ex.get('U',270),ex.get('F',270),56,24*s**.5,ex.get('bend',-sd))
            if kd=='limp': limp(l,hx_,hy,a,s,ex.get('sp',13),ex.get('cu',6),ex.get('flip',1))
            elif kd=='pinch': pinch(l,hx_,hy,a,s,ex.get('coin',True),ex.get('spin',1.),ex.get('flip',1))
    behind=[h for h in hs if h[5].get('back')]
    hl=Fig(M); hl.push(B@T(0,-neck)@about((540,600),Rz(tilt))); 
    if hs and hs[0][5].get('front',False)==False: l=Fig(M); l.push(B); arms(l); l.pop(); l.lay(d,rims,gain=gain)
    ey=head(hl,turn,op,teeth,crown,look,lid,brow,young); mt=hl.c.get_matrix(); hl.pop(); hl.lay(d,rims,gain=gain)
    for e in ey: x,y=mt.transform_point(*e); glow(d,x,y,40*km(M),.55*lid*eyes,DOT)
    if hs and hs[0][5].get('front',False): l=Fig(M); l.push(B); arms(l); l.pop(); l.lay(d,rims,gain=gain)
    return mt
def side(d,M,t,w,flutter=0.,turn=.9,tilt=0,still=0.,hands=None,gain=1.,rims=PINK,G=1640,lag=0.,op=0,look=(0,0)):
    """walking to the right on her toes, face turned to you"""
    p=w.ph(t); bob=7*math.cos(2*math.pi*p); ft=w.feet(t); ft=[(540+a,l_) for a,l_ in ft]; B=T(0,bob*.8)@about((540,1040),Rz(9+1.5*math.sin(2*math.pi*p)))
    f=.35+.55*flutter; l=Fig(M); l.push(B@T(-46,10)@about((540,800),Rz(-16-8*flutter)));
    l.push(T(18,-22)@about((540,800),Rz(16))); wing(l,-1,f*.8,1); l.pop(); wing(l,-1,f); l.pop(); l.lay(d,[(-6,-6,'#ffc4de',.6,6),(6,-6,'#ffc4de',.4,6)],gain=gain)
    l=Fig(M); leg(l,536,1352+bob*.5,ft[1][0],ft[1][1],G,0); l.lay(d,rims,gain=gain*.6)
    l=Fig(M); leg(l,548,1352+bob*.5,ft[0][0],ft[0][1],G,1); l.lay(d,rims,gain=gain)
    hs=hands or [(742,905,70),(790,862,62)]
    l=Fig(M); l.push(B); x,y,a=hs[0]; arm(l,(566,772),(x,y),190,190,44,22,1); limp(l,x,y,a,.82,12,8); l.pop(); l.lay(d,rims,gain=gain*.7)
    l=Fig(M); l.push(B); g=-lag
    l.blob([(486,760),(520,696),(576,690),(612,742),(622,830),(590,930),(578,1005),(640,1120),(700,1290),(722+g*.3,1362),(630+g*.4,1384),(520+g*.7,1386),(400+g,1372),(372+g,1330),(430+g*.5,1180),(470,1080),(498,1000),(488,880)],K)
    for r in range(7): l.line([(500+r*1,880+r*18),(560,892+r*18),(600-r*2,876+r*18)],3,'#5a3459')
    for i in range(8): x0=506+i*10; l.line([(x0,1015),(x0+(x0-545)*1.0+g*.3,1190),(x0+(x0-545)*3.6+g*.8,1362)],4,'#41204a')
    for y0,a_,b_ in ((1160,440+g*.4,655),(1275,398+g*.7,695)): lace(l,a_,b_,y0,11,8)
    lace(l,384+g,718+g*.3,1366,14,14)
    l.limb([(548,740),(568,660),(585,600)],48,38,K)
    for i in range(11): u=i/10; tooth(l,512+u*104,738+50*math.sin(u*3.14)+u*6,.85,'#f6e6e4' if i!=4 else '#d8b26a')
    l.pop(); l.lay(d,rims,gain=gain)
    hl=Fig(M); hl.push(B@T(46,10)@about((540,600),Rz(-9+tilt))); ey=head(hl,turn,op,None,1.,look); mt=hl.c.get_matrix(); hl.pop(); hl.lay(d,rims,gain=gain)
    for e in ey: x,y=mt.transform_point(*e); glow(d,x,y,40*km(M),.55,DOT)
    l=Fig(M); l.push(B); x,y,a=hs[1]; l.el(545,772,28,30,K); arm(l,(545,772),(x,y),200,200,50,23,1); pinch(l,x,y,a-20,.72,True,.95); l.pop(); l.lay(d,rims,gain=gain*1.1)
def jar(l,x,y,s=1,n=6,label=None):
    l.push(T(x,y)@Sc(s)@T(-245,-1340)); l.rect(170,1150,150,190,'#8f5c80'); l.rect(180,1160,130,172,'#c98fb0'); r=random.Random(9)
    for k in range(n):
        for i in range(6): tooth(l,194+i*21+(k%2)*6,1318-k*20,.95,r.choice(['#f6e6e4','#ead0cc','#f6e6e4']),r.uniform(-1,1))
    l.rect(160,1128,170,34,'#5a3a2a'); l.line([(184,1172),(184,1310)],5,'#ffffff',.5); l.pop()
if __name__=='__main__':
    from steps import Tip
    bg=bgr(np.clip(bgcode()*1.25,0,1)); o=[]
    d=bg.copy(); front(d,T(540,960)@Sc(.95)@T(-540,-960),0); o.append(d)
    d=bg.copy(); front(d,T(540,900)@Sc(2.0)@T(-540,-520),0,hands=[('limp',330,760,-60,1,{'front':1}),('pinch',640,760,-70,1.,{'front':1,'flip':1})],tilt=-6); o.append(d)
    d=bg.copy(); front(d,T(540,960)@Sc(1.)@T(-540,-900),0,flap=.9,turn=-.8,young=1,crown=0,wings=False,teeth=tset(gaps=False)); o.append(d)
    w=Tip(0,.25)
    for t in (.3,.38,.46,.55): d=(np.ones((H,W,3))*np.array([190,140,210])).astype('u1'); side(d,T(540,1235)@Sc(.8)@T(-540,-1640),t,w,flutter=t%.3*3,lag=40); o.append(d)
    d=bg.copy(); l=Fig(np.eye(3)); coin(l,540,500,200); coin(l,250,900,100,.4,20); jar(l,540,1500,2); pinch(l,700,1000,-90,1.5); l.lay(d,None); o.append(d)
    cv2.imwrite('rig.jpg',np.vstack([np.hstack([cv2.resize(x,(480,853),interpolation=cv2.INTER_AREA) for x in o[i:i+4]]) for i in (0,4)]))
