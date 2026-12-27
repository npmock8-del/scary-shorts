import subprocess
from rig import *
from town import town_bg,signs
from steps import *
import cairocffi as cairo
FPS=30; order=list(st); start=st
end={s:(start[order[i+1]] if i+1<len(order) else TOT) for i,s in enumerate(order)}
I_=np.eye(3)
rn=np.random.default_rng(3); FL=rn.random((330,5)).astype('f4')
def snow(d,t,k=1.,n=330,wind=1.):
    for x,y,z,p,q in FL[:n]:
        s=.5+z*z*2.6; yy=((y+t*(.06+.16*z))%1)*(H+60)-30; xx=((x+t*wind*(.05+.10*z)+.012*math.sin(t*1.3+p*9))%1)*(W+60)-30; px.dot(d.ctypes.data,W,H,xx,yy,1.4+s*2.0,(80+130*q)*k*(.9 if z<.8 else .5))
def spr(f,rims=None,bl=0,**k): l=L(); f(l); return Spr(l,rims,bl=bl,**k)
C1={}
def once(n,f):
    if n not in C1: C1[n]=f()
    return C1[n]
def shake(t,bs,g=8): a=sum(g*math.exp(-(t-b)*9)*math.sin((t-b)*45) for b in bs if b<=t<b+.8); return T(a*.25,a)
drift=lambda:spr(lambda l:l.blob([(-80,1812),(160,1770),(420,1800),(700,1772),(960,1806),(1160,1776),(1160,2000),(-80,2000)],'#d5e5f0'),bl=2.5)
def dim(d,g): return cv2.convertScaleAbs(d,alpha=g)
def warpbg_(bg,M): return np.ascontiguousarray(cv2.warpAffine(bg,M[:2],(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE))
def room_bg():
    random.seed(14); b=grad([(0,'#0d0a0f'),(.6,'#1b1418'),(1,'#080507')]); l=L()
    for x in range(20,W,80):
        for y in range(40,1350,100): l.el(x+(40 if (y//100)%2 else 0),y,6,10,'#2a1f25')
    l.rect(0,1420,W,24,'#2b1d1a'); l.rect(0,1444,W,500,'#0f0a0a'); b=over(b,l,1); l=L(); l.el(970,1130,150,190,'#ff9d3c'); b=add(b,l,110,.6); return bgr(b)
def outside(): 
    b=grad([(0,'#1b3454'),(.5,'#6c90b1'),(.62,'#a9c5da'),(1,'#8fb0c8')]); return bgr(b)
def frame_(l):
    k='#0b0809'
    for x in (150,484,818): l.rect(x,220,28,980,k)
    for y in (220,540,860,1172): l.rect(150,y,696,28,k)
    l.rect(110,1196,776,40,'#1c1413'); l.blob([(160,1198),(240,1172),(420,1186),(600,1170),(838,1198)],'#d5e5f0')
    for s,X in ((0,lambda v:v),(1,lambda v:996-v)):
        for i in range(6): x=60+i*26; l.spl([(X(x),170),(X(x+30),170),(X(x+26-i*5),700),(X(x+10-i*9),1050),(X(x+24-i*3),1330),(X(x-4-i*3),1330),(X(x-20-i*9),1050)]); l.col(['#43201f','#2c1415','#532a28'][i%3]); l.c.fill()
    l.rect(30,150,936,20,'#080506')
def sitter(l):  # viewer's person in an armchair, seen from behind
    k='#050304'; l.blob([(270,1960),(262,1560),(300,1430),(420,1390),(580,1390),(700,1430),(738,1560),(730,1960)],'#1d1112'); l.line([(300,1470),(420,1420),(580,1420),(700,1470)],5,'#4a2a28')
    l.limb([(500,1420),(500,1360)],64,60,k); l.blob([(424,1290),(430,1210),(470,1168),(500,1160),(532,1168),(570,1210),(576,1290),(556,1356),(500,1382),(444,1356)],k); [l.line([(440+i*12,1190+abs(i-5)*5),(436+i*12.8,1330)],3,'#2a1a16') for i in range(11)]
    for i in range(4): l.el(390+i*74,1520,9,9,'#4a2a28')
def lamp(l): l.poly([(900,1040),(1040,1040),(1080,1180),(860,1180)],'#e08a34'); l.poly([(915,1050),(1025,1050),(1050,1170),(890,1170)],'#ffc46a'); l.rect(962,1180,16,230,'#1a0f0c'); l.rect(860,1400,230,24,'#1a0f0c')

class WL(L): # wide drawing surface
    def __init__(s,w,h): s.w,s.h=w,h; s.s=C.ImageSurface(C.FORMAT_ARGB32,w,h); s.c=C.Context(s.s); s.c.set_line_cap(C.LINE_CAP_ROUND); s.c.set_line_join(C.LINE_JOIN_ROUND)
    def bgra(s): s.s.flush(); return np.frombuffer(s.s.get_data(),'u1').reshape(s.h,s.w,4).copy()
def lap(d,s): a=s[...,3:].astype('u2'); return (d*(255-a)//255+s[...,:3]).clip(0,255).astype('u1')

def blink(t): return max([sm(b-.03,b+.03,t)*(1-sm(b+.17,b+.23,t)) for b in BLINKS])
street=lambda:once('st',lambda:bgr(STREET))
# ---- 1 his face and the lantern, already close
def s_hook(t):
    u=t/end['hook']; z=1.42+.12*u; M=T(625-440,740-1010)@about((440,1010),Sc(z)); d=dim(warpbg(street(),M),1.15); f=1-math.exp(-t*3); e=SAY['hook'][0]; q=sm(word(e,'one')-.05,word(e,'one')+.15,t)
    body(d,M@T(30*(1-f),0),t,15-4*f,9*math.sin(t*3.2+1)*math.exp(-t*.5),5+2*q,eye=blink(t),nod=-4*q); snow(d,t,.55,120,-1); return d
# ---- 2 the lamplighter on his street
def s_who(t):
    u=(t-start['who'])/(end['who']-start['who']); M=about((560,1300),Sc(1.0+.07*u)); d=dim(warpbg(street(),M),1.2); lx,ly=xy(M,877,716); q=.9+.1*math.sin(t*9); glow(d,lx,ly,330,.9*q); glow(d,lx,ly,42,1.*q,DOT)
    walker(d,M@T(-60,0)@about((640,1760),Sc(.93)),W_WHO,t); snow(d,t,.6,150,-1); return d
# ---- 3 the night every lamp blew out
TL_=[(95,1010),(210,1000),(325,1005),(440,960),(552,1000),(695,995),(820,1010),(942,990),(1050,1005)]
def s_sign(t):
    bg=once('town',lambda:dim(town_bg(),.72)); a=start['sign']; u=(t-a)/(end['sign']-a); M=cam(bg,1.03+.13*u,540,1040); d=warpbg_(bg,M); order_=[0,1,8,2,3,4,7,5]; keep=6
    for i,(x,y) in enumerate(TL_):
        if i==keep: on=1-sm(SAY['sign'][1]['t']+.2,SAY['sign'][1]['t']+1.0,t)
        else: o=LAMP_OFF[order_.index(i)]; on=(1-sm(o,o+.12,t))*(1+.25*math.sin(t*40)*(t>o-.25))
        if on>0: X,Y=xy(M,x,y); glow(d,X,Y,150,.95*on); glow(d,X,Y,26,1.*on,DOT); glow(d,X,Y+150,90,.25*on)
    M2=cam(bg,1.03+.22*u,540,1050)@T(0,90)
    draw(d,once('sg',lambda:(random.seed(3),spr(lambda l:signs(l,n='7'),[(-5,-6,'#cfe6f5',.5,5)]))[1]),M2@T(-165,-75)@about((540,1100),Sc(.80))); 
    if t>W_SIGN.t0: w=W_SIGN; walker(d,M@T(1010,1225)@Sc(.52)@T(-560,-1760),w,t)
    draw(d,once('drift',drift),T(0,-40)@cam(bg,1+.2*u,540,1000)); g=sm(LAMP_OFF[0]-.4,LAMP_OFF[0],t)*(1-sm(LAMP_OFF[-1],LAMP_OFF[-1]+1.2,t)); snow(d,t*1.0+0,1.1+.5*g,330,-1); return d
# ---- 4 the walk, big and clear
def street_bg():
    random.seed(61); BW,BH=3600,1920; y=np.linspace(0,1,BH); pos=[0,.3,.52,.64,.645,1]; cs=np.array([hx(c) for c in ('#1b2c4c','#4d6c94','#9db6cf','#a9bfd3','#5d6f8b','#26334a')]); g=np.stack([np.interp(y,pos,cs[:,i]) for i in range(3)],1)[...,::-1]; d=(np.repeat(g[:,None],BW,1)*255).astype('u1').copy()
    l=WL(BW,BH); x=-40
    while x<BW: # far row, pale
        w=random.uniform(190,300); h=random.uniform(380,620); l.rect(x,1236-h,w,h,'#7f98b6'); l.poly([(x-14,1240-h),(x+w/2,1236-h-w*.6),(x+w+14,1240-h)],'#7f98b6'); [l.rect(x+w*(.2+.38*q),1236-h*.75+r*120,w*.2,70,'#6b84a4') for q in range(2) for r in range(2)]; x+=w+random.uniform(10,120)
    d=lap(d,cv2.GaussianBlur(l.bgra(),(0,0),4)); l=WL(BW,BH)
    for x in range(260,BW,900): l.limb([(x,1240),(x,560),(x-10,440),(x-70,410)],22,12,'#33475f'); l.poly([(x-108,420),(x-40,420),(x-54,490),(x-94,490)],'#33475f'); l.limb([(x-26,1238),(x+26,1238)],20,20,'#33475f')
    for i in range(0,BW,64): l.el(i+20,1262,30,11,random.choice(['#6d809b','#60738e','#7a8ca6'])); l.el(i+50,1290,34,14,random.choice(['#566984','#4c5f7a','#62758f'])); l.el(i,1326,38,17,random.choice(['#44566f','#3c4d66','#4d5f79']))
    for r in range(8): [l.el(i+(r%2)*50,1370+r*66,50+r*3,24+r,random.choice(['#36465e','#303f56','#3d4e67'])) for i in range(0,BW,112+r*4)]
    return lap(d,l.bgra())
def s_walk(t):
    bg=once('sb',street_bg); w=W_WALK; a=start['walk']; u=(t-a)/(end['walk']-a); k=.86+.04*u; cx=-w.D*w.ph(t); S=I_; c=k
    X0=cx-w.x0; M=S@T(665,1262)@Sc(k)@T(-(cx+720),-1760); off=(X0*k)%1800-1800 if False else -((X0*k)%1800); d=np.ascontiguousarray(bg[:, int(1800+off)-0 if False else int(((X0*k)%1800)):][:, :W].copy())
    walker(d,M,w,t,eye=blink(t))
    for te,_,x in w.plants(t-.5,t): # dust at each step
        q=(t-te)/.4
        if 0<=q<1: [px.dot(d.ctypes.data,W,H,xy(M,x+600+j*26,0)[0]+(j-2)*40*q,1258-26*q*(1+j%2),10+24*q,70*(1-q)) for j in range(5)]
    snow(d,t,.5,140,-1); return d
# ---- 5 house by house
HX=[930,740,540,330,130]
def houses_bg():
    random.seed(77); b=grad([(0,'#131f3a'),(.4,'#3d5a82'),(.60,'#8aa5c2'),(.64,'#4e6280'),(1,'#1e2a40')]); l=L()
    for i in range(9): x=i*140-40; h=random.uniform(240,380); l.rect(x,1040-h,150,h+60,'#5d7a9b'); l.poly([(x-10,1042-h),(x+75,960-h),(x+160,1042-h)],'#5d7a9b')
    b=over(b,l,5); l=L()
    for x in HX: hou(l,x)
    b=over(b,l,.8); l=L(); l.blob([(-60,1090),(300,1072),(760,1084),(1140,1070),(1140,2000),(-60,2000)],'#8199b5'); b=over(b,l,2); l=L()
    for r in range(11): [l.el(i+(r%2)*40,1130+r*r*5+r*26,34+r*6,9+r*2.4,random.choice(['#6f86a3','#647b98','#5a708d']),.5) for i in range(0,W+80,80+r*11)]
    return bgr(over(b,l,1))
def hou(l,x):
    k='#17233a'; l.rect(x-88,640,176,450,k); l.poly([(x-104,646),(x,500),(x+104,646)],'#101a2d'); l.rect(x+34,520,30,90,'#101a2d'); l.line([(x-104,644),(x,500),(x+104,644)],5,'#90a9c6',.6)
    for r in range(2):
        for q in (-1,1): l.rect(x+q*42-26,700+r*140,52,82,'#0b1322')
    l.rect(x-22,980,44,110,'#0b1322'); l.el(x+12,1036,4,4,'#90a9c6')
def winl(l): l.rect(540-23,960-38,46,76,'#ffc65c'); l.rect(538,922,4,76,'#17233a'); l.rect(517,958,46,4,'#17233a')
def s_houses(t):
    bg=once('hb',houses_bg); a=start['houses']; e2=SAY['houses'][1]; v=sm(e2['t']-.1,e2['t']+1.0,t); u=(t-a)/(end['houses']-a); z=1.04+.05*u+.62*v; M=T(540-110*v,930-250*v)@Sc(z)@T(-(540-368*v),-(930-189*v)); d=warpbg_(bg,M); w=W_H; W1=once('wl',lambda:spr(winl))
    G=M@T(1010,1222)@Sc(.56)@T(-300,-1760); H_=xy(G,w.bx(t)+300,1290)
    for i,x in enumerate(HX):
        off=HOUSE_OFF[i] if i<4 else None
        for r in range(2):
            for qi,q in enumerate((-1,1)):
                last=(i==4); 
                if last and not(r==0 and q==1): continue
                o=1 if last else 1-sm(off+.05*(r*2+qi),off+.05*(r*2+qi)+.12,t)
                if last: o*=.93+.07*math.sin(t*9)
                X,Y=xy(M,x+q*42,741+r*140)
                if o>0: draw(d,W1,T(X,Y)@Sc(z)@T(-540,-960),o); glow(d,X,Y,120*z,.42*o)
        if i<4: # the light leaves the window and flows to him
            for j in range(22):
                p=(t-off-j*.022)/.75
                if 0<p<1: r_=FL[j+i*22]; X,Y=xy(M,x,770); e=p*p*(3-2*p); xx=X+(H_[0]-X)*e+60*math.sin(p*5+r_[0]*6)*(1-p); yy=Y+(H_[1]-Y)*e-90*math.sin(math.pi*p)*r_[1]; glow(d,xx,yy,9+15*r_[2],1.2*(1-p*.3),DOT)
    walker(d,G,w,t,lum=1+.35*sum(math.exp(-(t-o-.7)*4) for o in HOUSE_OFF[:4] if t>o+.7)); snow(d,t,.5,140,-1); return d
# ---- 6 inside, with your one light on
def s_window(t):
    bg=once('room',lambda:bgr2(room_bg())); a,b=start['window'],end['window']; u=(t-a)/(b-a); M=cam(bg,1+.14*u,500,760); d=warpbg(bg,M); out=once('out',lambda:bgr(grad([(0,'#1b3454'),(.45,'#5b7ea1'),(.62,'#9db9d0'),(1,'#7f9db8')]))); w=out.copy(); wk=WIN; r=sm(wk.stop+.15,wk.stop+.9,t)
    walker(w,T(400+25*r,890)@Sc(.86)@T(-(290+wk.bx(wk.stop)),-1298),wk,t,lum=1+.3*r,eye=0); snow(w,t,1.,330,-1)
    q=np.dstack([w,np.zeros((H,W),'u1')]); q[220:1200,150:846,3]=255; s=Spr.__new__(Spr); s.x,s.y=150,220; s.m=[np.ascontiguousarray(q[220:1200,150:846])]*3; draw(d,s,M)
    draw(d,once('fr',lambda:spr(frame_,[(5,3,'#8fb4d6',.35,6)])),M); fl=1-.35*max(0,math.sin(t*31))*(r>.2)*(r<.95); draw(d,once('lamp',lambda:spr(lamp)),M); X,Y=xy(M,970,1110); glow(d,X,Y,420,.4*fl)
    draw(d,once('sit',lambda:spr(sitter,[(-2,-7,'#ffb45a',.6,6),(9,-2,'#ff9d3c',.6,7)])),cam(bg,1+.2*u,500,1000)@T(0,2*math.sin(t*1.6))); return d
def bgr2(x): return x
# ---- 7 it was never a flame
def s_reveal(t):
    a=start['reveal']; e=SAY['reveal']; u=(t-a)/(end['reveal']-a); d=dim(warpbg_(street(),about((290,1298),Sc(2.6))@T(0,0)),.55); op=sm(a-.02,a+.22,t); bl=max(math.exp(-((t-x)/.055)**2) for x in (a+1.45,word(e[1],'one light'),word(e[1],'still')-.1)); z=2.75+.5*u; tt=t-a
    look=(0,0); f=[(0,0,2),(e[1]['t'],-22,0),(word(e[1],'who')+.1,20,-4),(word(e[1],'one light')+.05,0,3),(word(e[1],'still'),-24,2),(word(e[1],'looking')+.25,23,2),(word(e[1],'the way'),-20,-6),(word(e[1],'home')+.1,0,2)]
    p=f[0]
    for q in f:
        if t>=q[0]: k=sm(q[0],q[0]+.10,t); p=(0,p[1]+(q[1]-p[1])*k,p[2]+(q[2]-p[2])*k)
    M=T(540,760)@Rz(3.5*math.sin(tt*1.5))@Sc(z)@T(-290,-1298); lantern(d,M,t,eye=max(.03,op*(1-.96*bl)),look=(p[1],p[2]),lum=.95,wide=1.0); snow(d,t,.5,100,-1); return d
# ---- 8 he holds it up to you
def s_end(t):
    a=start['end']; e=SAY['end'][0]; v=1-math.exp(-(t-a)*9); n=sm(word(e,'or tonight')-.1,e['end'],t); h=HITS[2]; dead=sm(h-.02,h+.07,t); z=1.30+.16*v+.28*n; M=T(600-400,690-1060)@about((400,1060),Sc(z)); d=dim(warpbg_(street(),M),1.0*(1-.97*dead))
    if dead<1: body(d,M@T(0,0),t,14+3*n,6*math.sin((t-a)*2.6)*math.exp(-(t-a)*.4),7,eye=1-.95*math.exp(-((t-word(e,'subscribe'))/.06)**2),look=(6*n,0),lum=1-dead,nod=-3*n,op=1-dead)
    if dead>0: # only his eye and the ember are left
        L_=1-sm(TOT-.40,TOT-.33,t); X,Y=600+(490-400)*z,690+(905-1060)*z; glow(d,X,Y,52,1.3*L_*dead,DOT); glow(d,X,Y,18,1.5*L_*dead,DOT); 
    snow(d,t,.5*(1-dead),100,-1); return d
# ---------------- captions, and seven little windows that go dark
def chunks():
    out=[]
    for e in EV:
        if e['kind']!='say': continue
        ws=e['text'].split(); cost=[len(w)+(4 if w[-1] in ',.:?' else 1.5) for w in ws]; tot=sum(cost)-3; cur=[];t0=e['t'];acc=0
        for i,w in enumerate(ws):
            cur.append(w); acc+=cost[i]
            if i==len(ws)-1 or w[-1] in '.?' or w[-1] in ',:' and len(cur)>=2 or len(' '.join(cur+[ws[i+1]]))>26:
                t1=e['t']+(e['end']-e['t'])*min(1,acc/tot)
                if i==len(ws)-1: t1=e['end']+.25
                out.append((t0,t1,' '.join(cur).rstrip(',.:'))); t0=t1; cur=[]
    return out
CH=chunks(); cc={}
def capimg(tx):
    if tx not in cc:
        s=cairo.ImageSurface(cairo.FORMAT_ARGB32,W,220); c=cairo.Context(s); c.select_font_face('Special Elite'); fs=92; c.set_font_size(fs); w=c.text_extents(tx)[2]
        if w>900: c.set_font_size(fs*900/w); w=900
        x=(W-w)/2; c.move_to(x,130); c.text_path(tx); c.set_source_rgba(0,0,0,.9); c.set_line_width(22); c.set_line_join(cairo.LINE_JOIN_ROUND); c.stroke(); a=np.frombuffer(s.get_data(),'u1').reshape(220,W,4); a[:]=cv2.GaussianBlur(a,(0,0),3)
        s.mark_dirty(); c.move_to(x,130); c.text_path(tx); c.set_source_rgb(.96,.93,.86); c.fill(); s.flush(); cc[tx]=a.copy()
    return cc[tx]


def hud(d,t):
    for i in range(7):
        x,y=92+i*50,262; o=HUD_OFF[i]; on=1-sm(o,o+.14,t); f=1+.3*math.sin(t*45)*(o-.35<t<o); X=I_@T(x-540,y-960)
        draw(d,once('hw',lambda:spr(lambda l:(l.rect(540-21,960-29,42,58,'#04070d',.8),l.rect(540-16,960-24,32,48,'#1b2740'),l.rect(538.5,936,3,48,'#04070d'),l.rect(524,958.5,32,3,'#04070d')))),X)
        if on>0: draw(d,once('hl',lambda:spr(lambda l:(l.rect(524,936,32,48,'#ffc65c'),l.rect(538.5,936,3,48,'#04070d'),l.rect(524,958.5,32,3,'#04070d')))),X,min(1,on*f)); glow(d,x,y,56,.45*on*f)
g_=np.mgrid[0:H,0:W]; vig=(np.clip(1.14-.62*(((g_[1]-W/2)/(W*.72))**2+((g_[0]-H*.47)/(H*.70))**2),.22,1)*255).astype('u1')
def frame(sc,t):
    d=np.ascontiguousarray(globals()['s_'+sc](t)); a=start[sc]; g=1.18*(1 if sc in (order[0],'reveal','end') else sm(a-.03,a+.1,t))
    if sc=='end': g*=1-sm(TOT-.36,TOT-.30,t)
    px.finish(d.ctypes.data,vig.ctypes.data,W*H,int(t*FPS)*7919+12345,g)
    if g>.1: hud(d,t)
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
