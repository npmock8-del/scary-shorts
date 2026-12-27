from base import *
import make
src=inspect.getsource(make.wick); LN=[x[4:] for x in src.split('\n')[1:]]
ix=lambda a,frm=0:next(n for n,x in enumerate(LN) if n>=frm and x.strip().startswith(a))
def bgcode(cut=()):
    g=dict(globals()); L0=LN[:ix('# figure')]; exec('\n'.join(x for x in L0 if not any(c in x for c in cut)),g); return g['b']
STREET=bgcode(("'#ffb23f'","'#ffb547'"))
WR=lambda s:[(-10*s,2*s,'#ffae45',.6,8*s),(9*s,-5*s,'#a9c2e6',.6,6*s)]
class Part:
    def __init__(p,f,ox,oy,s=2.,rims=None,tex=.07,seed=4):
        random.seed(seed); l=L(); l.c.scale(s,s); l.c.translate(-ox,-oy); f(l); p.s=Spr(l,rims(s*.85) if callable(rims) else rims,tex,3); p.B=T(ox,oy)@Sc(1/s)
def dr(d,p,M,op=1,li=False,clip=None): draw(d,p.s,M@p.B,op,li,clip)
def run(l,a,b,rep=()):
    g=dict(globals()); g.update(l=l,c=l.c,lx=290,ly=1290); s='\n'.join(LN[a:b])
    for x,y in rep: assert x in s,x; s=s.replace(x,y)
    exec(s,g)
F0=ix('# figure'); HD=ix('# hood'); FO=ix('# folds'); AR=ix('# arm to'); CA=ix('# cane'); LA=ix('# lantern'); EY=ix('# eye'); EC=ix('b=char',EY)
random.seed(4)
def f_robe(l): l.blob([(560,820),(660,770),(780,800),(800,940),(720,1040),(600,1050),(548,960)],K); run(l,F0+2,HD,[("(x,1735+18*math.sin(i*2.1))","(x,1655+18*math.sin(i*2.1))"),("1640+random","1575+random"),("(462,1690)","(478,1610)"),("(945,1690)","(936,1610)")]); run(l,FO,AR,[(",(540,1660)]",",(545,1590)]"),(",(700,1680)]",",(700,1600)]"),(",(815,1690)]",",(812,1600)]"),(",(888,1680)]",",(884,1600)]"),("(760,1540,100)","(760,1470,90)")])
def f_head(l): run(l,HD,FO)
def f_arm(l): run(l,AR,CA)
def f_cane(l): l.limb([(950,1190),(965,1450),(958,1760)],20,15,'#0a0a0e'); l.limb([(950,1200),(925,1150),(960,1120),(1000,1160)],20,14,'#0a0a0e')
def f_carm(l): l.limb([(820,930),(925,1085),(948,1195)],78,34,K); l.el(950,1200,24,28,K); [l.finger([(956-i*1,1186+i*11),(976,1190+i*11),(984,1204+i*11)],11,K) for i in range(4)]
def f_lan(l): run(l,LA,EY)
GP=ix('l.rect(212,1195',LA)
def f_glass(l): l.rect(212,1195,156,205,'#d98a22'); l.el(290,1298,72,96,'#ffbe4e')
def f_cage(l): run(l,LA,EY,[(LN[GP].split(';')[0].strip()+'; '+LN[GP].split(';')[1].strip(),'pass')] if ';' in LN[GP] else [(LN[GP].strip(),'pass')])
IR=ix('l.el(284,1298,36,38',EY); LD=ix('l.line([(214,1298)',EY)
def f_white(l): run(l,EY,IR)
def f_iris(l): run(l,IR,LD)
def f_lids(l): run(l,LD,EC)
def f_flame(l): l.blob([(290,1212),(312,1258),(326,1300),(316,1340),(290,1356),(264,1340),(254,1300),(270,1262)],'#fff0b0'); 
def f_flout(l): l.blob([(290,1196),(322,1250),(342,1304),(326,1356),(290,1374),(254,1356),(238,1304),(260,1252)],'#ff9a2c')
P_=dict(robe=Part(f_robe,425,770,1.62,WR),head=Part(f_head,375,710,2.3,lambda s:[(-10*s,2*s,'#ffae45',.6,8*s),(-2*s,-9*s,'#a9c2e6',.35,6*s)]),arm=Part(f_arm,195,950,2.2,WR),cane=Part(f_cane,870,1080,2.2,WR),carm=Part(f_carm,770,880,2.2,WR),
 glass=Part(f_glass,180,1070,3.),cage=Part(f_cage,170,1060,3.,WR),white=Part(f_white,180,1070,3.),iris=Part(f_iris,180,1070,3.),lids=Part(f_lids,180,1070,3.),flame=Part(f_flame,180,1070,3.),flout=Part(f_flout,180,1070,3.))
def f_boot(l): l.limb([(540,700),(540,900)],52,44,K); l.blob([(500,860),(566,862),(574,948),(568,966),(420,966),(414,946),(440,922),(490,908)],'#07080c'); l.rect(414,960,160,12,'#000000'); [l.line([(498,880+i*18),(562,878+i*18)],4,'#2b2f3a') for i in range(3)]; l.line([(424,936),(470,914),(498,900)],3,'#3a3324')
P_['boot']=Part(f_boot,380,660,3.,WR); P_['bootf']=Part(f_boot,380,660,3.,[(-20,4,'#a87430',.4,16)])
def blobl(r,col,p=2.2):
    y,x=np.mgrid[0:H,0:W].astype('f4'); q=np.clip(1-np.hypot(x-540,y-960)/r,0,1)**p; c=np.array(hx(col),'f4')[::-1]; return Spr(raw=np.dstack([q[...,None]*c,(q[...,None]>.003).astype('f4')]))
GLOW=blobl(520,'#ffae3a'); SPOT=blobl(500,'#ffb23f',1.4); DOT=blobl(60,'#ffd27a',1.6)
def glow(d,x,y,r,op,s=None): draw(d,s or GLOW,T(x,y)@Sc(r/(60 if s is not None else 520))@T(-540,-960),op,True)
def xy(M,x,y): v=M@np.array([x,y,1.]); return v[0],v[1]
km=lambda M:math.sqrt(abs(np.linalg.det(M[:2,:2])))
def lantern(d,M,t,eye=0,look=(0,0),lum=1,op=1,wide=1):
    """eye: 0 flame .. 1 open eye. lum: how bright it burns"""
    k=km(M); x,y=xy(M,290,1298); fl=lum*(.9+.06*math.sin(t*11)+.05*math.sin(t*17.3)); glow(d,x,y,430*k,.55*fl*op)
    dr(d,P_['glass'],M,op*(.25+.75*min(1,lum)))
    if eye<1:
        for n,a in (('flout',.9),('flame',1.)):
            q=1+.07*math.sin(t*13+(n=='flame'))+.04*math.sin(t*23); dr(d,P_[n],M@about((290,1356),np.array([[1,.10*math.sin(t*6.3),0],[0,q,0],[0,0,1.]])@Sc(1-.05*math.sin(t*9),1)),a*op*(1-eye)*min(1,lum))
    if eye>0:
        E=M@about((290,1300),Sc(wide,wide*max(.05,eye))); o=op*min(1,eye*3)*(.3+.7*min(1,lum)); dr(d,P_['white'],E,o); dr(d,P_['iris'],E@T(*look),o); dr(d,P_['lids'],E,o)
    dr(d,P_['cage'],M,op); glow(d,x,y,190*k,.16*fl*op)
def body(d,M,t,lean,swing,armup=0,eye=0,look=(0,0),lum=1,nod=0,lx=None,op=1,shift=0,robe=True):
    """M maps rig space with the picture's own coordinates"""
    B=M@about((720,1560),Rz(-lean)); sway=np.array([[1,.03*math.sin(t*2.2)+.0035*(lean-9),0],[0,1,0],[0,0,1.]])
    dr(d,P_['carm'],B,op)
    if robe: dr(d,P_['robe'],B@about((700,900),sway),op)
    HM=B@about((660,890),Rz(lean*.55+nod+1.2*math.sin(t*1.4))); 
    A=B@about((640,985),Rz(lean*.45+armup)); hnd=xy(A,290,1096)
    LMx=T(*hnd)@Rz(swing)@Sc(km(M))@T(-290,-1096)
    lantern(d,LMx,t,eye,look,lum,op); dr(d,P_['arm'],A,op); dr(d,P_['head'],HM,op); e=xy(HM,503,888); glow(d,*e,26*km(M),.9*op,DOT); return B,HM,LMx
def walker(d,M,w,t,eye=0,op=1,lum=1,look=(0,0),gx=0):
    """M maps world with ground y=1760; w drives everything"""
    bx=w.bx(t); mv=1 if t<w.stop else max(0,1-(t-w.stop)*2.5); ln=w.lean(t) if mv==1 else w.lean(w.stop)*mv+8*(1-mv); sw=w.swing(t)*(mv if t<w.stop else math.exp(-(t-w.stop)*1.2)); ft=w.feet(t); B=M@T(bx,0)
    lx,ly=xy(B,230,1762); draw(d,SPOT,T(lx,ly)@Sc(.95*km(M),.20*km(M))@T(-540,-960),.55*lum*op,True)
    bob=10*sum(l for _,l in ft)*mv
    H_=B@about((720,1560),Rz(-ln))
    for i in (1,0): # legs from under the hem to boots that stay planted
        fx,lf=ft[i]; f=xy(M,640+fx,1760-70*lf); h=xy(H_,690+(40 if i else -20),1520); kk=km(M); q=(f[0]+12*kk,f[1]-62*kk); mid=((h[0]+q[0])/2-24*kk*(.4+lf),(h[1]+q[1])/2); p=samp([h,mid,q],8); b=np.zeros(0)
        for w0,c in ((62,(26,20,16) if not i else (20,15,12)),(48,(10,6,5))):
            for u,v in zip(p[:-1],p[1:]): cv2.line(d,(int(u[0]*8),int(u[1]*8)),(int(v[0]*8),int(v[1]*8)),c,max(1,int(w0*kk)),cv2.LINE_AA,3)
        dr(d,P_['bootf' if i else 'boot'],T(*f)@Rz(-24*lf)@Sc(kk*.72)@T(-520,-972),op)
    cx,cl=w.cane(t); hx_=xy(H_,952,1205); fx=xy(M,940+cx,1760-50*cl); dx,dy=fx[0]-hx_[0],fx[1]-hx_[1]; ln_=math.hypot(dx,dy); an=math.degrees(math.atan2(dy,dx))-math.degrees(math.atan2(555,6)); dr(d,P_['cane'],T(*hx_)@Rz(an)@Sc(km(M),ln_/555)@T(-952,-1205),op)
    return body(d,B@T(0,-bob*.6),t,ln,sw,3*math.sin(2*math.pi*w.ph(t))*mv,eye,look,lum,0,op=op)
if __name__=='__main__':
    from steps import *
    b=bgr(STREET); o=[]; w=Walk(0,1.5,430,300)
    for i,t in enumerate((1.5,1.95,2.2,2.5)): d=b.copy(); walker(d,T(w.D*w.ph(t)-(0),0)@np.eye(3),w,t,eye=[0,0,1,.4][i]); o.append(d)
    cv2.imwrite('rig.jpg',np.hstack([cv2.resize(x,(480,853),interpolation=cv2.INTER_AREA) for x in o]))
