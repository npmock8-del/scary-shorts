from base import *
import make
src=inspect.getsource(make.stair); LN=[x[4:] for x in src.split('\n')[1:]]
ix=lambda a,frm=0:next(n for n,x in enumerate(LN) if n>=frm and x.strip().startswith(a))
def bgcode():
    g=dict(globals()); exec('\n'.join(LN[:ix('# the child')]),g); return g['b'],g['steps']
BGF,STP=bgcode()
def geom(i): # tread position, extended past the picture's nine steps
    ys,cx,hw=[760.],[735.],[215.]
    for n in range(14): ys.append(ys[-1]+18+n*5+52+n*13); cx.append(cx[-1]-26); hw.append(hw[-1]+30+n*9)
    k=np.arange(15); return np.interp(i,k,ys),np.interp(i,k,cx),np.interp(i,k,hw)
HW2=geom(2)[2]; kz=lambda i:geom(i)[2]/HW2
x0=720; TEAL=lambda s:[(6*s,-9*s,'#b4dadb',.6,7*s),(-9*s,-3*s,'#7fb0b6',.5,7*s)]
class Part:
    def __init__(p,f,ox,oy,s=2.,seed=12,rims=True,tex=.05,raw=None):
        random.seed(seed); l=L(); l.c.scale(s,s); l.c.translate(-ox,-oy); f(l); p.s=Spr(l,TEAL(s*.8) if rims is True else rims,tex,9); p.B=T(ox,oy)@Sc(1/s)
def dr(d,p,M,op=1,li=False,clip=None): draw(d,p.s,M@p.B,op,li,clip)
def tilt(l): c=l.c; c.translate(x0,372); c.translate(-x0,-372)
def f_head(l):
    c=l.c; g=dict(globals()); g.update(l=l,c=c)
    a=ix('l.blob([(x0-80,360)'); b=ix('# sockets'); exec('\n'.join(LN[a:b]),g)
    for s in (-1,1): l.el(x0+s*33,370,22,25,'#12191d')
def f_back(l):
    g=dict(globals()); g.update(l=l,c=l.c); a=ix('l.blob([(x0-80,360)'); b=ix('# sockets'); exec('\n'.join(LN[a:b]),g)
    for i in range(150):
        a=random.uniform(0,6.28); r=random.random()**.5; bx,by=x0+66*r*math.cos(a),350+70*r*math.sin(a); l.limb([(bx,by),(bx+(bx-x0)*.12,by+16),(bx+(bx-x0)*.2+random.uniform(-6,6),by+34)],7,1.2,random.choice(['#0b1014','#141d22','#07090c']))
def f_smile(l):
    l.line([(x0-46,414),(x0-24,430),(x0,435),(x0+24,430),(x0+46,412)],5,'#86a5a7')
    for q in range(11): xx=x0-40+q*8; yy=434-((q-5)/5)**2*17; l.line([(xx,yy-6),(xx,yy+6)],2,'#86a5a7')
def f_grin(l): # wider, for the scares
    p=[(x0-53,400),(x0-31,423),(x0,431),(x0+31,423),(x0+53,399)]; q=[(x0+30,437),(x0,450),(x0-30,437)]
    l.spl(p+q); l.col('#0e1518'); l.c.fill(); l.line(p,4,'#9dbdbf'); l.line([p[0]]+q[::-1]+[p[-1]],4,'#9dbdbf')
    for i in range(13):
        u=(i+.5)/13; xx=x0-51+102*u; e=1-(2*u-1)**2; l.line([(xx,401+29*e),(xx,404+44*e)],2.4,'#9dbdbf')
def f_torso(l,back=False):
    g=dict(globals()); g.update(l=l,c=l.c); a=ix('l.blob([(x0-88,745)'); exec(LN[a],g); l.limb([(x0,480),(x0,430)],42,38,K)
    a=ix('c.save(); l.spl([(x0-90,640)'); b=ix('# arms: long'); code='\n'.join(LN[a:b]); 
    if back: code='\n'.join(LN[a:a+4])
    exec(code,g)
def f_leg(s): 
    def f(l): g=dict(globals()); g.update(l=l,c=l.c); a=ix('# legs, knees'); exec('\n'.join(x.replace('(-1,1)','(%d,)'%s) for x in LN[a:a+5]),g)
    return f
P_=dict(head=Part(f_head,540,190,3.),headb=Part(f_back,540,190,3.),smile=Part(f_smile,540,190,3.,rims=None),grin=Part(f_grin,540,190,3.,rims=None),torso=Part(f_torso,470,420,2.),torsob=Part(lambda l:f_torso(l,True),470,420,2.),lL=Part(f_leg(-1),470,560,2.),lR=Part(f_leg(1),470,560,2.))
def lit(shapes,bl,ox=540,oy=190,s=3.):
    l=L(); l.c.scale(s,s); l.c.translate(-ox,-oy); [l.el(*q) for q in shapes]; c,a=l.arr(); c=blur(c,bl) if bl else c
    p=Part.__new__(Part); p.s=Spr(raw=np.dstack([c[...,::-1],np.ones((H,W,1),'f4')*(c.max(2,keepdims=True)>.004)])); p.B=T(ox,oy)@Sc(1/s); return p
EYE=lit([(x0,370,11,12,'#f3fbfa')],0); GLOW=lit([(x0,370,15,16,'#cfe8ea')],36)
def f_post(l):
    k='#070d11'; l.limb([(60,1230),(60,1930)],92,100,k); l.el(60,1180,62,62,k); l.rect(-10,1240,142,26,k); l.rect(-2,1330,126,16,k); l.rect(0,1700,124,20,k)
POST=Part(f_post,0,0,1.,rims=[(7,-7,'#8fbcc0',.45,7)])
# ---- arms and hands are drawn fresh each frame, dark core with a soft teal edge like the picture
S_=C.ImageSurface(C.FORMAT_ARGB32,W,H); C_=C.Context(S_); C_.set_line_cap(C.LINE_CAP_ROUND); C_.set_line_join(C.LINE_JOIN_ROUND)
Q_=C.ImageSurface(C.FORMAT_ARGB32,W//4,H//4); D_=C.Context(Q_); D_.set_line_cap(C.LINE_CAP_ROUND); D_.scale(.25,.25)
LAY=[(1.,'#46595e'),(.91,'#344347'),(.81,'#232e32'),(.70,'#141b1f'),(.56,'#0a0d10'),(.42,'#05060a')]
def clear(c): c.save(); c.set_operator(C.OPERATOR_CLEAR); c.paint(); c.restore()
def arms(d,A,op=1,shadow=(34,26),lay=LAY,sh=.5):
    """A: list of dict(p=spline points, w0,w1, bones=[finger polylines], fw=finger width, knob)"""
    clear(C_); clear(D_)
    pre=[]
    for a in A:
        q=samp(a['p'],10) if a.get('p') else []; pre.append((a,q))
    def stroke(c,k,hexc,ox=0,oy=0):
        c.set_source_rgb(*hx(hexc))
        for a,q in pre:
            n=len(q)
            for i in range(n-1):
                if hexc!='#000000': u=min(1,max(0,(i-2)/11)); c.set_source_rgb(*[u*v+(1-u)*z for v,z in zip(hx(hexc),hx(K))])
                c.set_line_width((a['w0']+(a['w1']-a['w0'])*i/n)*k); c.move_to(q[i][0]+ox,q[i][1]+oy); c.line_to(q[i+1][0]+ox,q[i+1][1]+oy); c.stroke()
            for kx,ky,r in a.get('knobs',()): c.arc(kx+ox,ky+oy,r*k,0,7); c.fill()
            fw=a['fw']
            for b in a['bones']:
                m=len(b)
                for i in range(m-1):
                    w=fw*(1-.45*i/(m-1)); c.set_line_width(w*k); c.move_to(b[i][0]+ox,b[i][1]+oy); c.line_to(b[i+1][0]+ox,b[i+1][1]+oy); c.stroke()
                    if i: c.arc(b[i][0]+ox,b[i][1]+oy,w*.62*k,0,7); c.fill()
    if shadow:
        stroke(D_,1,'#000000',*shadow); Q_.flush(); m=np.frombuffer(Q_.get_data(),'u1').reshape(H//4,W//4,4)[...,3]; m=cv2.resize(cv2.GaussianBlur(m,(0,0),4),(W,H)); o=np.zeros((H,W,4),'u1'); o[...,3]=m; px.over(d.ctypes.data,o.ctypes.data,W*H,sh*op)
    for k,h_ in lay: stroke(C_,k,h_)
    S_.flush(); m=np.frombuffer(S_.get_data(),'u1'); px.over(d.ctypes.data,m.ctypes.data,W*H,op)
def hand(x,y,ang,ln,fw,spread=16,curl=10,t=0,n=5,tap=0,flip=1):
    B=[]
    for i in range(n):
        a=ang+(i-(n-1)/2)*spread; ll=ln*(1-.13*abs(i-1.7)); q=[(x,y)]; px_,py_=x,y; w=tap*7*math.sin(t*7+i*1.3)
        for j in range(3):
            aa=math.radians(a+(curl*j)*(1 if i>=n/2 else -.3)*flip+w*j); px_+=math.cos(aa)*ll/3; py_+=math.sin(aa)*ll/3; q.append((px_,py_))
        B.append(q)
    return B
def xy(M,x,y): v=M@np.array([x,y,1.]); return v[0],v[1]
def bodyM(b): y,cx,_=geom(b); k=kz(b); return T(cx+37*k,y)@Sc(k)@T(-x0,-918)
def handpos(h,s): y,cx,hw=geom(h); return cx+s*hw*.45,y+14*kz(h)
def eyes_(d,HM,t,eye=1,look=(0,0),lid=1,op=1,big=1):
    fl=.93+.07*math.sin(t*9)*math.sin(t*5.3)
    for s in (-1,1):
        E=HM@T(s*33,0)@about((x0,370),Sc(big,big*max(.04,lid)))
        dr(d,GLOW,E,eye*fl*.9*op,True); dr(d,EYE,E,min(1,eye)*op)
        if lid>.25 and eye>.2:
            c=xy(HM,x0+s*33+look[0],373+look[1]); k=math.sqrt(abs(np.linalg.det(HM[:2,:2]))); cv2.circle(d,(int(c[0]*8),int(c[1]*8)),int(3.4*k*8),(5,5,5),-1,cv2.LINE_AA,3)
def front(d,M,b,hl,hr,t,eye=1,look=(0,0),lid=1,tilt=16,ll=(0,0),jolt=0,grin=0,op=1,tap=1,arm=True,lean=0,nod=0,big=1):
    """b = step his feet are on; hl, hr = steps the hands are on; ll = how high each hand is lifted"""
    k=kz(b); br=1+.008*math.sin(t*2.3); B=M@bodyM(b)@T(0,10*jolt)@about((x0,760),Rz(lean+.8*math.sin(t*1.1))@Sc(1,br*(1-.03*jolt)))
    F=M@bodyM(b)@T(0,5*jolt)
    for n in ('lL','lR'): dr(d,P_[n],F,op)
    dr(d,P_['torso'],B,op)
    HM=B@T(0,nod+6*jolt)@about((x0,440),Rz(tilt+2.*math.sin(t*1.7)+3*jolt)); dr(d,P_['head'],HM,op)
    dr(d,P_['smile'],HM,op*(1-grin)); 
    if grin: dr(d,P_['grin'],HM@about((x0,425),Sc(1,.6+.4*grin)),op*grin)
    eyes_(d,HM,t,eye,look,lid,op,big)
    if not arm: return HM
    A=[]; km=math.sqrt(abs(np.linalg.det(M[:2,:2])))
    for s,h,lf in ((-1,hl,ll[0]),(1,hr,ll[1])):
        S0=np.array(xy(B,x0+s*72,520)); kh=kz(h); q=handpos(h,s); q=np.array(xy(M,q[0],q[1]-lf*150*kh)); kk=k*km; kq=kh*km
        out=np.array([s*(78+30*lf)*kk,0]); m=lambda u,o,dy=0:S0+(q-S0)*u+out*o+np.array([0,dy*kk])
        p=[S0,m(.13,.95),m(.34,1.15),m(.58,.62,-14*lf),m(.80,.40),q]; p=[tuple(v) for v in p]
        fw=22*(k*.35+kh*.45)*km; w0,w1=58*kk,24*(.5*k+.45*kh)*km; sp=samp(p,10)
        A.append(dict(p=p,w0=w0,w1=w1,fw=fw,knobs=[(*sp[16],25*(k*.7+kh*.3)*km),(*sp[34],20*(k*.4+kh*.5)*km),(*q,fw*1.55)],bones=hand(q[0],q[1],90+(-s)*(-20)*1+(lf*-s*14),165*kq*.95,fw,16+6*lf,9 if not lf else -6,t,tap=tap*(1-lf))))
    arms(d,A,op); return HM
# ---- side view: he sits facing right and goes down to the right
RUN,RISE=190.,140.
def sd_body(l):
    # bum on the step at (540,1000); feet one step down
    l.blob([(470,1000),(452,930),(462,830),(500,752),(556,730),(604,760),(618,840),(612,930),(604,1004)],K)
    c=l.c; c.save(); l.spl([(474,960),(458,920),(468,830),(504,756),(556,734),(600,764),(612,850),(604,960)]); c.clip()
    for i in range(9): l.line([(486+i*17,735),(462+i*18,850),(470+i*18,970)],4,'#24363d')
    c.restore()
    for i in range(4): l.el(610-i*1.5,806+i*40,5,6,'#7f9a9c')
    l.limb([(548,745),(566,700)],42,38,K)
def sd_leg(l):
    l.limb([(566,960),(640,890),(700,880),(716,960),(712,1120)],66,40,K); l.blob([(688,1100),(728,1096),(780,1118),(790,1140),(690,1142)],'#0a0d11'); [l.el(752+t_*9,1132,6,7,'#0a0d11') for t_ in range(4)]
def sd_head(l):
    l.blob([(500,640),(500,560),(540,510),(600,505),(648,536),(660,590),(676,622),(662,640),(660,670),(636,706),(590,716),(540,700)],K); l.el(548,630,15,24,'#0d1418')
    for i in range(46):
        a=math.radians(150+i*3.9); r=random.uniform(100,138); cx,cy=576,606; bx,by=cx+74*math.cos(a),cy+84*math.sin(a); l.limb([(bx,by),(cx+r*.93*math.cos(a+.06),cy+r*.95*math.sin(a+.06)),(cx+r*math.cos(a+.2)-6,cy+r*math.sin(a+.2))],15,1.5,K)
    l.el(630,610,20,24,'#12191d'); p=[(596,652),(618,672),(642,674),(664,658)]; l.line(p,5,'#86a5a7')
    for q_ in samp(p,3)[1:-1]: l.line([(q_[0],q_[1]-6),(q_[0],q_[1]+6)],2,'#86a5a7')
SD=dict(body=Part(sd_body,420,560,2.),leg=Part(sd_leg,420,560,2.),head=Part(sd_head,400,430,2.6))
SE=lit([(632,610,10,12,'#f3fbfa')],0,400,430,2.6); SG=lit([(632,610,14,16,'#cfe8ea')],34,400,430,2.6)
def side(d,M,b,ha,hb,t,la=0,lb=0,jolt=0,eye=1,op=1):
    """steps count from 0; step i's tread starts at x=i*RUN, y=i*RISE"""
    B=M@T(b*RUN+95-540,b*RISE-1000)@T(0,9*jolt); X=B@about((540,1000),Rz(4+3*jolt+1.2*math.sin(t*1.3)))
    hx_,hy=0,0; km=math.sqrt(abs(np.linalg.det(M[:2,:2]))); S0=np.array(xy(X,556,790)); A=[]
    for h,lf,far in ((hb,lb,1),(ha,la,0)):
        q=np.array([*xy(M,h*RUN+(118 if far else 70),h*RISE-26-lf*150)]); e=(q-S0); up=np.array([.25,-1])*(120+70*lf)*km
        p=[S0,S0+e*.10+up*.35,S0+e*.36+up*.72,S0+e*.70+up*.62,q]; p=[tuple(v) for v in p]; sp=samp(p,10); fw=20*km
        A.append(dict(p=p,w0=54*km,w1=24*km,fw=fw,knobs=[(*sp[20],25*km),(*q,fw*1.45)],bones=hand(q[0],q[1],28+22*lf,120*km,fw,13,10,t,tap=.5*(1-lf))))
    FAR=[(1.,'#26343a'),(.8,'#141c20'),(.6,'#0a0e11')]
    arms(d,A[:1],op,shadow=None,lay=FAR)
    dr(d,SD['leg'],B@T(-26,-6),op*.9); dr(d,SD['body'],X,op); dr(d,SD['leg'],B,op)
    HM=X@about((566,700),Rz(6+4*math.sin(t*1.5)+5*jolt)); dr(d,SD['head'],HM,op); fl=.94+.06*math.sin(t*9); dr(d,SG,HM,.9*eye*fl*op,True); dr(d,SE,HM,min(1,eye)*op); c=xy(HM,636,612); cv2.circle(d,(int(c[0]*8),int(c[1]*8)),int(3.4*km*8),(5,5,5),-1,cv2.LINE_AA,3)
    arms(d,A[1:],op,shadow=(16,20),sh=.35)
if __name__=='__main__':
    b=bgr(BGF); o=[]
    d=b.copy(); front(d,np.eye(3),2,6,5,1.); dr(d,POST,np.eye(3)); o.append(d)
    d=b.copy(); front(d,np.eye(3),4,7,6,1.5,ll=(0,.8)); o.append(d)
    d=b.copy(); front(d,np.eye(3),6,8.4,8,1.5,grin=1); o.append(d)
    d=(b*0+40).astype('u1'); side(d,T(60,700),1,4,3,1.); o.append(np.ascontiguousarray(d))
    cv2.imwrite('rig.jpg',np.hstack([cv2.resize(x,(480,853),interpolation=cv2.INTER_AREA) for x in o]))
