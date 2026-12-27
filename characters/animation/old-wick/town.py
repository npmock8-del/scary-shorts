from base import *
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
