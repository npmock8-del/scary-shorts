import json,os,subprocess
from rig import *
from steps import MARCH
import story, cairocffi as cairo
OW,OH=W,H; FPS=30; TL=json.load(open('tl.json')); EV=TL['ev']; TOT=TL['total']
order=[];start={}
for e in EV:
    if e['scene'] not in start: order.append(e['scene']); start[e['scene']]=e['t']
end={s:(start[order[i+1]] if i+1<len(order) else TOT) for i,s in enumerate(order)}
SC={s:[e for e in EV if e['scene']==s] for s in order}
says=lambda s:[e for e in SC[s] if e['kind']=='say']; hits=lambda s:[e['t'] for e in SC[s] if e['kind']=='sfx']
sm=lambda a,b,x:(lambda u:u*u*(3-2*u))(min(1,max(0,(x-a)/(b-a))))
def word(e,w): # rough time a word is spoken
    i=e['text'].lower().index(w); return e['t']+(e['end']-e['t'])*i/len(e['text'])
rn=np.random.default_rng(3); FL=rn.random((330,5)).astype('f4')
def snow(d,t,k=1.,n=330,box=None,wind=1.):
    for x,y,z,p,q in FL[:n]:
        s=.5+z*z*2.6; yy=((y+t*(.06+.16*z))%1)*(H+60)-30; xx=((x+t*wind*(.05+.10*z)+.012*math.sin(t*1.3+p*9))%1)*(W+60)-30
        if box and not(box[0]<xx<box[2] and box[1]<yy<box[3]): continue
        px.dot(d.ctypes.data,W,H,xx,yy,1.4+s*2.0,(80+130*q)*k*(.9 if z<.8 else .5))
def shake(sc,t,g=1):
    p,o,l=MARCH[sc]; ph=(t-start[sc])/p+o; f=ph-math.floor(ph); a=9*g*math.exp(-f*p*9); return T(2*math.sin(t*61)*a/9,a*math.sin(f*p*45))
def phase(sc,t): p,o,l=MARCH[sc]; return (t-start[sc])/p+o
def spr(f,rims=None,bl=0,**k): l=L(); f(l); return Spr(l,rims,bl=bl,**k)
C_={}
def once(n,f):
    if n not in C_: C_[n]=f()
    return C_[n]
drift=lambda:spr(lambda l:l.blob([(-80,1812),(160,1770),(420,1800),(700,1772),(960,1806),(1160,1776),(1160,2000),(-80,2000)],'#d5e5f0'),bl=2.5)
# ---------------- scenes: each returns BGR uint8
def s_hook(t):
    a=start['hook']; u=t-a; bg=once('gate',lambda:bgr(GATE)); z=1.55+.10*u/2.6; M=T(0,330)@cam(bg,z,540,420); d=warpbg(bg,M)
    turn=6*(1-sm(.0,.12,u))-4*sm(1.25,1.33,u)+4*sm(1.75,1.83,u); front(d,M,0,t,eye=.35+.65*sm(.1,.3,u)+.6*sm(1.75,1.9,u),turn=turn,still=True); snow(d,t,1); return d
def s_march(t):
    bg=once('gate',lambda:bgr(GATE)); u=(t-start['march'])/(end['march']-start['march']); S=shake('march',t); d=warpbg(bg,S@cam(bg,1+.05*u,540,900))
    k=.46+.62*(u**1.25); gy=1500+320*u; front(d,S@T(540,gy)@Sc(k)@T(-540,-1786),phase('march',t),t,eye=1.1); draw(d,once('drift',drift),S@T(0,60)); snow(d,t,1.1); return d
def town_bg():
    random.seed(8); b=grad([(0,'#0a1428'),(.35,'#2b4668'),(.52,'#7f9dbb'),(.56,'#3f5f80'),(1,'#20364f')]); l=L(); l.el(760,420,90,90,'#dcebf5'); b=add(b,l,60,.6); l=L(); l.el(760,420,84,84,'#e2edf5'); b=over(b,l,1.5)
    l=L(); l.blob([(-60,1010),(150,850),(330,930),(520,800),(760,930),(940,840),(1140,980),(1140,1100),(-60,1100)],'#3a5675'); b=over(b,l,5)
    l=L()
    for x,w,h in ((40,110,90),(160,90,120),(265,120,100),(400,80,170),(500,130,105),(645,100,125),(760,120,95),(895,95,130),(1000,120,100)):
        y=1070; l.rect(x,y-h,w,h+20,'#14243a'); l.poly([(x-12,y-h+2),(x+w/2,y-h-w*.6),(x+w+12,y-h+2)],'#14243a'); l.poly([(x-14,y-h+4),(x+w/2,y-h-w*.62),(x+w+14,y-h+4),(x+w/2,y-h-w*.44)],'#cfe0ec')
        for q in range(2): l.rect(x+w*(.2+.38*q),y-h*.7,w*.2,h*.24,'#0a1424')
        for q in range(7): l.poly([(x+q*w/7,y-h),(x+q*w/7+4,y-h+random.uniform(14,34)),(x+q*w/7+9,y-h)],'#a9d3ea')
    l.poly([(418,900),(440,770),(462,900)],'#14243a'); b=over(b,l,1); b=fog(b,'#a9c5da',15,.5,850,1120)
    l=L(); l.rect(0,1085,W,900,'#7ba0bd'); b=over(b,l,3); l=L()
    for i in range(34): x,y=random.uniform(-50,1100),1100+random.random()**1.5*500; w=60+(y-1100)*.5; l.line([(x,y),(x+w*.5,y+random.uniform(-9,9)),(x+w,y+random.uniform(-6,12))],1.5+(y-1100)*.004,'#cfe6f4',.6)
    for i in range(14): x,y=random.uniform(0,1080),1130+i*30; l.el(x,y,90+i*8,7+i,'#a9c9de',.4)
    b=over(b,l,1); l=L(); l.blob([(-60,1640),(200,1560),(520,1610),(860,1550),(1140,1620),(1140,2000),(-60,2000)],'#c3d7e6'); return bgr(fin2(over(b,l,3)))
def fin2(b): return b
def signs(l,big='HARROW LAKE',n='9'):
    for x in (330,750): l.rect(x-20,1130,40,620,'#1a130e'); l.line([(x-6,1150),(x-4,1700)],3,'#3a2b1f')
    l.poly([(210,900),(874,884),(880,1230),(204,1240)],'#2c2018')
    for y in (985,1070,1155): l.line([(212,y),(872,y-6)],4,'#130d09')
    for i in range(26): x,y=random.uniform(230,800),random.uniform(915,1215); l.line([(x,y),(x+random.uniform(30,90),y-2)],2,'#4a382a',.6)
    for x,y in ((240,925),(846,915),(240,1208),(846,1200)): l.el(x,y,9,9,'#8ba4ba')
    c=l.c; c.select_font_face('Special Elite')
    for tx,y,fs in ((big,1010,86),('PEOPLE',1180,62)):
        c.set_font_size(fs); w=c.text_extents(tx)[2]; c.move_to(542-w/2-(60 if tx=='PEOPLE' else 0),y); l.col('#d9e6ee'); c.show_text(tx)
    c.set_font_size(120); c.move_to(712,1194); l.col('#eaf6ff'); c.show_text(n)
    l.blob([(196,906),(300,868),(540,858),(780,862),(890,892),(874,912),(560,898),(300,916)],'#e4f0f7')
    for q in range(17): x=230+q*39; l.poly([(x-11,1236),(x,1262+(q*37)%62),(x+11,1236)],'#b6daec')
def s_sign(t):
    bg=once('town',town_bg); u=(t-start['sign'])/(end['sign']-start['sign']); M=cam(bg,1.0+.10*u,560,1000); d=warpbg(bg,M)
    ph=phase('sign',t); side(d,M@T(-70,1300)@Sc(.22)@T(-550,-1786),ph,t,eye=1.6)
    M2=cam(bg,1.0+.20*u,540,1050)@T(0,70); draw(d,once('sg',lambda:(random.seed(3),spr(signs,[(-5,-6,'#cfe6f5',.5,5)]))[1]),M2); draw(d,once('drift',drift),T(0,-40)@cam(bg,1+.2*u,540,1000)); snow(d,t,1.1); return d
def shop_bg():
    random.seed(9); b=grad([(0,'#120d0b'),(.6,'#2b1b12'),(1,'#0b0706')]); l=L()
    for x in range(0,W,120): l.rect(x,0,6,1500,'#1a100b')
    for y in (330,620): 
        l.rect(-10,y,330,20,'#3a2415'); l.rect(790,y,330,20,'#3a2415')
    for x,y,k in ((60,330,0),(150,330,1),(245,330,2),(845,330,1),(940,330,0),(1020,330,2),(70,620,2),(170,620,0),(260,620,1),(860,620,0),(950,620,2),(1030,620,1)):
        c='#150c08'
        if k==0: l.rect(x-20,y-90,40,90,c); l.el(x,y-108,22,24,c); l.rect(x-20,y-168,40,46,c); l.line([(x-30,y-80),(x-34,y-30)],10,c); l.line([(x+30,y-80),(x+34,y-30)],10,c)
        if k==1: l.blob([(x-46,y-30),(x-30,y-80),(x+20,y-76),(x+34,y-120),(x+52,y-104),(x+40,y-40),(x+30,y-26)],c); l.line([(x-50,y-14),(x,y-2),(x+50,y-14)],8,c)
        if k==2: l.el(x,y-44,38,38,c); l.el(x,y-100,24,24,c); l.el(x-22,y-124,11,11,c); l.el(x+22,y-124,11,11,c)
    l.rect(0,1500,W,500,'#140c08'); 
    for i in range(-8,18): l.line([(540+(i-5)*110,1500),(540+(i-5)*260,1920)],3,'#080403')
    b=over(b,l,1.2); l=L(); l.el(180,900,220,260,'#ffb04a'); b=add(b,l,150,.75); l=L(); l.el(560,1620,480,120,'#ff9a3a'); b=add(b,l,90,.25); return bgr(b)
def backs(l):  # sentry from behind, waist up
    l.blob([(190,1960),(200,1500),(230,1150),(320,1000),(540,950),(760,1000),(850,1150),(880,1500),(890,1960)],K); l.limb([(540,980),(540,860)],150,140,K)
    l.blob([(420,860),(400,700),(404,520),(450,400),(540,365),(630,400),(676,520),(680,700),(660,860),(540,890)],K)
    for _ in range(330): x=random.uniform(412,668); y=random.uniform(395,840); g=random.uniform(20,42); l.limb([(x,y),(x+(x-540)*.09,y+g*.5),(x+(x-540)*.16,y+g)],4,1,random.choice(['#17130f','#241b13','#0b0907','#33251a']))
    l.line([(424,846),(540,880),(656,846)],16,'#8a6a42')
    for s in (-1,1):
        l.blob([(540+s*200,1080),(540+s*250,1010),(540+s*350,1040),(540+s*390,1130),(540+s*370,1210),(540+s*250,1180)],'#0b0806'); [l.line([(540+s*(220+q*8),1100+q*26),(540+s*300,1050+q*32),(540+s*376,1120+q*24)],6,'#6b4a2c') for q in range(3)]
        l.line([(540+s*160,1010),(540+s*110,1300),(540+s*120,1920)],5,'#2a1c12')
    l.line([(540,960),(540,1180)],5,'#2a1c12'); l.line([(540,1360),(540,1920)],5,'#2a1c12'); l.el(540,1270,62,62,'#3a2a1a'); l.el(540,1270,44,44,'#0b0806'); [l.el(540+54*math.cos(i*.785),1270+54*math.sin(i*.785),6,6,'#b08a50') for i in range(8)]
def bowk(l):
    for s in (-1,1): l.el(540+s*128,960,122,92,'#1a120b'); l.el(540+s*128,960,72,46,'#a87a3c')
    l.el(540,960,56,56,'#1a120b'); l.el(540,960,20,20,'#d9a95c')
WARM=[(-10,-3,'#ffb45a',.8,8),(9,-5,'#c97a3a',.35,7)]
def maker(l):   # old toymaker on a ladder, facing right
    k='#080504'
    for x in (120,270): l.line([(x,2000),(x+30,1060)],18,'#23150c')
    for i in range(9): l.line([(124+i*3,1940-i*96),(276+i*3,1940-i*96)],14,'#23150c')
    l.limb([(205,1500),(215,1640),(190,1746)],56,38,k); l.limb([(240,1500),(262,1600),(236,1650)],56,38,k); l.blob([(160,1730),(210,1726),(268,1748),(268,1768),(160,1768)],k); l.blob([(208,1636),(254,1632),(312,1652),(312,1672),(208,1672)],k)
    l.blob([(140,1500),(150,1330),(170,1200),(230,1160),(290,1190),(300,1320),(296,1510),(220,1530)],k); l.poly([(210,1260),(296,1260),(302,1520),(206,1520)],'#3a2414'); l.line([(214,1262),(236,1180)],7,'#3a2414')
    l.el(245,1095,50,56,k); l.blob([(270,1080),(318,1106),(290,1118),(300,1150),(262,1170),(230,1160)],k); l.blob([(262,1124),(312,1132),(300,1176),(268,1204),(240,1170)],'#8d8172')
    l.blob([(196,1070),(200,1040),(248,1026),(290,1044),(330,1064),(286,1070)],'#23150c'); l.line([(268,1088),(300,1088)],4,'#c79a55'); l.el(288,1090,12,12,'#c79a55'); l.el(288,1090,8,8,k)
def mkarm(l): k='#080504'; l.limb([(235,1225),(330,1290),(430,1268)],44,26,k); l.finger([(425,1266),(456,1250),(474,1262)],13,k); l.finger([(425,1270),(458,1268),(474,1280)],13,k); l.finger([(425,1276),(452,1286),(468,1296)],13,k)
def s_shop(t):
    bg=once('shop',lambda:bgr2(shop_bg())); a,b=start['shop'],end['shop']; u=(t-a)/(b-a); M=cam(bg,1+.12*u,520,1150); d=warpbg(bg,M); sy=says('shop'); gone=sm(sy[2]['t']-.5,sy[2]['t']+.2,t)
    draw(d,once('back',lambda:(random.seed(4),spr(backs,WARM,tex=.07))[1]),M)
    tw=min(t,word(sy[0],'gave')) ; ang=(math.floor(tw/.55)+sm(.0,.32,(tw%.55)))*30
    if gone>.5: ang+=(t-sy[2]['t'])*26*sm(sy[2]['t']+.6,sy[2]['t']+1.4,t)
    draw(d,once('bowk',lambda:spr(bowk,WARM)),M@T(540,1270)@Rz(ang)@T(-540,-960))
    if gone<1:
        w=1-gone; q=8*math.sin(t*11.4)*(t<tw+.01); draw(d,once('mk',lambda:spr(maker,WARM)),M,w); draw(d,once('mka',lambda:spr(mkarm,WARM)),M@about((235,1225),Rz(q*.5)),w)
    # lamp dies when he is gone; cold comes in
    if gone>0:
        f=d.astype('f4'); g=f.mean(2,keepdims=True); d=np.ascontiguousarray((f*(1-.75*gone)+(g*np.array([1.5,1.05,.7],'f4'))*.62*gone).clip(0,255).astype('u1')); snow(d,t,.7*gone,170)
    for x,y,z,p,q in FL[:60]: px.dot(d.ctypes.data,W,H,((x+t*.006*(p-.5)*4)%1)*W,((y-t*.01*q)%1)*H,2+z*3,46*(1-gone)*(.5+.5*math.sin(t*.8+p*20)))
    return d
def bgr2(x): return x
def cottage(l,x,y,s,lit=True,ink='#0d1726'):
    P=lambda p:[(x+a*s,y+b*s) for a,b in p]
    l.poly(P([(-300,0),(-300,-300),(300,-300),(300,0)]),ink); l.poly(P([(-360,-280),(-160,-520),(180,-520),(360,-280)]),'#0a1220'); l.poly(P([(-372,-276),(-164,-536),(184,-536),(372,-276),(340,-290),(172,-500),(-154,-500),(-338,-290)]),'#d3e3ee'); l.poly(P([(170,-520),(170,-640),(230,-640),(230,-470)]),'#0a1220'); l.poly(P([(160,-640),(240,-640),(236,-664),(164,-660)]),'#d3e3ee')
    for i in range(7): l.line(P([(-298,-40-i*40),(298,-40-i*40)]),2,'#1b2a40')
    l.poly(P([(-50,0),(-50,-200),(50,-200),(50,0)]),'#1c120c'); l.el(x+34*s,y-95*s,6*s,6*s,'#c79a55')
    for a in (-210,130): 
        l.poly(P([(a-8,-90),(a-8,-222),(a+98,-222),(a+98,-90)]),'#08101c'); l.poly(P([(a,-98),(a,-214),(a+90,-214),(a+90,-98)]),'#ffc05a' if lit else '#152338'); l.line(P([(a+45,-98),(a+45,-214)]),6*s,'#08101c'); l.line(P([(a,-156),(a+90,-156)]),6*s,'#08101c')
        if a>0 and lit: l.blob(P([(a+8,-98),(a+14,-140),(a+30,-150),(a+30,-178),(a+46,-184),(a+58,-172),(a+56,-150),(a+74,-138),(a+78,-98)]),'#3a1c0a')
def house_bg():
    random.seed(12); b=grad([(0,'#091224'),(.5,'#2a4568'),(.62,'#5d7f9f'),(1,'#36506c')]); l=L()
    for x in range(-20,1120,95):
        h=random.uniform(420,720); X=x+random.uniform(-20,20)
        for i in range(9): yy=1330-h*.1-i*h*.1; w=h*.2*(1-i/10); l.poly([(X-w,yy+20),(X,yy-h*.13),(X+w,yy+20)],'#1f3550')
    b=over(b,l,4); b=fog(b,'#9dbbd2',31,.55,800,1350); l=L(); l.blob([(-60,1330),(300,1290),(700,1310),(1140,1280),(1140,2000),(-60,2000)],'#8fb0c8'); b=over(b,l,3)
    l=L(); cottage(l,560,1370,1.15); b=over(b,l,.8); l=L(); [l.el(x,1190,75,75,'#ffb04a') for x in (370,760)]; b=add(b,l,55,.55); l=L(); [l.el(x,1450,120,32,'#ffb04a') for x in (370,760)]; b=add(b,l,30,.35)
    l=L(); l.blob([(-60,1480),(260,1440),(620,1465),(1140,1430),(1140,2000),(-60,2000)],'#b4cbdc'); return bgr(over(b,l,3))
def prnt(l): l.el(540,960,46,13,'#54718c'); l.el(494,960,17,11,'#54718c'); l.el(545,957,36,7,'#3f5a74')
def s_house(t):
    bg=once('hs',house_bg); a,b=start['house'],end['house']; u=(t-a)/(b-a); S=shake('house',t); M=S@cam(bg,1.02+.05*u,540,1300); d=warpbg(bg,M); ph=phase('house',t); k=.52; x0=-300; pr=once('pr',lambda:spr(prnt,bl=1.5))
    G=M@T(x0,1690)@Sc(k)@T(0,-1786)
    for j in range(-1,int(ph)+1):
        fx=550+j*STEP+LEG*math.sin(math.radians(A_))+20; draw(d,pr,G@T(fx+30,1786+(14 if j%2 else -6))@Sc(1.7)@T(-540,-960),.85)
    side(d,G,ph,t,eye=1.2); draw(d,once('drift',drift),S@T(0,45)); snow(d,t,1.1); return d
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
def s_window(t):
    bg=once('room',room_bg); a,b=start['window'],end['window']; u=(t-a)/(b-a); M=cam(bg,1+.12*u,500,760); d=warpbg(bg,M); out=once('out',outside); w=out.copy(); sy=says('window')
    sh=word(sy[0],'his shadow'); ph=(t-(sh-1.9))/.95; k=1.12
    f2=sm(sy[1]['t']-.2,sy[1]['end']+.35,t)
    if t<sy[1]['t']+.2 and t>sh-2.4: side(w,T(-1180,1950)@Sc(k)@T(0,-1786),max(0,ph),t,eye=.8)
    if f2>0: # he comes back and looks in, sliding in three clicks
        x=(1-tick(min(.999,f2),4)) if f2<1 else 0; front(w,T(-105+760*x,1960)@Sc(1.12)@T(0,-1786),0,t,eye=1.4*sm(.9,1,f2)+.15,still=True,turn=0)
    snow(w,t,1.2); R=(150,220,846,1200); m=once('wm',lambda:Spr(raw=wm())); q=np.dstack([w,np.zeros((H,W),'u1')]); q[220:1200,150:846,3]=255; q[q[...,3]==0]=0
    s=Spr.__new__(Spr); s.x,s.y=150,220; s.m=[np.ascontiguousarray(q[220:1200,150:846])]*3; draw(d,s,M)
    draw(d,once('fr',lambda:spr(frame_,[(5,3,'#8fb4d6',.35,6)])),M); draw(d,once('lamp',lambda:spr(lamp)),M); draw(d,once('sit',lambda:spr(sitter,[(-2,-7,'#a9c9e6',.6,6),(9,-2,'#ff9d3c',.6,7)])),cam(bg,1+.2*u,500,1000)@T(0,2*math.sin(t*1.6))); return d
def wm(): z=np.zeros((H,W,4),'f4'); z[400:410,400:410]=1; return z
CX,CY_=540,820; RX,RY=400,440
def above_bg():
    random.seed(16); b=grad([(0,'#7f9fba'),(1,'#93b2ca')]); n=noise(5,200,200); b=b*(.92+.16*n); l=L()
    for i in range(60): 
        x,y=random.uniform(0,W),random.uniform(0,H)
        if abs(x-CX)>RX+60 or abs(y-CY_)>RY+90: r=random.uniform(50,90); [l.poly([(x+math.cos(a_)*r*(1 if q%2 else .55)*(1-j*.28),y+math.sin(a_)*r*(1 if q%2 else .55)*(1-j*.28)) for q in range(18) for a_ in [q/18*6.283+j]],['#1c3148','#2a4663','#5a7c9a'][j]) for j in range(3)]
    b=over(b,l,1); l=L(); l.rect(CX-190+26,CY_-230+34,380,470,'#3f5d7a',.8); b=over(b,l,14)
    l=L(); l.rect(CX-190,CY_-230,380,460,'#c9dbe8'); l.rect(CX,CY_-230,190,460,'#a3bed2'); l.line([(CX,CY_-230),(CX,CY_+230)],7,'#f2f8fc'); l.rect(CX+70,CY_-150,56,56,'#22303f'); l.rect(CX+80,CY_-140,36,36,'#0a0f17')
    for i in range(11): l.line([(CX-186,CY_-215+i*43),(CX+186,CY_-215+i*43)],2,'#8fabc2',.5)
    l.rect(CX-46,CY_+230,92,46,'#6d5238'); l.rect(CX-46,CY_+230,92,12,'#d5e5f0'); b=over(b,l,1); return bgr(b)
def top_(l): # sentry from above, facing right (+x)
    l.blob([(540-210,960-70),(500,960-120),(560,960-60),(560,960+60),(500,960+120),(330,960+70),(300,960+20),(350,960)],'#0b0f1c'); l.blob([(500,850),(560,820),(600,850),(604,960),(600,1070),(560,1100),(500,1070),(486,960)],K); [l.line([(510,y),(592,y)],5,'#4d6680') for y in (850,875,1045,1070)]
    l.limb([(560,1085),(660,1080)],34,28,K); l.line([(520,1100),(830,1060)],12,'#0a0d15'); l.poly([(790,1090),(850,1130),(880,1050),(840,990),(800,1035)],'#c4e4f5'); l.el(552,960,72,72,K); [l.line([(552+20*math.cos(a),960+20*math.sin(a)),(552+68*math.cos(a+.2),960+68*math.sin(a+.2))],4,'#263750') for a in np.linspace(0,6.1,26)]; l.poly([(470,930),(430,900),(430,1020),(470,990)],'#7c9ab5')
def onring(a): return CX+RX*math.cos(a)*(1 if True else 0), CY_+RY*math.sin(a)
def shadow_():
    a=np.zeros((H,W),'f4')
    for n in ('cape','shaft','legL','legR','torso','head','armL','armR'):
        q=FR[n]; m=q.m[0][...,3].astype('f4')/255; y,x=q.y,q.x; a[y:y+m.shape[0],x:x+m.shape[1]]=np.maximum(a[y:y+m.shape[0],x:x+m.shape[1]],m)
    m=FR['key'].m[0][...,3]; R_=T(184,494)@Rz(-45)@Sc(.95)@T(-540+FR['key'].x,-960+FR['key'].y); a=np.maximum(a,cv2.warpAffine(m,R_[:2],(W,H)).astype('f4')/255)
    a=blur(a,7)[...,0]; return Spr(raw=np.dstack([a*.15,a*.086,a*.04,a]))
def s_above(t):
    bg=once('ab',above_bg); a,b=start['above'],end['above']; u=(t-a)/(b-a); sy=says('above'); h=hits('above')[0]; stop=sy[2]['t']-.05; M=cam(bg,1+.10*u+.10*sm(h-.05,h+.25,t),CX,CY_+40); d=warpbg(bg,M); tt=min(t,stop); p=MARCH['above'][0]
    nst=(stop-a)/p; tot=2*math.pi; ph=(tt-a)/p; f=math.floor(ph)+tick(ph%1); end_a=math.pi/2; ang=end_a-tot+ tot*min(1,f/nst); pr=once('pr2',lambda:spr(prnt,bl=1.))
    N=44
    for j in range(N):
        aa=end_a-tot+tot*j/N; 
        if aa>ang and j>0: 
            op=.35 if False else 0
        else: op=.95
        if op: x,y=onring(aa); tx,ty=-RX*math.sin(aa),RY*math.cos(aa); an=math.degrees(math.atan2(ty,tx)); o=15 if j%2 else -15; nn=math.hypot(tx,ty); draw(d,pr,M@T(x-ty/nn*o,y+tx/nn*o)@Rz(an)@Sc(-.55,.75)@T(-540,-960),op)
    x,y=onring(ang); tx,ty=-RX*math.sin(ang),RY*math.cos(ang); an=math.degrees(math.atan2(ty,tx)); face=sm(h-.02,h+.12,t); an=an+( -90 - an if ang>1.5 else 0)*face
    draw(d,once('top',lambda:spr(top_,[(-6,-8,'#e6f4ff',.6,7)])),M@T(x,y)@Rz(an+3*math.sin(math.pi*ph)*(t<stop))@Sc(.52)@T(-545,-960))
    if t>h:  # shadow creeps over the house
        v=sm(h,h+1.6,t); draw(d,once('shd',shadow_),M@T(540,1262)@Sc(.44,.47*v+.001)@T(-560,-1786),.66)
    snow(d,t,.8,220,wind=.4); return d
def frozen(l,x,s,pose):
    k='#0a1220'; y=1600; P=lambda a,b:(x+a*s,y+b*s)
    l.limb([P(-24,-250),P(-30,-120),P(-32,0)],46*s,34*s,k); l.limb([P(26,-250),P(34,-120),P(30,0)],46*s,34*s,k); l.blob([P(-66,-240),P(-74,-420),P(-52,-500),P(0,-516),P(52,-500),P(74,-420),P(66,-240)],k); l.limb([P(0,-510),P(0,-550)],34*s,32*s,k); l.el(*P(0,-596),44*s,54*s,k)
    if pose==0: l.limb([P(58,-470),P(120,-400),P(178,-420)],34*s,22*s,k); [l.finger([P(176,-420),P(204,-428+q*9),P(226,-424+q*13)],9*s,k) for q in range(4)]; l.limb([P(-58,-470),P(-92,-360),P(-80,-250)],34*s,22*s,k)
    if pose==1: l.limb([P(58,-470),P(110,-560),P(90,-660)],34*s,22*s,k); [l.finger([P(90,-655),P(72+q*14,-690),P(64+q*18,-722)],9*s,k) for q in range(4)]; l.limb([P(-58,-470),P(-100,-370),P(-60,-290)],34*s,22*s,k)
    if pose==2: [l.limb([P(q*58,-470),P(q*96,-380),P(q*20,-350)],34*s,22*s,k) for q in (-1,1)]
    l.blob([P(-46,-630),P(-20,-668),P(24,-666),P(48,-628),P(0,-640)],'#d5e5f0'); [l.blob([P(q*78,-476),P(q*60,-512),P(q*30,-512),P(q*44,-490)],'#d5e5f0') for q in (-1,1)]
    for q in range(6): l.poly([P(-60+q*22,-244),P(-54+q*22,-200+(q*31)%36),P(-46+q*22,-244)],'#a9d3ea')
    for a,b_ in ((-16,-600),(16,-600)): l.el(*P(a,b_),5*s,5*s,'#bfe9ff')
def frz(l):
    for x,s,p in ((90,.72,1),(250,.78,2),(850,.76,0),(1010,.72,2)): frozen(l,x,s*.95,p)
    for x,s,p in ((400,.98,0),(690,1.0,1)): frozen(l,x,s,p)
def s_others(t):
    bg=once('gate',lambda:bgr(GATE)); a,b=start['others'],end['others']; e=says('others')[0]; h=hits('others')[0]; go=word(e,'step aside')-.35; v=sm(h-.05,h+.2,t); S=T(math.sin(t*50)*7*math.exp(-6*max(0,t-h))*(t>h),0); z=1+.05*(t-a)/(b-a)+.10*v; M=S@cam(bg,z,540,1250); d=warpbg(bg,M)
    vis=sm(go-.1,go+.5,t); draw(d,once('frz',lambda:spr(frz,[(-7,-8,'#d6efff',.8,7),(7,-5,'#9cc9e6',.5,6)])),M,vis)
    draw(d,once('fgl',lambda:light([(x,1000 if s>.9 else 1160,90,300,'#7fd4ff',1,0) for x,s in ((90,.7),(250,.7),(400,1),(690,1),(850,.7),(1010,.7))],60)),M,.07*vis+.16*v,True)
    ph=(t-go)/.6; n=min(3,max(0,ph)); q=math.floor(n)+(tick(n%1) if n<3 else 0); front(d,S@T(0,0)@cam(bg,1.0,540,1786)@T(178*q,0),n if 0<n<3 else 0,t,eye=1.2,turn=-7*sm(go+1.6,go+1.9,t),still=not 0<n<3)
    draw(d,once('drift',drift),S); snow(d,t,1.1); return d
def door_(l):
    l.rect(0,0,W,H,'#130c08')
    for i in range(6): l.rect(i*190-10,0,184,H,['#1d130c','#1a110b'][i%2]); [l.line([(i*190+random.uniform(5,160),random.uniform(0,1900)) for _ in (0,)]+[(i*190+90,960),(i*190+random.uniform(20,150),1900)],2,'#2e1f14',.5) for _ in range(5)]
    for y in (190,1500): l.rect(0,y,W,60,'#0c0806'); [l.el(70+q*188,y+30,14,14,'#4d4238') for q in range(6)]
    l.el(540,800,372,372,'#4d4238'); l.el(540,800,350,350,'#1a1512'); [l.el(540+361*math.cos(i*.5236),800+361*math.sin(i*.5236),12,12,'#8d7f6e') for i in range(12)]
    c=l.c; c.set_operator(cairo.OPERATOR_CLEAR); c.arc(540,800,330,0,7); c.fill(); c.set_operator(cairo.OPERATOR_OVER)
def s_end(t):
    bg=once('gate',lambda:bgr(GATE)); a=start['end']; e=says('end')[0]; h=hits('end')[0]; u=t-a; near=sm(word(e,'or tonight')-.1,word(e,'or tonight')+.1,t); z=1.15+.10*u/4+.55*near; M=T(0,330)@cam(bg,z,540,470); d=warpbg(bg,M); front(d,M,0,t,eye=1.1+.9*sm(h-.05,h+.1,t),turn=(-5+5*near)*(1),still=True); snow(d,t,1); z2=1+.05*u+ .35*sm(h-.05,h+.25,t); draw(d,once('door',lambda:(random.seed(2),spr(door_,[(-3,-4,'#8fb4d6',.35,5)]))[1]),cam(bg,z2,540,800)); return d
# ---------------- captions (short chunks timed by letters spoken)
def chunks():
    out=[]
    for e in EV:
        if e['kind']!='say': continue
        ws=e['text'].split(); cost=[len(w)+(4 if w[-1] in ',.:' else 1.5) for w in ws]; tot=sum(cost)-3; cur=[];t0=e['t'];acc=0
        for i,w in enumerate(ws):
            cur.append(w); acc+=cost[i]
            if i==len(ws)-1 or w[-1]=='.' or w[-1] in ',:' and len(cur)>=2 or len(' '.join(cur+[ws[i+1]]))>19:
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
g_=np.mgrid[0:H,0:W]; vig=(np.clip(1.14-.62*(((g_[1]-W/2)/(W*.72))**2+((g_[0]-H*.47)/(H*.70))**2),.22,1)*255).astype('u1')
def frame(sc,t,cap=True):
    d=np.ascontiguousarray(globals()['s_'+sc](t)); a,b=start[sc],end[sc]; g=1.1*(1 if sc==order[0] else sm(a,a+.12,t)); 
    if sc==order[-1]: g*=1-sm(TOT-.5,TOT-.42,t)
    px.finish(d.ctypes.data,vig.ctypes.data,W*H,int(t*FPS)*7919+12345,g)
    if cap:
        for t0,t1,tx in CH:
            if t0<=t<t1:
                q=1-.05*(1-sm(t0,t0+.1,t)); im=np.ascontiguousarray(cv2.warpAffine(capimg(tx),np.float32([[q,0,W/2*(1-q)],[0,q,110*(1-q)]]),(W,220))); px.over(d.ctypes.data+1290*W*3,im.ctypes.data,W*220,1)
    return d
if __name__=='__main__':
    if sys.argv[1]=='still':
        o=[]
        for a in sys.argv[3:]: t=float(a); sc=[s for s in order if start[s]<=t][-1]; o.append(cv2.resize(frame(sc,t),(450,800),interpolation=cv2.INTER_AREA))
        n=5; o+= [o[0]*0]*((-len(o))%n); cv2.imwrite(sys.argv[2],np.vstack([np.hstack(o[i:i+n]) for i in range(0,len(o),n)]))
    else:
        for sc in sys.argv[1:]:
            i0=math.ceil(start[sc]*FPS-1e-6); i1=math.ceil(end[sc]*FPS-1e-6)
            p=subprocess.Popen(f'ffmpeg -y -loglevel error -f rawvideo -pix_fmt rgb24 -s {W}x{H} -r {FPS} -i - -vf scale=out_color_matrix=bt709:out_range=tv,format=yuv420p -c:v libx264 -preset veryfast -crf 18 -maxrate 14M -bufsize 20M -threads 1 -g 60 -colorspace bt709 -color_primaries bt709 -color_trc bt709 -video_track_timescale 30000 v_{sc}.mp4',shell=True,stdin=subprocess.PIPE)
            for i in range(i0,i1): p.stdin.write(cv2.cvtColor(frame(sc,i/FPS),cv2.COLOR_BGR2RGB).tobytes())
            p.stdin.close(); assert p.wait()==0; print(sc,i1-i0,flush=True)
