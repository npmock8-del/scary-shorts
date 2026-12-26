import subprocess
from rig import *
from town import town_bg,signs
from steps import *
import cairocffi as cairo
FPS=30; TOT=TL['total']; order=[];start={}
for e in EV:
    if e['scene'] not in start: order.append(e['scene']); start[e['scene']]=e['t']
end={s:(start[order[i+1]] if i+1<len(order) else TOT) for i,s in enumerate(order)}
hits=[e['t'] for e in EV if e['kind']=='sfx']; I_=np.eye(3)
def word(e,w): i=e['text'].lower().index(w); return e['t']+(e['end']-e['t'])*i/len(e['text'])
rn=np.random.default_rng(3); FL=rn.random((330,5)).astype('f4')
def snow(d,t,k=1.,n=330,wind=1.):
    for x,y,z,p,q in FL[:n]:
        s=.5+z*z*2.6; yy=((y+t*(.06+.16*z))%1)*(H+60)-30; xx=((x+t*wind*(.05+.10*z)+.012*math.sin(t*1.3+p*9))%1)*(W+60)-30; px.dot(d.ctypes.data,W,H,xx,yy,1.4+s*2.0,(80+130*q)*k*(.9 if z<.8 else .5))
def motes(d,t,k=1.,n=90):
    for x,y,z,p,q in FL[:n]: px.dot(d.ctypes.data,W,H,((x+t*.01*(p-.5)*4)%1)*W,((y-t*.012*q)%1)*H,2+z*3,70*k*(.5+.5*math.sin(t*.8+p*20)))
def spr(f,rims=None,bl=0,**k): l=L(); f(l); return Spr(l,rims,bl=bl,**k)
C1={}
def once(n,f):
    if n not in C1: C1[n]=f()
    return C1[n]
def shake(t,bs,g=8): a=sum(g*math.exp(-(t-b)*9)*math.sin((t-b)*45) for b in bs if b<=t<b+.8); return T(a*.25,a)
drift=lambda:spr(lambda l:l.blob([(-80,1812),(160,1770),(420,1800),(700,1772),(960,1806),(1160,1776),(1160,2000),(-80,2000)],'#d5e5f0'),bl=2.5)
stairbg=lambda:once('st',lambda:bgr(BGF))
def dim(d,g): return cv2.convertScaleAbs(d,alpha=g)
# ---- 1 hook: his face, already looking at you
def s_hook(t):
    u=t/end['hook']; hx_,hy=754,356; z=2.75+.25*u; M=T(540-hx_*1,740-hy)@about((hx_,hy),Sc(z)); d=dim(warpbg(stairbg(),M@I_),.8)
    e=word(SAY['hook'][0],'stairs'); tl=16-30*sm(e-.04,e+.10,t); front(d,M,2,6,5,t,eye=1.15,tilt=tl,look=(0,2),grin=sm(1.62,1.8,t),arm=False,big=1+.12*sm(e-.04,e+.08,t))
    for s in (-1,1): # his fingers walk in over the bottom of the frame
        v=sm(.15+.25*(s>0),.6+.25*(s>0),t); x=540+s*390; y=1960-150*v; arms(d,[dict(p=[(x+s*150,2150),(x+s*60,2060),(x,y+60)],w0=110,w1=80,fw=58,knobs=[(x,y+60,80)],bones=hand(x,y+40,-90-s*8,430,58,17,8*s,t,tap=.8))],shadow=None)
    motes(d,t); return d
# ---- 2 who: the whole picture. He comes down one step on "one"
def stand(t,cy,b0): # feet, hands for a list of cycles of one step each
    b=b0; hl=b0+3.6; hr=b0+2.8; ll=[0,0]; j=0
    for c in cy: pa,la=c.hand(0,t); pb,lb=c.hand(1,t); b+=c.body(t); hl+=c.n*pa; hr+=c.n*pb; ll[0]+=la; ll[1]+=lb; j+=c.jolt(t)
    return b,hl,hr,ll,j
def s_who(t):
    u=(t-start['who'])/(end['who']-start['who']); S=shake(t,[WHO.p1,WHO.p2]+WHO.bumps,6); M=S@about((640,700),Sc(1.0+.12*u)); d=warpbg(stairbg(),M); b,hl,hr,ll,j=stand(t,[WHO],1.2)
    lk=5*math.sin(t*2.1); front(d,M,b,hl,hr,t,ll=ll,jolt=j,look=(lk*.6,2),tilt=16-22*sm(5.2,5.5,t)); dr(d,POST,S@about((0,1300),Sc(1+.22*u))@T(-30*u,0)); motes(d,t); return d
# ---- 3 the town sign, one lower than last time, and something behind it
def s_sign(t):
    bg=once('town',town_bg); a=start['sign']; u=(t-a)/(end['sign']-a); M=cam(bg,1.02+.13*u,540,1040); d=warpbg(bg,M); M2=cam(bg,1.02+.22*u,540,1050)@T(0,70); e=SAY['sign'][0]
    v=sm(word(e,'the night')-.1,word(e,'the night')+.9,t); v2=v-.9*sm(e['end']+.05,e['end']+.3,t); hm=M2@T(560,1090-265*v2)@Sc(1.05)@T(-x0,-372)@about((x0,372),Rz(12*math.sin(t*1.2)))
    if v2>.02: dr(d,P_['head'],hm); eyes_(d,hm,t,1.1,look=(0,3),lid=1-.95*math.exp(-((t-word(e,'hiding'))/.07)**2))
    draw(d,once('sg',lambda:(random.seed(3),spr(lambda l:signs(l,n='8'),[(-5,-6,'#cfe6f5',.5,5)]))[1]),M2)
    B=[]
    for s in (-1,1):
        for i in range(4):
            w=sm(NUM[2]+.15+.11*i+(.35 if s>0 else 0),NUM[2]+.32+.11*i+(.35 if s>0 else 0),t); x=540+s*225+(i-1.5)*40; y=896
            if w<=0: continue
            P=[(x,y+20-40*w),(x+(i-1.5)*3,y-30*w+4),(x+(i-1.5)*5,y+34*w),(x+(i-1.5)*3,y+(98-9*abs(i-1.5))*w)]; B.append([xy(M2,*p) for p in P])
    if B: arms(d,[dict(p=None,fw=30,bones=B,w0=1,w1=1)],lay=[(1.,'#5d7580'),(.84,'#2f3f49'),(.66,'#121a20'),(.46,'#06080c')],shadow=(8,14))
    draw(d,once('drift',drift),T(0,-40)@cam(bg,1+.2*u,540,1000)); snow(d,t,1.1); return d
# ---- 4 from behind him, looking down at the one who is counting
def down_bg():
    random.seed(31); b=grad([(0,'#0e191f'),(.35,'#16262e'),(1,'#070c10')]); l=L()
    for x in range(250,830,58): l.rect(x,120,29,600,'#1b2f37',.7)
    l.poly([(-10,0),(250,120),(250,700),(-10,1500)],'#101d23'); l.poly([(1090,0),(830,120),(830,700),(1090,1500)],'#0d181d')
    for i in range(7): x=-10+i*40; l.line([(x,30+i*16),(x,1450-i*118)],9,'#172a32'); x=1090-i*40; l.line([(x,30+i*16),(x,1450-i*118)],9,'#14252c')
    l.rect(440,250,200,440,'#0a1216'); l.rect(456,266,168,424,'#1b3038'); l.rect(476,290,128,120,'#6f9ba6'); l.rect(536,290,8,120,'#1b3038'); l.rect(476,346,128,7,'#1b3038'); l.el(606,490,8,8,'#c9b06a')
    l.poly([(250,690),(830,690),(880,800),(200,800)],'#22353b'); [l.line([(300+i*80,692),(262+i*94,798)],2,'#14242a') for i in range(7)]
    b=over(b,l,1); l=L(); l.el(700,560,120,150,'#ffb04a'); b=add(b,l,80,.5); l=L(); l.rect(690,590,70,110,'#2a1a10'); l.poly([(700,520),(750,520),(765,575),(685,575)],'#ffc46a'); l.rect(721,575,8,18,'#1a0f0c'); b=over(b,l,1)
    l=L(); y=790.; hw=300.; ys=[]
    for i in range(9): # treads get bigger toward us
        h=34+i*i*3.4; nh=hw+16+i*9; ys.append((y,hw,h)); l.poly([(540-hw,y),(540+hw,y),(540+nh,y+h),(540-nh,y+h)],['#2f4c54','#294349'][i%2]); l.poly([(540-hw*.6,y),(540+hw*.6,y),(540+nh*.6,y+h),(540-nh*.6,y+h)],['#5a2a30','#502429'][i%2]); l.line([(540-nh,y+h-3),(540+nh,y+h-3)],6+i*1.5,'#0a1216'); l.line([(540-nh,y+h-10-i),(540+nh,y+h-10-i)],2+i*.7,'#5b838b')
        for s in (-1,1): l.line([(540+s*(hw*.6-10),y),(540+s*(nh*.6-12),y+h)],4,'#8d7440',.7)
        y+=h; hw=nh
    b=over(b,l,1); l=L(); k='#070d11'
    for i in range(9): y0,h0,hh=ys[i]; x=540+h0+24; l.limb([(x,y0+hh*.6),(x+10+i*4,y0-120-i*36)],12+i*3,10+i*3,k)
    l.limb([(870,640),(1010,560),(1240,380)],22,60,k); b=char(b,l,[(-6,-7,'#a4cdd0',.5,5)],.03); return bgr(b)
def seeker(l):  # facing the wall, hands over his eyes
    k='#0a0d10'
    for s in (-1,1): l.limb([(540+s*20,640),(540+s*24,752)],34,24,k); l.blob([(540+s*24-16,742),(540+s*24+16,742),(540+s*28+18,764),(540+s*28-18,764)],k)
    l.blob([(498,650),(494,560),(506,505),(540,492),(574,505),(586,560),(582,650)],k); l.el(540,462,31,36,k); l.blob([(508,462),(512,430),(540,418),(568,430),(572,462),(556,446),(524,446)],'#181d20')
    for s in (-1,1): l.limb([(540+s*36,520),(540+s*72,500),(540+s*30,462)],22,17,k)
def icef(l):
    random.seed(6)
    for i in range(150):
        x=540+random.gauss(0,190); y=random.uniform(430,1000); r=random.uniform(16,60); a0=random.uniform(0,6.28)
        for j in range(6): a=a0+j*1.047; l.line([(x,y),(x+r*math.cos(a)*1.2,y+r*math.sin(a)*.6)],1.6,'#d9f1fa',.3); [l.line([(x+r*q*math.cos(a)*1.2,y+r*q*math.sin(a)*.6),(x+r*(q+.2)*math.cos(a+.5)*1.2,y+r*(q+.2)*math.sin(a+.5)*.6)],1.2,'#d9f1fa',.22) for q in (.4,.65)]
def s_wait(t):
    bg=once('dn',down_bg); a=start['wait']; e=SAY['wait'][0]; c0=word(e,'the cold'); v=sm(c0-.1,c0+1.1,t); u=(t-a)/(end['wait']-a); M=about((540,640),Sc(1.04+.16*u)); d=warpbg(bg,M)
    sw=0 if v>.3 else 1; draw(d,once('sk',lambda:spr(seeker,[(6,-7,'#ffbe6a',.75,5),(-7,-4,'#9cc9d6',.45,5)])),M@about((540,760),Rz(1.6*math.sin(t*2.6)*sw)))
    if v>0:
        f=d.astype('f4'); g=f.mean(2,keepdims=True); m=once('mk',lambda:np.clip(1-(np.abs(np.arange(H)-620)/760.),0,1)[:,None,None].astype('f4')); q=np.clip(v*2.2*m,0,1)*.9; d=np.ascontiguousarray((f*(1-q)+(g*np.array([1.75,1.45,1.0],'f4')+np.array([34,22,8],'f4')*m)*q).clip(0,255).astype('u1'))
        draw(d,once('icl',lambda:light([(540,600,240,170,'#8fd8ff')],60)),M,.32*v,True); draw(d,once('ice',lambda:spr(icef)),M@about((540,620),Sc(.6+.5*v)),v*.9); snow(d,t,.8*v,200,.5)
    B=T(540,1990)@Sc(1.62)@T(-x0,-745)@about((x0,700),Rz(1.0*math.sin(t*1.2))); hm=B@about((x0,440),Rz(-10+16*sm(c0+.5,c0+1.2,t)+1.5*math.sin(t*1.9))) # peeking down at them
    dr(d,P_['torsob'],B); dr(d,P_['headb'],hm)
    A=[]
    for s in (-1,1): S0=xy(B,x0+s*72,520); q=(540+s*330,1700-10*s); A.append(dict(p=[S0,(540+s*300,1690),(540+s*400,1760),q],w0=95,w1=56,fw=36,knobs=[(*q,52)],bones=hand(q[0],q[1],-90-s*14,260,36,15,8*s,t,tap=.6)))
    arms(d,A); return d
# ---- 5 side view: how he moves
def wall_bg(warm=0):
    pass
def sidebg():
    random.seed(41); BW,BH=2900,2700; s=C.ImageSurface(C.FORMAT_RGB24,BW,BH); c=C.Context(s); c.set_line_cap(C.LINE_CAP_ROUND); c.set_source_rgb(*hx('#14242b')); c.paint()
    def rect(x,y,w,h,k): c.set_source_rgb(*hx(k)); c.rectangle(x,y,w,h); c.fill()
    for x in range(0,BW,72): rect(x,0,36,BH,'#192c34')
    for i in range(6): # portraits, all watching
        x,y=330+i*400,110+i*295; rect(x-14,y-14,178,223,'#33302a'); rect(x,y,150,195,'#0f1b21'); c.set_source_rgb(*hx('#081014')); c.save(); c.translate(x+75,y+200); c.scale(56,78); c.arc(0,0,1,math.pi,0); c.restore(); c.fill(); c.save(); c.translate(x+75,y+82); c.scale(31,39); c.arc(0,0,1,0,7); c.restore(); c.set_source_rgb(*hx('#3f5a60')); c.fill()
        for q in (-1,1): c.arc(x+75+q*11+3,y+80,4.5,0,7); c.set_source_rgb(*hx('#081014')); c.fill()
    X0,Y0=100,800  # step 0 tread left end
    c.move_to(X0-400,Y0)
    for i in range(14): c.line_to(X0+i*RUN,Y0+i*RISE); c.line_to(X0+(i+1)*RUN,Y0+i*RISE)
    c.line_to(BW,BH); c.line_to(0,BH); c.close_path(); c.set_source_rgb(*hx('#0d181e')); c.fill()
    for i in range(14):
        x,y=X0+i*RUN,Y0+i*RISE; rect(x-4,y,RUN+22,17,'#46676f'); rect(x-4,y,RUN+22,6,'#7ba0a6'); rect(x,y+17,RUN,9,'#5a2a30'); rect(x+RUN,y+17,8,RISE-17,'#4a2228'); rect(x+RUN-4,y+17,3,RISE-17,'#0a1216')
        c.set_source_rgb(*hx('#16262d')); c.set_line_width(3); c.move_to(x+24,y+60); c.line_to(x+RUN-30,y+60); c.line_to(x+RUN-30,y+160); c.stroke()
    s.flush(); a=np.frombuffer(s.get_data(),'u1').reshape(BH,-1,4)[:,:BW,:3].astype('f4'); yy,xx=np.mgrid[0:BH,0:BW].astype('f4'); g=np.exp(-((xx-300)**2+(yy-350)**2)/900**2); a=a*(1.15+.75*g[...,None]); return np.ascontiguousarray(a.clip(0,255).astype('u1'))
def rail(d,M):
    p=once('rl',lambda:spr(lambda l:(l.limb([(0,500),(0,980)],22,22,'#04070a'),l.el(0+540*0,640,1,1,'#04070a'),l.el(0,700,19,30,'#04070a'),l.el(0,860,17,16,'#04070a'))))
    for i in range(-2,14): draw(d,p,M@T(i*RUN+95,i*RISE-240))
    a,b=xy(M,-3*RUN,-3*RISE+255-70),xy(M,15*RUN,15*RISE+255-70); k=math.sqrt(abs(np.linalg.det(M[:2,:2]))); cv2.line(d,tuple(int(v*8) for v in a),tuple(int(v*8) for v in b),(14,10,6),int(44*k),cv2.LINE_AA,3)
def s_crawl(t):
    bg=once('sd',sidebg); b=1.; ha=hb=0; la=lb=j=0; ha,hb=b+2.2,b+1.2
    for c in (FIVE,SIX): pa,x=c.hand(0,t); la+=x; pb,x=c.hand(1,t); lb+=x; b+=c.body(t); ha+=3*pa; hb+=3*pb; j+=c.jolt(t)
    f=1+3*sm(FIVE.p1-.3,FIVE.end+.35,t)+3*sm(SIX.p1-.3,SIX.end+.3,t); k=.80+.10*sm(NUM[6],SIX.end,t); S=shake(t,[FIVE.p1,FIVE.p2,SIX.p1,SIX.p2]+FIVE.bumps+SIX.bumps,9)
    M=S@T(350,900)@Sc(k)@T(-(f*RUN+95),-(f*RISE-150)); d=warpbg_(bg,M@T(-100,-800)); lt=e2=sm(NUM[5]-.1,NUM[5]+.1,t)
    side(d,M,b,ha,hb,t,la,lb,j,eye=1); motes(d,t); return d
def warpbg_(bg,M): return np.ascontiguousarray(cv2.warpAffine(bg,M[:2],(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE))
# ---- 6 your own stairs, warm and normal, until they grow
SX,SY,RS=96,402,80; FY=1200
def home_bg():
    random.seed(51); b=grad([(0,'#1a110d'),(.5,'#3a2417'),(1,'#2a1a11')]); l=L()
    for x in range(0,W,60): l.rect(x,0,30,FY,'#40291a',.55)
    l.rect(0,0,340,360,'#0a0807'); b=over(b,l,1); l=L(); l.el(960,690,240,300,'#ffb04a'); b=add(b,l,140,.75); l=L(); l.rect(0,0,300,340,'#000000'); b=over(b,l,50,.9)
    l=L()
    for x,y,w,h in ((520,370,120,150),(680,440,100,100)): l.rect(x-9,y-9,w+18,h+18,'#1d120b'); l.rect(x,y,w,h,'#7d5c3a'); l.blob([(x+w*.15,y+h),(x+w*.3,y+h*.55),(x+w*.7,y+h*.55),(x+w*.85,y+h)],'#2c1b10'); l.el(x+w/2,y+h*.38,w*.16,h*.16,'#2c1b10')
    l.limb([(985,840),(985,1196)],13,13,'#140c07'); l.el(985,1200,62,13,'#140c07'); l.poly([(935,690),(1035,690),(1085,845),(885,845)],'#ffc46a'); l.rect(-10,FY,W+20,760,'#1c110a'); [l.line([(i*140-200,1930),(i*90+60,FY+4)],3,'#110a06') for i in range(12)]; l.rect(-10,FY-6,W+20,9,'#5b3a22'); return bgr(over(b,l,1))
def step1(l,n):
    x=SX+(n-1)*RS*.90; y=SY+(n-1)*RS; l.rect(x,y,RS*.9+1,FY+4-y,'#6b4427'); l.rect(x-2,y,RS*.9+14,15,'#c08a50'); l.rect(x+RS*.9-4,y+15,5,RS-14,'#3a2313'); l.line([(x+14,y+40),(x+14,FY-6)],2,'#573520')
    if n<10: c=l.c; c.select_font_face('Reenie Beanie'); c.set_font_size(70); w=c.text_extents(str(n))[2]; c.move_to(x+RS*.45-w/2,y+68); l.col('#f1e6d2'); c.show_text(str(n))
def s_home(t):
    bg=once('hm',home_bg); a=start['home']; u=(t-a)/(end['home']-a); S=shake(t,[GROWN],16); v=sm(GROW,GROWN,t)**1.4; v=v+.012*math.sin(t*60)*(0<v<1); M=S@about((420+330*sm(GROW-.3,GROWN,t),1000),Sc(1.04+.12*u)); d=warpbg(bg,M)
    draw(d,once('ps',lambda:spr(lambda l:[step1(l,n) for n in range(1,10)],[(6,-6,'#ffc06a',.35,6)])),M)
    # the tenth step pushes up out of the floor
    if v>0:
        tmp=once('s10',lambda:spr(lambda l:step1(l,10),[(6,-6,'#ffc06a',.35,6)])); y0=SY+9*RS; c=xy(M,0,FY)[1]; draw(d,tmp,M@T(0,(1-v)*(FY-y0+4)),clip=(0,0,W,int(c)))
        for q in range(16): r=FL[q]; z=(t-GROW)*(.6+r[0]); h=(z%1); px.dot(d.ctypes.data,W,H,*xy(M,SX+9*RS*.9+r[1]*RS,FY-h*90*r[2]),3+5*r[3],120*(1-h)*(t<GROWN+.3))
        
        if v>.98: draw(d,once('qq',lambda:spr(lambda l:(l.c.select_font_face('Reenie Beanie'),l.c.set_font_size(80),l.c.move_to(530,960),l.col('#ff6a5a'),l.c.show_text('10')))),M@T(SX+9.5*RS*.9-560,y0+72-960),sm(GROWN,GROWN+.4,t))
    # he is up there in the dark
    v2=sm(GROWN+.35,GROWN+.55,t); hm=M@T(170,262)@Sc(.62)@T(-x0,-372)@about((x0,372),Rz(12))
    if v2>0:
        eyes_(d,hm,t,1.1*v2,look=(3,3),lid=v2); w=sm(GROWN+.6,GROWN+1.5,t); q=xy(M,215+95*w,SY-40+150*w); s0=xy(M,120,320); K_=1.04+.22*u
        if w>0: arms(d,[dict(p=[s0,((s0[0]+q[0])/2+60*w,(s0[1]+q[1])/2-60),q],w0=34*K_,w1=18*K_,fw=13*K_,knobs=[(*q,19*K_)],bones=hand(q[0],q[1],62,92*K_,13*K_,15,9,t,tap=1))],op=w**.4,shadow=(12,14),lay=[(1.,'#6b4a2c'),(.8,'#24170d'),(.6,'#0b0705')])
    motes(d,t,.8,50); return d
# ---- 7 eight. closer every time the voice goes on
def s_reveal(t):
    b,hl,hr,ll,j=stand(t,EIGHT,3); a=start['reveal']; u=(t-a)/(end['reveal']-a); S=shake(t,[x for c in EIGHT for x in [c.p1,c.p2]+c.bumps],11); y,cx,_=geom(b); hy=y-546*kz(b); f=sm(a,a+3,t)
    M=S@about((700,520),Sc(1.03+.12*u)); d=dim(warpbg(stairbg(),M),1-.28*u); mv=sum(c.jolt(t) for c in EIGHT)
    front(d,M,b,hl,hr,t,ll=ll,jolt=j,look=(-1,2),tilt=16-10*len([1 for c in EIGHT if t>c.end]),eye=1.1,grin=sm(EIGHT[2].end,EIGHT[2].end+.25,t)); motes(d,t); return d
# ---- 8 nine
def s_end(t):
    a=start['end']; e=SAY['end'][0]; h2=hits[1]; v=1-math.exp(-(t-a)*16); near=sm(word(e,'or tonight')-.1,e['end'],t); z=1.6+1.9*v+.4*near; hx_,hy=752,362; M=shake(t,[a,h2],26)@T(540-hx_,700-hy)@about((hx_,hy),Sc(z)); d=dim(warpbg(stairbg(),M),.42)
    dead=sm(h2-.02,h2+.06,t); tl=-14+30*sm(word(e,'or tonight')-.05,word(e,'or tonight')+.08,t); front(d,M,2,6,5,t,eye=1.3+.6*dead,tilt=tl,arm=False,grin=1,look=(0,2),big=1.05+.28*dead)
    for s in (-1,1): # hands close around the frame
        q=v; x=540+s*(740-235*q-30*near); y=1500+s*45; B=hand(x,y,-90-s*36,500,60,15,9*s,t,tap=.35); arms(d,[dict(p=[(540+s*820,1700),(540+s*700,1420),(x,y)],w0=150,w1=100,fw=60,knobs=[(x,y,82)],bones=B)],shadow=(-s*30,30))
    if dead>0: # the light goes out, the eyes stay
        d=dim(d,1-.93*dead); hm=M@bodyM(2)@about((x0,760),I_)@about((x0,440),Rz(tl)); l=1-sm(TOT-.52,TOT-.45,t); eyes_(d,hm,t,1.5,look=(0,2),lid=max(l,.3),op=dead*min(1,l*2.5),big=1.3)
    motes(d,t,1-dead); return d
# ---------------- chalk numbers and captions
def chunks():
    out=[]
    for e in EV:
        if e['kind']!='say' or e['text'].lower().strip('.') in W_: continue
        ws=e['text'].split(); cost=[len(w)+(4 if w[-1] in ',.:?' else 1.5) for w in ws]; tot=sum(cost)-3; cur=[];t0=e['t'];acc=0
        for i,w in enumerate(ws):
            cur.append(w); acc+=cost[i]
            if i==len(ws)-1 or w[-1] in '.?' or w[-1] in ',:' and len(cur)>=2 or len(' '.join(cur+[ws[i+1]]))>24:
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

def numimg(n):
    if ('n',n) not in cc:
        s=cairo.ImageSurface(cairo.FORMAT_ARGB32,W,480); c=cairo.Context(s); c.select_font_face('Reenie Beanie'); c.set_font_size(560); e=c.text_extents(str(n)); x=(W-e[2])/2-e[0]; y=(480-e[3])/2-e[1]; c.move_to(x,y); c.text_path(str(n)); c.set_source_rgba(0,0,0,.85); c.set_line_width(34); c.set_line_join(cairo.LINE_JOIN_ROUND); c.stroke(); s.flush(); a=np.frombuffer(s.get_data(),'u1').reshape(480,W,4); a[:]=cv2.GaussianBlur(a,(0,0),7); s.mark_dirty()
        c.move_to(x,y); c.text_path(str(n)); c.set_source_rgb(.95,.96,.92); c.fill_preserve(); c.set_line_width(9); c.stroke(); s.flush(); cc[('n',n)]=a.copy()
    return cc[('n',n)]
def tally(d,t): # the marks nobody mentions: one more for every number spoken
    def f(l,i):
        random.seed(i); x=70+(i-1)*30+(40 if i>5 else 0)
        if i==5: l.line([(58,330),(192,262)],20,'#05080a',.75); l.line([(58,330),(192,262)],8,'#e8ece4'); return
        if i>5: x-=30
        p=[(x,258+random.uniform(-6,6)),(x+random.uniform(-5,5),334+random.uniform(-6,6))]; l.line(p,20,'#05080a',.75); l.line(p,8,'#e8ece4')
    for i,b in NUM.items():
        if t>b: draw(d,once('ty%d'%i,lambda:spr(lambda l:(f(l,i)))),I_,.82*sm(b,b+.12,t))
g_=np.mgrid[0:H,0:W]; vig=(np.clip(1.14-.62*(((g_[1]-W/2)/(W*.72))**2+((g_[0]-H*.47)/(H*.70))**2),.22,1)*255).astype('u1')
def frame(sc,t):
    d=np.ascontiguousarray(globals()['s_'+sc](t)); a=start[sc]; g=1.22*(1 if sc in (order[0],'end') else sm(a-.03,a+.1,t))
    if sc=='end': g*=1-sm(TOT-.42,TOT-.36,t)
    px.finish(d.ctypes.data,vig.ctypes.data,W*H,int(t*FPS)*7919+12345,g)
    if g>.1: tally(d,t)
    for n,b in NUM.items():
        q=t-b
        if 0<=q<.95 and a<=b+.001:
            z=1+.35*math.exp(-q*22); o=1-sm(.62,.95,q); im=np.ascontiguousarray(cv2.warpAffine(numimg(n),np.float32([[z,0,W/2*(1-z)],[0,z,240*(1-z)]]),(W,480))); y=1330 if sc=='sign' else 1120
            px.over(d.ctypes.data+y*W*3,im.ctypes.data,W*480,o if t<next((c[0] for c in CH if c[0]>=b),1e9) else 0)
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
