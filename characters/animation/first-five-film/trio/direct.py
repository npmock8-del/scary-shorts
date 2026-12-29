"""The first five monsters: every shot of the town, the portraits, the reveals and the three rebuilt stories."""
import json,math,numpy as np
from kit import *
class TL:
    def __init__(s,p):
        j=json.load(open(p)); s.EV=j['ev']; s.TOT=j['total']; s.st={}; [s.st.setdefault(e['scene'],e['t']) for e in s.EV]; s.SAY={}; [s.SAY.setdefault(e['scene'],[]).append(e) for e in s.EV if e['kind']=='say']; s.HITS=[e['t'] for e in s.EV if e['kind']=='sfx']; s.order=list(s.st); s.end={k:(s.st[s.order[i+1]] if i+1<len(s.order) else s.TOT) for i,k in enumerate(s.order)}
    def at(s,t): return [k for k in s.order if s.st[k]<=t+1e-6][-1]
def word(e,w): i=e['text'].lower().index(w); return e['t']+(e['end']-e['t'])*i/len(e['text'])
F1,C1,W1=[TL(f'../tl/{d}/tl.json') for d in ('frost-sentry','stair-child','old-wick')]
VO=json.load(open('../vo.json'))
pulse=lambda t,x,k=6: math.exp(-max(0,t-x)*k)*(t>=x)
# ================================================================ 1. THE FROST SENTRY
MA={'march':(.82,0),'sign':(.82,.3),'house':(1.0,0),'window':(.95,.2),'above':(.62,0),'others':(.95,0)}
def mk(sc,S): p,o=MA[sc]; return March(F1.st[sc]-o*p,p,S)
def moonlit(u,k=1.): light(u,0,u['root']+A(1.9,3.6,1.9),COLD*1.7*k,2); light(u,1,u['root']+A(-1.8,2.6,-.5),COLD*1.1*k,0)
def f_hook(t):
    u=base(1); out(u); u['gate']=1.; k=t/F1.end['hook']; e=snap(t,.10,14)*(.35+.65*sm(.1,.3,t))+.6*sm(1.75,1.9,t); tu=.20*(1-sm(0,.12,t))-.12*sm(1.25,1.33,t)+.16*sm(1.75,1.83,t)
    h=sentry(u,t,(0,0,-.6),0,None,.2+.9*max(0,e),(tu,.02,.02*math.sin(t)),key=math.floor(t/.42)*1.05); light(u,0,(1.3,3.2,1.1),COLD*(.7+.3*k),2); light(u,1,(-1.0,2.3,.2),COLD*.35,0); u['fogd']=.06
    return u,h+mix((.34,-.42,1.45),(.16,-.28,.92),k),h+A(-.10,.13-.05*k,-.1),42,h
def f_march(t):
    u=base(1); out(u); u.update(gate=1.,mv=A(-.12,.34,-.93)); m=mk('march',1.0); a=F1.st['march']; k=(t-a)/(F1.end['march']-a); z=-1.0+m.x(t)-m.x(a); h=sentry(u,t,(0,0,z),0,m,1.,(.06*math.sin(t*1.2),.05,0),axe='carry',cape=.30); moonlit(u); j=.018*pulse((t-m.t0)%m.P,0,9)
    return u,A(.75-.3*k,.42+j,z+4.3-1.4*k),A(-.18,1.95+j,z),50,h
def f_sign(t):
    u=base(1); out(u,gnd=1.); u.update(town=1.,sign=1.,signp=A(1.30,0,.10),signa=-.30,num='9',lamps=.0); m=mk('sign',.95); a=F1.st['sign']; k=(t-a)/(F1.end['sign']-a); x=-5.3+m.x(t)-m.x(a); h=sentry(u,t,(x,0,-2.4),math.pi/2-.12,m,1.3,(-.3,.05,0),axe='carry',cape=.35); light(u,0,(1.9,1.4,1.2),W*.42*(1+.06*math.sin(t*12)),2); light(u,1,(x+.8,3.4,-1.),COLD*1.3,1)
    return u,mix((-.2,.75,3.5),(.45,.95,2.9),k),mix((-.1,1.65,-1.),(.35,1.60,-1.),k),50,mix((1.3,1.4,.1),h,sm(.35,.7,k))
def f_shop(t):
    u=base(4); s=F1.SAY['shop']; a=F1.st['shop']; c1=s[1]['t']-.18; c2=s[2]['t']-.12; tw=min(t,word(s[0],'gave')); key=(math.floor(tw/.55)+sm(0,.32,(tw%.55)))*math.pi/6
    u.update(au=A(.070,.050,.036),ad=A(.040,.027,.018),fogc=A(.006,.004,.003),fogd=.03,gain=2.7,flame=1.,glow=.0012); fl=1+.06*math.sin(t*11)+.04*math.sin(t*19)
    if t<c1:
        k=(t-a)/(c1-a); h=sentry(u,t,(-.45,0,-.55),math.pi-.30,None,0.,axe='rest',key=key); u['xst']=1.; u['npe']=1; w=.10*math.sin(t*11.4)*(t<tw+.01); u['pe'][:7]=(.42,.62,.10,0,-1.95+w,1.0,12.4); light(u,0,(1.0,.99,-.5),W*1.7*fl,2); light(u,1,(-1.7,2.7,1.0),W*1.9,1); light(u,2,(.5,2.6,1.7),A(1,.78,.58)*.75,0)
        return u,mix((.95,1.55,2.35),(.62,1.75,1.55),k),mix((-.15,1.60,-.5),(-.25,1.85,-.5),k),50,world(u,A(0,1.1,-.35))
    g=sm(c2,c2+.5,t); k=(t-c1)/(F1.end['shop']-c1); h=sentry(u,t,(0,0,-1.0),.0,None,.0+1.2*snap(t,c2+.55,10),(.10-.2*sm(c2+.5,c2+.65,t),.18-.10*g,0),key=0.); light(u,0,(1.0,.99,-.5),W*1.5*fl*(1-.93*g),2); light(u,1,(-1.3,1.4,1.3),mix(W*1.5,COLD*1.0,g),1); light(u,2,(.9,3.0,.6),mix(A(1,.8,.6)*.6,COLD*.8,g),0); u['flame']=1-g if g<.95 else 0.
    if t<c2: u['npe']=1; u['pe'][:7]=(-.52,0,.30,0,math.pi-.35,1.,12.4)
    if t>c2: u['snow']=.5; u['au']=A(.040,.052,.080)
    return u,mix((-.55,.62,2.6),(-.42,.55,2.1),k),mix((.02,1.75,-.8),(.0,2.05,-.8),sm(.2,1,k)),52,h
def f_house(t):
    u=base(1); out(u); u.update(cot=1.55,cotp=A(.7,0,-2.7),mv=A(-.22,.33,-.92)); u['lit'][3]=1.; m=mk('house',.92); a=F1.st['house']; k=(t-a)/(F1.end['house']-a); x=-3.4+m.x(t)-m.x(a); h=sentry(u,t,(x,0,-.55),math.pi/2,m,1.1,(-.25,.04,0),axe='carry',cape=.36); i=0
    for j in range(math.floor(m.ph(t))-8,math.floor(m.ph(t))+1):
        X=-3.4+m.S*(j+.5)-m.x(a); u['fp'][4*i:4*i+4]=(X,-.55+(.18 if j%2 else -.18),math.pi/2,.75); i+=1
    u['nf']=i; light(u,0,(1.2,1.6,-1.7),W*1.6,2); light(u,1,(x+.9,3.8,1.6),COLD*1.7,1); j=.014*pulse((t-m.t0)%m.P,0,9)
    return u,A(mix([-1.7],[.6],k)[0],.55+j,4.3),A(mix([-1.6],[.2],k)[0],1.75+j,-.8),54,h
def room(u,lamp=1.,town=0.): u.update(sc=0,mc=COLD*3.0,md=A(-.12,.40,-.9),mv=A(-.1,.3,-.95),au=A(.055,.060,.090),ad=A(.028,.022,.022),fogc=A(.006,.006,.012),fogd=.03,ray=.0045,gnd=1.,chair=1.,gain=2.7,ap=6.,town=town); light(u,0,(.95,1.05,-1.05),W*.60*lamp,2)
def f_window(t):
    u=base(0); s=F1.SAY['window']; a=F1.st['window']; q=word(s[0],'then'); room(u,1-.35*sm(q,q+1.,t)); k=(t-a)/(F1.end['window']-a); stop=s[1]['t']-.15; m=mk('window',.42); x=-2.6+2.78*sm(q-.5,stop,t); lk=sm(stop+.1,stop+.6,t); e=1.2*sm(stop+.35,stop+.8,t); walk=m if q-.5<t<stop else None
    h=sentry(u,t,(x,0,-2.45+.30*lk),math.pi/2*(1-lk),walk,.25+e,(0,.10*lk,.12*lk),lean=.12*lk,axe='carry',scl=1.22,cape=.2); light(u,1,(-.35,2.0,-1.70),COLD*.10*lk,0); light(u,2,(-1.3,2.2,1.),COLD*.18,0)
    return u,mix((.55,1.42,1.75),(.12,1.50,.62),sm(0,1,k)),mix((-.05,1.45,-1.6),(.06,1.62,-1.6),k),mix([52],[46],k)[0],mix((-.1,1.3,-.3),h,sm(q,q+.6,t))
CX,CZ,RR=0.,-1.9,3.15
def f_above(t):
    u=base(1); out(u); hit=F1.HITS[0]; a=F1.st['above']; u.update(cot=1.15,cotp=A(CX,0,CZ+1.4),snow=.35,gain=1.35,fogd=.012,wind=.4); u['lit'][3]=1.; m=mk('above',.86); an=-1.35+(m.x(t)-m.x(a))/RR; n=24
    for i in range(24): b=.9+i*2*math.pi/24; r=RR+(.13 if i%2 else -.13); u['fp'][4*i:4*i+4]=(CX+math.cos(b)*r,CZ+math.sin(b)*r,math.atan2(-math.sin(b),math.cos(b)),.62)
    u['nf']=24; p=A(CX+math.cos(an)*RR,0,CZ+math.sin(an)*RR); yaw=math.atan2(-math.sin(an),math.cos(an))
    if t<hit:
        k=(t-a)/(hit-a); h=sentry(u,t,p,yaw,m,1.,axe='carry',cape=.3); light(u,0,p+A(1.,3.2,.6),COLD*1.6,1); light(u,1,(CX,1.6,CZ+2.0),W*1.4,0); u['mc']=COLD*1.5; u['md']=A(-.55,.62,-.55)
        return u,A(CX+.5,mix([7.2],[10.2],sm(0,.8,k))[0],CZ+2.6),A(CX,0,CZ+.25),46,A(CX,.5,CZ)
    k=(t-hit)/(F1.end['above']-hit); an=1.25; p=A(CX+math.cos(an)*RR,0,CZ+math.sin(an)*RR); lk=snap(t,hit+.05,10); h=sentry(u,t,p,1.9-1.55*lk,None,1.35,(.0,-.62*lk,.10),axe='rest'); u.update(nf=24,snow=1.,gain=1.65); light(u,0,p+A(1.2,4.0,1.4),COLD*2.0,2); light(u,1,(CX,1.6,CZ+1.7),W*1.8,0); j=.05*pulse(t,hit,9)
    return u,p+A(.95-.25*k,4.6-.25*k,1.55-.2*k)+A(j*math.sin(t*70),j*math.cos(t*60),0),h+A(-.25,-.45,-.1),46,h
def f_others(t):
    u=base(1); out(u); a=F1.st['others']; H=F1.HITS[1]; u.update(gate=1.,ice=1.,mv=A(.2,.36,-.9)); sa=word(F1.SAY['others'][0],'step aside')-.1; s=sm(sa,sa+1.3,t); k=(t-a)/(F1.end['others']-a); m=March(H-1.05,.55,.9); h=sentry(u,t,(-.05-1.35*s,0,-.35),.10+.25*s,None,1.,(.12*s,.05+.06*math.sin(t*.8),0),axe='rest',cape=.15,R=(.40,.98,.12))
    P=[(.55,0,-1.15,.0,-.15,1.,10.4),(1.12,0,-1.35,0,-.35,.72,12.4),(1.62,0,-1.10,0,-.45,.98,11.4),(.05,0,-1.55,0,.05,1.02,12.4)]; u['npe']=4 if t>=H-.02 else 0; u['pe'][:28]=np.ravel(P); light(u,0,(1.4,3.3,1.6),COLD*(1.0+.8*s),2); light(u,1,(.9,1.0,.25),A(.7,.95,1.2)*.42*pulse(t,H,.5)*s,0); light(u,2,(-1.9,2.6,.6),COLD*.8,0); j=.03*pulse(t,H,7)
    return u,mix(mix((.05,.95,3.5),(.25,1.05,2.75),min(1,(t-a)/(H-.6-a))),(.62,1.20,1.55),sm(H-.6-a,F1.end['others']-a,t-a))+A(j*math.sin(t*70),j*math.cos(t*60),0),mix((-.02,2.0,-.4),(.72,1.28,-1.1),s),50,mix(h,(.8,1.3,-1.1),s)
def f_end(t):
    u=base(1); out(u); a=F1.st['end']; J=F1.HITS[-1]; k=(t-a)/(J-a); j=max(0,t-J); e=snap(t,J,16,.25); h=sentry(u,t,(0,0,-1.5+.35*k+.42*max(0,min(1.1,e))),0,None,.9+.4*k+.8*(t>J),(.10*math.sin(t*1.1)*(t<J)+.03*math.sin(t*80)*(t>J),.10*k,.16*sm(.3,.7,k)),lean=.10*k,axe='rest'); light(u,0,(1.0,3.2,.8),COLD*1.0,2); light(u,1,(-.8,2.0,.3),COLD*.35,0); u['mask']=.40+.015*math.sin(t*1.7)
    def fx(c,tt):
        H_,W_=c.shape[:2]; y,x=np.mgrid[0:H_,0:W_].astype('f4'); r=np.sqrt((x-W_/2)**2+(y-H_/2)**2)/H_; R=.455+.03*k; inside=np.clip((R-r)/.012,0,1)[...,None]; rim=np.exp(-((r-R-.018)/.012)**2)[...,None]; n=np.random.default_rng(3).random((1,W_//3)).repeat(H_//12,0).astype('f4'); import cv2; g=cv2.resize(n,(W_,H_),interpolation=cv2.INTER_LINEAR)[...,None]; wood=(.028+.045*g)*np.array([1.25,.80,.58],'f4')*np.clip(1.5-r*1.25,0,1)[...,None]; ang=np.arctan2(y-H_/2,x-W_/2)[...,None]; br=rim*(.35+.3*np.cos(ang+2.2))*np.array([1.,.66,.30],'f4'); return c*inside*np.clip(1.12-(r/R)**4*.75,0,1)[...,None]+wood*(1-inside)*(r>R+.03)[...,None]+br
    u['fx']=fx if t<J+.62 else (lambda c,tt:c*0)
    return u,h*A(1,0,0)+A(0,2.40,.62),h*A(1,.0,1)+A(0,2.50,-.3),mix([44],[40],k)[0],h
# ================================================================ 2. THE STAIR CHILD
SH,SD=.185,.285
W_={'one':1,'two':2,'three':3,'four':4,'five':5,'six':6,'seven':7,'eight':8,'nine':9}
NUM={W_[e['text'].lower().strip('.')]:e['t'] for e in C1.EV if e['kind']=='say' and e['text'].lower().strip('.') in W_}
CS={}; [CS.setdefault(e['scene'],[]).append(e) for e in C1.EV if e['kind']=='say' and e['text'].lower().strip('.') not in W_]
class Cyc:
    def __init__(s,a,n=1,h=.32,gap=.12,sl=.30): s.a=a;s.n=n;s.h=h;s.p1=a+h;s.p2=s.p1+gap+h;s.b0=s.p2+gap;s.sl=sl;s.bumps=[s.b0+sl*(i+1) for i in range(n)]
    def hand(s,w,t): p=s.p1 if w==0 else s.p2; u=min(1,max(0,(t-(p-s.h))/s.h)); return u*u*(3-2*u),math.sin(math.pi*u)
    def body(s,t): return sum(min(1,max(0,(t-(s.b0+i*s.sl))/s.sl))**1.8 for i in range(s.n))
    def jolt(s,t): return sum(math.exp(-(t-b)*13)*math.cos((t-b)*38) for b in s.bumps if t>=b)
_r=CS['reveal']; WHO=Cyc(NUM[1],1,.26,.05,.26); FIVE=Cyc(NUM[5]+.05,3,.42,.12,.30); SIX=Cyc(CS['crawl'][1]['t'],3,.42,.08,.32); EIGHT=[Cyc(NUM[8],1,.20,.03,.22),Cyc(_r[0]['t']+1.35,1,.24,.05,.24),Cyc(_r[1]['t']-.05,1,.24,.05,.26)]
def stairs(u,door=1.25,k=1.): u.update(sc=2,au=A(.030,.044,.049)*k,ad=A(.013,.020,.021)*k,fogc=A(.004,.011,.012),fogd=.05,door=door,glow=.005,gain=2.8,ap=6.); light(u,0,(0,3.1,-5.3),TEAL*3.1*k,2)
def onstep(u,t,idx,H0,H1,hr=(0,0,0),eye=1.,mouth=0.,look=(0,0),crouch=.55,jolt=0.,gr=(.2,.2),yaw=0.):
    """idx: which step he sits on (10 is the landing). H0,H1: step each hand rests on, with lift 0..1"""
    f=idx-math.floor(idx); i=math.floor(idx); yy=(min(i,9)+1)*SH if f==0 else (min(i,9)+1)*SH+(SH if i<9 or 1 else 0)*max(0,1-(1-f)*1.0)**.6*(1 if i<9 else 0); z=-(idx+.5)*SD+.02
    def H(h,s): k,l=h; kk=math.floor(k); fr=k-kk; y=(min(kk,9)+1)*SH*(1-fr)+(min(kk+1,9)+1)*SH*fr; return A(s*(.33+.03*l),y+.055+.30*l,-(k)*SD-.05)
    hp,hl=H(H0,1),H(H1,-1); return kid(u,t,(0,yy+.012*jolt,z),yaw,hp,hl,hr,eye,mouth,crouch,look,dr=(.10,-.42+.3*H0[1],1),dl=(-.10,-.42+.3*H1[1],1),nr=(0,-1,-.45),nl=(0,-1,-.45),gr=gr[0]+.45*(1-H0[1]),gl=gr[1]+.45*(1-H1[1]),bulge=.42,feet=[(.10,.05,.10),(-.10,.05,.10)])
def cyc(u,t,c,i0,reach=3,**k):
    p0,l0=c.hand(0,t); p1,l1=c.hand(1,t); b=c.body(t); s=c.n; return onstep(u,t,max(0,i0-b),(max(-.4,i0-reach+s-s*p0),l0),(max(-.4,i0-reach+s-s*p1),l1),jolt=c.jolt(t),**k)
def c_hook(t):
    u=base(2); stairs(u,.35+.95*sm(0,1.1,t)); k=t/C1.end['hook']; h=onstep(u,t,9.,(6.3,0),(6.3,0),(.06*math.sin(t*1.3),.10,.22*sm(.6,1.5,t)),.4+.75*sm(.05,.35,t),.15*k,(0,-.3)); light(u,1,h+A(-.45,.30,.70),A(.85,1.,.96)*(.10+.09*k),1); light(u,2,h+A(.6,.8,-.5),TEAL*.5,0)
    return u,h+mix((.30,-.42,1.55),(.10,-.16,.92),sm(0,1,k)),h+A(-.10,-.05+.02*k,0),44,h
def c_who(t):
    u=base(2); stairs(u); a=C1.st['who']; k=(t-a)/(C1.end['who']-a); h=cyc(u,t,WHO,9,hr=(.10*math.sin(t*.9),.10,-.16+.10*math.sin(t*.7)),eye=1.,mouth=.1); light(u,1,h+A(-.7,.1,1.3),A(.8,1.,.96)*.42,1); light(u,2,h+A(.7,.8,-.4),TEAL*.45,0)
    return u,mix((-.42,.62,.95),(-.20,.98,.10),k),mix((.05,1.75,-2.2),(0,2.02,-2.4),k),50,h
def c_sign(t):
    u=base(1); out(u); a=C1.st['sign']; k=(t-a)/(C1.end['sign']-a); u.update(town=1.,sign=1.,signp=A(0,0,-.55),signa=.0,num='8',lamps=.25); r=sm(a+.25,a+1.1,t); rr_=min(1.03,snap(t,a+1.75,9,.4)) if t>a+1.75 else 0.; r2=max(0,min(1,rr_)); g=lambda s:A(s*(.30+.02*s),1.52+.265*r,-.555+.035)
    h=kid(u,t,(0,.98-2.7*(1-rr_),-.98),0,g(1),g(-1),(.0,.22,.20*math.sin(t*.8)*r2),1.*r2,.2,.2,(0,-.4),scl=1.18,dr=(.05,-.62,.62),dl=(-.05,-.62,.62),nr=(0,-.6,-.9),nl=(0,-.6,-.9),gr=.35,gl=.35,bulge=.25,feet=[(.06,.36,.0),(-.06,.36,.0)]); light(u,0,(.9,1.9,.75),W*.42*(1+.06*math.sin(t*12)),2); light(u,1,(-1.0,2.4,-.2),COLD*.6,0)
    return u,mix((.75,1.05,2.0),(.28,1.42,1.45),k),mix((0,1.42,-.6),(0,1.70,-.7),k),46,mix((0,1.4,-.5),h,.5*r2)
def c_wait(t):
    u=base(2); a=C1.st['wait']; cg=word(CS['wait'][0],'the cold')-.1; f=sm(cg,cg+1.1,t); stairs(u,1.25,1.); u['ap']=4.5; k=(t-a)/(C1.end['wait']-a); LY=10*SH
    u['npe']=1; u['pe'][:7]=(.62,0,1.15,0,.35,.98,12.4); u['ice']=f*1.05; u['nb']=.30; light(u,1,(.10,1.9,.9),W*1.3*(1-f)+COLD*1.5*f,2)
    h=onstep(u,t,10.,(9.1,0),(9.1,0),(.12*math.sin(t*.8),.32,0),.6,0.,crouch=.6); light(u,2,h+A(.6,.9,-.9),TEAL*.16,0)
    if f>0: u['fogc']=mix(A(.004,.011,.012),A(.03,.05,.07),f); u['snow']=.4*f
    return u,mix((.78,LY+1.62,-4.10),(.72,LY+1.45,-3.75),k),mix((.25,1.15,.2),(.36,.95,.6),k),56,A(0,.9,.9) if t>cg-.4 else mix(h,(0,.9,.9),sm(a+.3,a+1.3,t))
def c_crawl(t):
    u=base(2); a=C1.st['crawl']; c=CS['crawl'][1]['t']-.45
    if t<c:
        stairs(u,1.3,1.1); u['cut']=1.; k=(t-a)/(c-a); h=cyc(u,t,FIVE,8,hr=(.55*sm(a+2.2,a+3.,t),.18,0),eye=1.,mouth=.15,look=(.6,0)); y=u['root'][1]; z=u['root'][2]; u['glow']=.0008; light(u,1,(2.6,y+1.5,z+2.0),A(.75,1.,.96)*1.7,2); light(u,2,h+A(-.3,.9,-.6),TEAL*.4,0)
        return u,A(2.55-.35*k,y+.55,z+1.35),A(.0,y+.22,z+.42),48,h
    stairs(u); k=(t-c)/(C1.end['crawl']-c); h=cyc(u,t,SIX,5,hr=(.05*math.sin(t),.16,.14*math.sin(t*.9)),eye=1.1,mouth=.25,look=(0,-.2)); light(u,1,(-.6,1.1,.6),A(.85,1.,.96)*.45,2); light(u,2,h+A(.6,.7,-.4),TEAL*.5,0); l=sm(SIX.p2-.1,SIX.p2+.5,t)
    return u,mix((.62,.62,.62),(.22,.72,.78),k),mix((.30,.55,-.75),h+A(-.05,-.08,0),l),mix([46],[42],l)[0],mix((.33,.60,-.7),h,l)
GROW=CS['home'][0]['t']+1.15; GROWN=GROW+1.5
def c_home(t):
    u=base(2); stairs(u,.55,.9); a=C1.st['home']; k=(t-a)/(C1.end['home']-a); g=sm(GROW,GROWN,t); u['xst']=g; u['ap']=3.; light(u,1,(.70,1.75,.9),W*.85*(1+.05*math.sin(t*13)),2); light(u,2,(0,2.6,-3.6),TEAL*.35,0); j=.012*g*(1-g)*4*math.sin(t*60)+.02*pulse(t,GROWN,8)*math.sin(t*50)
    u['who']=0; u['fx']=lambda c,tt:chalk(c,u,g); return u,mix((-.40,.80,1.75),(-.18,1.35,.55),sm(0,1,k))+A(0,j,0),mix((0,1.05,-1.2),(0,1.95,-3.0),sm(.1,.8,k))+A(0,j,0),52,mix((0,.8,-1.),(0,1.9,-3.),sm(.2,.7,k))
def chalk(c,u,g):
    import cairocffi as cairo
    H_,W_=c.shape[:2]; ro,ta=u['ro'],u['ta']; Fw=ta-ro; Fw=Fw/np.linalg.norm(Fw); R=np.cross(Fw,[0,1,0]); R/=np.linalg.norm(R); Up=np.cross(R,Fw); k=math.tan(u['fov']/2); s=cairo.ImageSurface(cairo.FORMAT_ARGB32,W_,H_); x=cairo.Context(s); x.select_font_face('Reenie Beanie')
    for i in range(1,11):
        p=A(-.62,(i+.42)*SH,-i*SD) if i<10 else A(-.62,(10+.5*g)*SH,-10*SD); a=1. if i<10 else max(0,g*1.6-.6)
        if a<=0: continue
        d=p-ro; z=float(d@Fw); X=float(d@R)/(z*k)*H_/2+W_/2; Y=H_/2-float(d@Up)/(z*k)*H_/2; fs=.24/(z*k)*H_/2; x.set_font_size(fs); e=x.text_extents(str(i)); x.move_to(X-e[2]/2,Y+fs*.22); x.set_source_rgba(*((.92,.95,.90) if i<10 else (1.,.25,.20)),a*(.62 if i<10 else .95)); x.show_text(str(i))
    s.flush(); m=np.frombuffer(s.get_data(),'u1').reshape(H_,W_,4).astype('f4')/255; return c*(1-m[...,3:]*.85)+m[...,2::-1]*.85
def c_reveal(t):
    u=base(2); stairs(u); a=C1.st['reveal']; e=C1.end['reveal']; k=(t-a)/(e-a); i=sum(t>=c.a for c in EIGHT)-1; c=EIGHT[max(0,i)]; h=cyc(u,t,c,[5,4,3][max(0,i)],hr=(.02*math.sin(t),.12-.04*k,.30*sm(_r[0]['t'],_r[0]['t']+.5,t)*(1-sm(_r[1]['t'],_r[1]['t']+.3,t))),eye=1.+.25*k,mouth=.15+.5*k,look=(0,-.1)); light(u,1,(-.55,1.25,.75),A(.85,1.,.96)*(.42-.15*k),2); light(u,2,h+A(.6,.8,-.5),TEAL*.6,0); j=.012*c.jolt(t)
    return u,mix((.22,.80,1.55),(.10,1.12,.50),sm(0,1,k))+A(0,j,0),h+A(-.03,-.10*(1-k),0),mix([46],[40],k)[0],h
def c_end(t):
    u=base(2); stairs(u,1.3,.8); a=C1.st['end']; J=C1.HITS[-1]; k=(t-a)/(J-a); e=snap(t,J,16,.25); j=t>J; r=A(0,0,.42+.10*k+.34*max(0,min(1.1,e))); hs=lambda s:r+A(s*(.36-.04*k),1.18+.05*math.sin(t*1.4+s)+.06*max(0,e),.36+.10*max(0,e)); h=kid(u,t,r+A(0,.10,0),0,hs(1),hs(-1),(.03*math.sin(t*1.2)+.03*math.sin(t*83)*j,.0,(.26*sm(.25,.7,k))*(not j)+.04*math.sin(t*77)*j),1.05+.35*k+.4*j,.25+.35*k+1.1*max(0,min(1.05,e)),0.,(0,0),dr=(-.10,.92,.30),dl=(.10,.92,.30),nr=(0,-.3,1),nl=(0,-.3,1),gr=.10,gl=.10,bulge=.34); light(u,1,h+A(-.40,-.30,.55),A(.85,1.,.96)*(.17-.05*k),1); light(u,2,h+A(.6,.7,-.6),TEAL*.6,0); q=.03*pulse(t,J,6)
    if t>J+.62: u['fx']=lambda c,tt:c*0
    return u,A(.06+q*math.sin(t*90),1.10+q*math.cos(t*80),mix([1.95],[1.62],k)[0]),h+A(0,-.02,0),44,h
# ================================================================ 3. OLD WICK
st3=W1.st; S3=W1.SAY; T_WHO=Tip(st3['who']-.5,1.45,.80,stop=S3['who'][0]['end']+.3); T_SIGN=Tip(S3['sign'][1]['t']-.4,1.25,.60); T_WALK=Tip(word(S3['walk'][0],'he leans')-1.5*3-.05,1.5,.98); T_H=Tip(st3['houses']-.6,1.35,.95,stop=st3['houses']-.6+4.05); WIN=Tip(st3['window']-.1,1.25,.80,stop=word(S3['window'][0],'outside'))
E0=S3['houses'][0]; a_,b_=word(E0,'from every')-.1,E0['end']+.25; HOUSE_OFF=[a_+(b_-a_)*i/4 for i in range(5)]; c_=word(S3['sign'][0],'every lamp')-.1; LAMP_OFF=[c_+.17*i for i in range(9)]; BLINKS=[1.15,word(S3['walk'][0],'forward')+.1]; H3=W1.HITS
bl=lambda t: 1. if any(b<=t<b+.17 for b in BLINKS) else 0.
def street(u,lamps=1.,posts=0.): out(u,gnd=2.); u.update(pk=posts,street=1.,mv=A(.18,.36,-.9),lamps=lamps,gain=2.35)
def w_hook(t):
    u=base(1); street(u); k=t/W1.end['hook']; l=sm(.05,1.0,t); h=wick(u,t,(-.35,0,-1.4),.95,None,.3+.8*l,(-.25,.05,0),lean=.10,lift=-.20+.26*l,mode=bl(t),mouth=.1); light(u,1,h+A(.5,.15,.8),W*.12,0); light(u,2,h+A(-.6,.7,-.5),COLD*.5,0); f=mix(u['lpos'],h,.45)
    return u,f+mix((.75,-.15,1.45),(.55,-.06,1.02),k),f+A(-.06,.02,0),44,mix(u['lpos'],h,.5)
def w_who(t):
    u=base(1); street(u); a=st3['who']; k=(t-a)/(W1.end['who']-a); yaw=.35; d=A(math.sin(yaw),0,math.cos(yaw)); x=T_WHO.x(t)-T_WHO.x(a); h=wick(u,t,A(-.75,0,-3.3)+d*x,yaw,T_WHO,1.,(.12*math.sin(t),.05,0),hx=.40); light(u,1,u['root']+A(-1.2,2.3,.4),COLD*.6,0); return u,mix((.95,.50,.85),(.70,.62,.55),k),u['root']+mix((.25,1.05,0),(.18,1.0,0),k),50,h
def w_sign(t):
    u=base(1); out(u,gnd=1.); a=st3['sign']; s2=S3['sign'][1]['t']; u.update(town=1.,sign=1.,signp=A(.95,0,.25) if t<s2-.35 else A(2.1,0,-.6),signa=-.28,num='7',lamps=1.); 
    for i,x in enumerate(LAMP_OFF): u['lit'][(3+i*4)%9+4 if 0 else 4+i]=1-sm(x,x+.12,t) if i!=4 else 1.
    if t<s2-.35: k=(t-a)/(s2-.35-a); light(u,0,(1.6,1.1,1.1),W*.32,2); return u,mix((.1,1.25,3.2),(.25,1.45,2.6),k),mix((.45,1.75,-2),(.3,1.75,-3),k),50,mix((.95,1.4,.3),(0,1.5,-9),sm(.3,.8,k))
    k=(t-s2+.35)/(W1.end['sign']-s2+.35); x=T_SIGN.x(t)-T_SIGN.x(s2-.35); h=wick(u,t,(-1.5+x,0,-.7),math.pi/2-.25,T_SIGN,1.,(-.2,.05,0),bright=.35+.65*sm(s2,s2+.6,t)); light(u,1,(-1.6,2.4,.3),COLD*.7,0); u['lit'][8]=1-sm(s2-.1,s2+.1,t); return u,mix((-.35,.62,1.95),(.10,.80,1.65),k),mix((-.75,1.05,-.7),(-.25,1.05,-.7),k),50,h
def w_walk(t):
    u=base(1); street(u); a=st3['walk']; k=(t-a)/(W1.end['walk']-a); yaw=.62; d=A(math.sin(yaw),0,math.cos(yaw)); x=T_WALK.x(t)-T_WALK.x(a); h=wick(u,t,A(-1.55,0,-3.0)+d*x,yaw,T_WALK,1.,(.10*math.sin(t*.9),.0,0),mode=bl(t),hx=.42); r=u['root']; light(u,1,r+A(-1.1,2.3,-.3),COLD*.75,0); light(u,2,r+A(1.4,1.2,1.4),COLD*.18,0); return u,r+mix((1.75,.55,1.35),(1.20,.62,1.55),k),r+mix((.25,.86,.15),(.22,.90,.15),k),50,h
def w_houses(t):
    u=base(1); street(u); a=st3['houses']; k=(t-a)/(W1.end['houses']-a); 
    u['lit'][:]=0.
    for i in (10,5,9,4,8,3,7,2): u['lit'][i]=1.
    for x,g in zip(HOUSE_OFF,((10,),(5,),(9,),(8,3),(7,2))):
        for i in g: u['lit'][i]=1-sm(x,x+.14,t)
    s=S3['houses'][1]; last=sm(s['t'],s['t']+.9,t); yaw=math.pi-.25-.75*last; d=A(math.sin(math.pi-.25),0,math.cos(math.pi-.25)); x=T_H.x(t)-T_H.x(a); h=wick(u,t,A(-.35,0,.55)+d*x,yaw,T_H,1.,(-.4*last,-.05,0),bright=1+.5*k,R=(.58,1.02,.34)); light(u,1,u['root']+A(1.2,2.4,1.2),COLD*.9,0); light(u,2,(2.1,1.3,-4.6),W*1.5,0)
    return u,mix((.75,1.35,3.4),(-1.05,1.30,1.0),sm(.1,1,k)),mix((.1,1.30,-2),(1.0,1.20,-3.6),sm(.1,1,k)),54,h
def w_window(t):
    u=base(0); a=st3['window']; k=(t-a)/(W1.end['window']-a); out_=word(S3['window'][0],'outside'); room(u,1-.55*sm(out_,out_+1.2,t)); x=WIN.x(t)-WIN.x(WIN.stop); y=sm(WIN.stop,WIN.stop+.6,t); h=wick(u,t,(-.45+x if x<0 else -.45,0.10,-2.75),math.pi/2*(1-y)+.35*y,WIN if t<WIN.stop+.3 else None,1.1,(0,0,0),lean=.10,lift=.02+.16*y,scl=1.22,lsz=1.35); light(u,1,(-1.4,2.2,1.),COLD*.18,0); light(u,2,h+A(.4,.2,.5),W*.10*y,0); q=sm(word(S3['window'][0],"don't"),W1.end['window'],t)
    return u,mix((.60,1.42,1.65),(.02,1.46,.10),sm(0,1,k)),mix((-.05,1.42,-1.6),u['lpos']*A(1,1,1)+A(0,.03,0),sm(.35,1,k)),mix([52],[40],q)[0],mix((-.1,1.3,-.3),u['lpos'],sm(.2,.5,k))
def w_reveal(t):
    u=base(1); street(u,.0); a=st3['reveal']; J=H3[0]; k=(t-a)/(W1.end['reveal']-a); s=S3['reveal'][1]; dart=0.
    pts=[(s['t']-.4,(0,0)),(s['t']+.35,(-.9,.1)),(s['t']+1.1,(.9,.0)),(s['t']+1.7,(.35,.5)),(s['t']+2.4,(-.7,-.1)),(s['t']+3.1,(.6,.1)),(s['t']+3.7,(0,0))]; g=A(0,0)
    for x,p in pts: g=mix(g,p,sm(x,x+.12,t))
    h=wick(u,t,(-.55,0,-1.6),.55,None,.9,(0,.08,0),lean=.05,lift=.02,mode=1. if t>=J else 0.,lsz=1.45,bright=1.1+.5*pulse(t,J,4)); L0=u['lpos']; cam=L0+mix((.10,.04,.80),(.03,.03,.56),k); cam=cam+A(.012*pulse(t,J,7)*math.sin(t*70),0,0); u['gaze']=cam+A(g[0]*.42,g[1]*.35,0); u['lsw'][2]=.8*math.exp(-max(0,t-J)*2.5)+.35*math.sin(t*2.2)**2; u['lsw'][:2]*=.3; light(u,1,L0+A(.25,.25,.55),A(1,.85,.65)*.10,0); light(u,2,h+A(-.5,.6,-.4),COLD*.5,0); u['ap']=9.
    pb=sm(s['t']+1.6,W1.end['reveal'],t); return u,cam+A(.16,.02,.75)*pb,L0+A(-.10*pb,.07*pb-.01,0),44,L0+A(0,0,.06)
def w_end(t):
    u=base(1); street(u,.0); a=st3['end']; J=H3[-1]; k=(t-a)/(J-a); e=snap(t,J,16,.25); ju=max(0,min(1.1,e)); r=A(-.20,0,-1.55+.30*k+.30*ju); h=wick(u,t,r,.12,None,1.+.6*k+1.*(t>J),(.05*math.sin(t*1.1)+.03*math.sin(t*81)*(t>J),.02,.10*sm(.3,.8,k)*(t<J)),lean=.12+.12*ju,lift=-.10+.12*sm(.2,.8,k)-.10*ju,hx=.46,mode=1.,mouth=.15+.9*ju,lsz=1.25,bright=1.+.4*k); cam=A(.12,1.18,.42); u['gaze']=cam; u['lsw'][:2]*=.4; light(u,1,h+A(.25,-.30,.45),W*(.16-.04*k),1); light(u,2,h+A(-.6,.7,-.5),COLD*.6,0); q=.03*pulse(t,J,6)
    if t>J+.62: u['fx']=lambda c,tt:c*0
    return u,cam+mix((0,0,.25),(0,0,-.05),k)+A(q*math.sin(t*90),q*math.cos(t*80),0),mix(mix(h,u['lpos'],.42),h,ju),46,h
def run(T,pre):
    fn={k:globals()[pre+k] for k in T.order}
    def f(t): u,ro,ta,fov,foc=fn[T.at(t)](t); return pack(u,ro,ta,fov,t,foc)
    return f
# ================================================================ REVEALS (no words)
RD=5.5
def r1(t):
    u=base(1); out(u); u.update(gate=1.,wind=2.6,mv=A(.02,.30,-.95),fogd=.085); on=sm(3.05,3.20,t); hit=3.1; e=.0+1.35*snap(t,1.35,12)*(t>1.35); g=sm(2.65,hit,t); ax=(A(.36,.02+.30*(sm(2.2,2.7,t)-g),.22),A(.36,1.58+.30*(sm(2.2,2.7,t)-g),.18)); h=sentry(u,t,(0,0,-.7),0,None,e,(.0,.22-.24*sm(1.2,1.7,t),0),axe=ax,R=(.36,.98+.30*(sm(2.2,2.7,t)-g),.20),cape=.55); 
    u['mc']=COLD*1.5; u['exp']=.62+.50*(t>=hit); light(u,0,(1.7,3.4,1.6),COLD*(.08+2.0*on+2.*pulse(t,hit,5)),2); light(u,1,(-1.7,2.4,-.2),COLD*(.25+.9*on),0); light(u,2,(0,2.6,-1.75),COLD*1.2*(1-on*.5),0); q=.05*pulse(t,hit,6); k=sm(0,3.0,t)
    ro=mix((.55,.25,2.1),(.25,1.35,2.6),k) if t<hit else mix((-.95,.38,3.0),(-.80,.45,2.6),(t-hit)/(RD-hit)); ta=mix((0,.45,-.6),(0,2.55,-.6),k) if t<hit else A(.05,1.98,-.6); return pack(u,ro+A(q*math.sin(t*80),q*math.cos(t*70),0),ta,44 if t<hit else 52,t,h)
def r2(t):
    u=base(2); hit=3.1; op=sm(.35,2.2,t); u.update(sc=2,au=A(.012,.017,.019),ad=A(.006,.009,.010),fogc=A(.004,.011,.012),fogd=.05,door=1.35*op,glow=.007,gain=2.8,ap=5.); light(u,0,(0,3.1,-5.3),TEAL*3.6*op,2); i=t>=hit; dn=2.*sm(1.9,2.9,t); e=1.25*snap(t,hit-.02,16)*(t>hit-.02)
    if not i: h=onstep(u,t,10.,(9.2,0),(9.2,0),(.25*math.sin(t*.5),.05,0),0.,0.,crouch=.25); light(u,2,(.6,3.,-3.3),TEAL*.3*op,0); return pack(u,mix((-.30,.62,1.5),(-.10,.95,.5),sm(0,hit,t)),mix((0,1.75,-2.6),(0,2.15,-2.8),t/hit),46,t,h)
    k=(t-hit)/(RD-hit); h=onstep(u,t,7.,(4.2,0),(4.2,0),(.02*math.sin(t*2),.10,.42*sm(.35,.75,k)),max(0,e),.1+.5*sm(.3,.8,k),(0,-.1)); u['au']=A(.028,.040,.045); light(u,1,h+A(-.55,-.10,.75),A(.85,1.,.96)*.24,1); light(u,2,h+A(.6,.8,-.5),TEAL*.6,0); q=.03*pulse(t,hit,7); return pack(u,h+mix((.10,-.22,1.15),(.04,-.12,.86),k)+A(q*math.sin(t*80),q*math.cos(t*70),0),h+A(0,-.06,0),44,t,h)
def r3(t):
    u=base(1); street(u,0.); hit=3.1; u.update(fogd=.08); u['mc']=COLD*.55; u['au']=A(.026,.036,.056); q=.03*pulse(t,hit,7); br=.75+.25*math.sin(t*7)+.6*pulse(t,hit,4); u['exp']=.62 if t<hit else 1.05
    if t<hit: m=Tip(-2.,1.3,.85,stop=2.5); x=m.x(t)-m.x(0); h=wick(u,t,(-.35,0,-6.8+x*1.55),.10,m,.0,(0,.25,0),lean=0,hx=.36,bright=br*.9,lsz=1.35); light(u,2,h+A(.0,1.,-1.2),COLD*.8,0); return pack(u,mix((.55,.45,.6),(.40,.70,.2),t/hit),mix((-.15,1.0,-6),(-.1,1.05,-3.),t/hit),44,t,u['lpos'])
    k=(t-hit)/(RD-hit); h=wick(u,t,(-.30,0,-1.7),.42,None,.4+1.1*sm(.0,.12,k),(-.05,.05-.05*k,.10*k),lean=.12,lift=.00+.14*sm(0,.35,k),hx=.44,mode=1. if k>.42 else 0.,bright=br*1.15,mouth=.1+.4*k,lsz=1.25); u['gaze']=A(.35,1.25,.4); light(u,1,h+A(.35,-.15,.55),W*.17,1); light(u,2,h+A(-.6,.7,-.4),COLD*.7,0); return pack(u,mix((.55,1.02,.15),(.40,1.12,-.08),k)+A(q*math.sin(t*80),q*math.cos(t*70),0),mix(h,u['lpos'],.38),46,t,h)
# ================================================================ WHO THEY WERE: living portraits that freeze over
def portrait(n):
    ev=VO[f'p{n+1}']['ev']; D=VO[f'p{n+1}']['frames']/30; fz=ev[-1]['t']+.15
    def g(t):
        u=base(3); k=t/D; f=sm(fz,D-.15,t); u.update(pk=n,au=mix((.046,.038,.040),(.030,.040,.060),f),ad=A(.024,.018,.020),fogc=A(.004,.003,.004),fogd=.04,gain=2.6,ap=4.,flame=.85*(1-sm(.55,.8,f)) if f<.75 else 0.); blink=max(max(0,1-abs(t-b)/.10) for b in (1.7,4.6,7.9,8.25,11.8,15.0))
        u['ptn']=A(.24*math.sin(t*.42+n)*(1-f)+.0*f,.05*math.sin(t*.55+1)*(1-f)+.03,.55+.35*math.sin(t*.3)-.9*f); u['pbl']=blink*(1-f); u['look']=mix((.6*math.sin(t*.7+n),.2*math.sin(t*.5)),(0,.1),sm(0,.35,f)); fl=(1+.07*math.sin(t*11)+.05*math.sin(t*17.3)); w=1-.97*sm(.35,.8,f)
        light(u,0,(-.62,1.555,.10),W*.30*fl*w,1); light(u,1,(.50,1.98,.95),mix(A(1,.80,.60)*.42,COLD*.55,f),2); light(u,2,(-.16,1.72,.34),mix(W*.085*fl,COLD*.05,f),0)
        ro=mix((.42-.10*(n%2),1.66,1.75),(.02,1.625,.80),sm(0,1,k)**.9); ta=mix((-.12,1.60,0),(0,1.625,0),sm(0,.8,k)); u['fx']=lambda c,tt:frost(c,f); return pack(u,ro,ta,46,t,(0,1.62,-.10))
    return g,D
_fr={}
def frost(c,f):
    """ice creeping in from the edges of the lens"""
    if f<=.01: return c
    import cv2
    H_,W_=c.shape[:2]
    if 'n' not in _fr:
        g=np.random.default_rng(4); n=sum(cv2.resize(g.random((max(2,9*2**i),max(2,16*2**i))).astype('f4'),(W_,H_),interpolation=cv2.INTER_CUBIC)*.5**i for i in range(6))/1.97; fe=np.abs(n-.5)*2; y,x=np.mgrid[0:H_,0:W_].astype('f4'); d=np.minimum(np.minimum(x,W_-x)/H_,np.minimum(y,H_-y)/H_); 
        im=np.zeros((H_,W_),'f4')
        for _ in range(900):
            s=g.integers(4); p=np.array([g.random()*W_,0.]) if s==0 else np.array([g.random()*W_,H_]) if s==1 else np.array([0.,g.random()*H_]) if s==2 else np.array([W_,g.random()*H_]); an=math.atan2(H_/2-p[1],W_/2-p[0])+g.normal(0,.6)
            for k in range(int(g.integers(5,16))): q=p+np.array([math.cos(an),math.sin(an)])*g.uniform(16,34); cv2.line(im,tuple(int(v) for v in p),tuple(int(v) for v in q),float(g.uniform(.35,1)),1,cv2.LINE_AA); b=an+g.choice([-1,1])*1.0; r=q+np.array([math.cos(b),math.sin(b)])*g.uniform(8,26); cv2.line(im,tuple(int(v) for v in q),tuple(int(v) for v in r),.5,1,cv2.LINE_AA); p=q; an+=g.normal(0,.12)
        _fr.update(n=n,d=d,im=im+cv2.GaussianBlur(im,(0,0),3)*.8,fe=fe)
    m=np.clip((f*.66-_fr['d']-(_fr['n']-.5)*.55+.06)/.16,0,1)[...,None]; c2=c*(1-.35*m)+m*(.10+.42*_fr['im'][...,None]+.16*(1-_fr['fe'][...,None]))*np.array([.62,.82,1.],'f4')*.62; l=c2.mean(2,keepdims=True); return c2*(1-.45*f)+l*np.array([.80,.98,1.16],'f4')*.45*f
# ================================================================ THE TOWN
TV=VO['town']['ev']; TD=VO['town']['frames']/30; tt_=[e['t'] for e in TV]; T_L=tt_[1]-.25; T_V=tt_[2]-.2; T_V2=word(TV[2],'so when')-.1; T_F=tt_[4]-.3; T_F2=word(TV[4],'and the cold')-.15; T_D=tt_[5]-.2; T_D2=tt_[6]-.2; T_S=tt_[7]-.4; T_S2=tt_[8]-.2; T_S3=tt_[9]-.25
FOLK=[(-1.15,0,-.95,0,2.95,1.,10.4),(-.62,0,-1.15,0,3.05,.98,11.4),(-.05,0,-1.00,0,3.2,1.02,12.4),(.50,0,-1.18,0,3.3,.96,11.4),(1.02,0,-.98,0,3.35,.70,12.4),(1.52,0,-1.12,0,3.5,1.01,10.4)]
def folk(u,t,face=0,ice=0.):
    u['npe']=6
    for i,p in enumerate(FOLK): q=list(p); q[4]=(p[4]-math.pi if face else p[4])+.05*math.sin(t*.8+i*2)*(1-ice); u['pe'][7*i:7*i+7]=q
    u['ice']=ice*1.05
def town(t):
    if t<T_L: return r1(1.0+t*.5)
    if t<T_V: # the road in
        k=(t-T_L)/(T_V-T_L); u=base(1); out(u,gnd=1.); u.update(town=1.,sign=1.,signp=A(1.15,0,-.2),signa=-.30,num='',mv=A(-.20,.30,-.93)); light(u,0,(.35,1.5,1.1),W*.85,2); light(u,1,(-2.,1.3,-7.6),W*2.4,0); return pack(u,mix((-.9,2.5,4.4),(-.25,1.45,2.0),sm(0,1,k)),mix((.2,1.5,-6),(.25,1.65,-6),k),50,t,mix((1.1,1.4,-.1),(0,1.5,-8),sm(.55,.9,k)))
    if t<T_F: # promises at the water
        u=base(1); out(u,gnd=0.); u.update(frz=0.,snow=.5,gain=2.3)
        if t<T_V2: k=(t-T_V)/(T_V2-T_V); folk(u,t); light(u,0,(0,1.15,-1.45),W*1.0,0); light(u,1,(-1.6,2.6,1.0),COLD*.8,0); light(u,2,(2.2,1.8,.8),W*.5,1); return pack(u,mix((-1.9,1.75,2.4),(-1.2,1.5,1.7),k),mix((.2,1.15,-1.6),(.3,1.2,-1.8),k),50,t,(0,1.2,-1.))
        k=(t-T_V2)/(T_F-T_V2); folk(u,t,1); x=mix([-1.15],[1.05],sm(0,1,k))[0]; light(u,0,(x-.15,1.08,-.52),W*.34,0); light(u,1,(x+1.3,1.9,.9),W*.85,2); light(u,2,(x-1.2,2.3,-1.6),COLD*1.1,0); return pack(u,A(x+.38,1.34,.42),A(x,1.36,-1.),42,t,(x,1.4,-.98))
    if t<T_D:
        if t<T_F2: # the lake turns to ice
            k=(t-T_F)/(T_F2-T_F); z=sm(.28,.95,k); u=base(1); out(u,gnd=0.); u.update(town=1.,frz=z,snow=.4+.6*z,wind=1+1.5*z,fogc=A(.010,.016,.026)*(1+2*z)); light(u,0,(-3,1.3,-7.4),W*2.2,0); light(u,1,(0,-.6,-1.2),A(.25,.7,1.)*.0,0); return pack(u,mix((.5,.62,2.4),(.1,.34,1.2),k),mix((0,.55,-3),(0,.75,-4),k),50,t,(0,.1,-1.2))
        k=(t-T_F2)/(T_D-T_F2); u=base(1); street(u,1.,1.-sm(.55,.8,k)); u.update(mv=A(.18,.36,-.9),fogd=.05+.10*k,fogc=A(.02,.034,.055)*(1+1.2*k),wind=1+2.5*k)
        for i in range(5): on=1-sm(.12+.15*(4-i),.18+.15*(4-i),1-k if 0 else k*1.0+0) if 0 else 1-sm(.10+.17*i,.16+.17*i,k); u['lit'][i]=on; u['lit'][5+i]=1-sm(.17+.17*i,.23+.17*i,k)
        u['lamps']=1.-.0*k; n=int(k*14); 
        for j in range(min(24,n)): u['fp'][4*j:4*j+4]=(-.05+(.13 if j%2 else -.13),-6.5+.58*j,0,.7)
        u['nf']=n; light(u,0,(0,2.4,-6+7*k),A(.55,.8,1.1)*1.3,0); return pack(u,mix((.35,1.15,2.9),(.15,.75,2.6),k),mix((0,1.35,-4),(0,.95,-3),k),52,t,(0,.6,-6.5+.58*n))
    if t<T_S: # nobody left
        u=base(1); out(u,gnd=0.,frost=.5); u.update(town=1.,lamps=0. if t<T_D2 else 1.,gain=2.5); folk(u,T_D,1,1.); u['lit'][:]=0.
        if t<T_D2: k=(t-T_D)/(T_D2-T_D); light(u,0,(1.8,2.8,1.6),COLD*1.7,2); light(u,1,(-2.4,2.,-.2),COLD*.8,0); return pack(u,mix((2.3,1.2,2.3),(1.4,1.3,1.7),k),mix((.2,1.1,-1.2),(.15,1.2,-1.2),k),48,t,(.4,1.2,-1.))
        k=(t-T_D2)/(T_S-T_D2); gl=sm(.15,.6,k)*(1+.08*math.sin(t*9)); light(u,0,(-.05,1.13,-.66),W*.060*gl,0); light(u,1,(1.2,2.2,.8),COLD*.42,2); light(u,2,(-1.4,2.2,-1.6),COLD*.5,0); return pack(u,mix((.36,1.42,.35),(.14,1.36,-.10),k),mix((-.05,1.42,-1.),(-.05,1.40,-1.),k),42,t,(-.05,1.42,-.9))
    if t<T_S2: # the sign
        k=(t-T_S)/(T_S2-T_S); u=base(1); out(u,gnd=1.); e=word(TV[7],'nobody left'); q=sm(e-.2,e+.5,t); u.update(town=1.,sign=1.,signp=A(.35,0,-.3),signa=-.12,num='9',lamps=0.); h=sentry(u,t,(-1.55,0,-3.6),.32,None,1.3*q,(0,.12,0),axe='rest',cape=.4); light(u,0,(1.3,1.5,.9),W*.40*(1-.5*q),2); light(u,1,(-2.6,3.8,-2.6),COLD*(.3+1.1*q),0); return pack(u,mix((.55,1.15,2.5),(.30,1.30,1.75),k),mix((.2,1.45,-.4),(-.15,1.55,-.6),k),48,t,mix((.35,1.4,-.3),h,.7*q))
    if t<T_S3: # a rule
        k=(t-T_S2)/(T_S3-T_S2); u=base(1); street(u,0.); u['fogd']=.075; m=Tip(T_S2-.4,1.35,.85); x=m.x(t)-m.x(T_S2); h=wick(u,t,(-.75+x*.35,0,-3.6+x*.9),.36,m,1.1,(.1,.05,0),bright=1.25,hx=.40); light(u,1,u['root']+A(-1.3,2.4,-.6),COLD*1.0,0); return pack(u,mix((1.0,.55,1.3),(.7,.6,.9),k),u['root']+A(.35,1.0,0),50,t,h)
    k=(t-T_S3)/(TD-T_S3); return f_hook_pack(t,k)
def f_hook_pack(t,k):
    u=base(1); out(u); u.update(gate=1.,fogd=.10,wind=2.); h=sentry(u,t,(0,0,-1.),0,None,1.3*sm(.1,.4,k),(0,.05,0),cape=.5); light(u,1,(-1.7,2.6,-1.7),COLD*1.6,0); light(u,2,(1.7,2.6,-1.7),COLD*1.6,0); return pack(u,mix((0,.9,4.6),(0,1.2,3.6),k),A(0,1.75,-1),44,t,h)
# ================================================================ THE END OF THIS CHAPTER
OV=VO['outro']['ev']; OD=VO['outro']['frames']/30; o_=[e['t'] for e in OV]; O_F=o_[1]-.3; O_Y=o_[2]-.25; O_A=o_[3]-.3; O_S=o_[4]-.3
def outro(t):
    if t<O_Y:
        k=(max(t,O_F)-O_F)/(O_Y-O_F); u=base(5); out(u,gnd=1.); u['sc']=5; u.update(mv=A(.12,.26,-.95),gain=2.35); u['ptn']=A(.35,0,0); light(u,0,(-2.4,2.8,1.),COLD*1.3,2); light(u,1,(2.4,2.6,-3.),COLD*1.4,0); light(u,2,(-1.1,2.7,-2.6),COLD*.9,0); return pack(u,mix((-.35,.85,3.4),(.35,1.15,1.9),sm(0,1,k)),mix((-.1,1.65,-1.8),(.55,1.60,-1.8),sm(0,1,k)),50,t,mix((-1.1,1.8,-1.5),(1.1,1.8,-1.8),sm(.3,.9,k)))
    if t<O_A: # the empty post, and he looks at you
        k=(t-O_Y)/(O_A-O_Y); u=base(5); out(u,gnd=1.); u['sc']=5; u.update(mv=A(.12,.26,-.95),gain=2.4); tr=snap(t,O_Y+1.15,9); u['ptn']=A(.9-1.15*tr,0,0); u['eye']=1.4*sm(O_Y+1.2,O_Y+1.4,t); light(u,0,(-2.2,2.6,.6),COLD*.9,2); light(u,1,(-.3,2.5,-2.8),COLD*1.2,0); return pack(u,mix((-.72,1.72,.55),(-.98,1.84,-.05),k),A(-1.12,1.98,-1.5),44,t,(-1.13,2.,-1.45))
    if t<O_S: k=(t-O_A)/(O_S-O_A); u=base(1); out(u,gnd=0.); u.update(town=1.,lamps=0.); return pack(u,(0,1.4,2.6),(0,1.5,-2),50,t,(0,1.5,-5))
    k=(t-O_S)/(OD-O_S); u=base(1); out(u,gnd=0.); u.update(town=1.,sign=1.,signp=A(-.95,0,-.6),signa=.22,num=('5','4',sm(O_S+4.75,O_S+5.2,t)),lamps=.0,mv=A(.30,.28,-.9)); light(u,0,(-1.7,1.25,.8),W*.42*(1+.05*math.sin(t*11)),2); light(u,1,(1.6,2.6,.2),COLD*.5,0); return pack(u,mix((-.45,1.25,2.5),(.05,1.34,2.2),sm(0,1,k)),mix((-.55,1.45,-1.),(.0,1.50,-1.),sm(0,1,k)),50,t,(-.95,1.4,-.5))
SEG={'s1':(run(F1,'f_'),F1.TOT),'s2':(run(C1,'c_'),C1.TOT),'s3':(run(W1,'w_'),W1.TOT),'r1':(r1,RD),'r2':(r2,RD),'r3':(r3,RD),'town':(town,TD),'outro':(outro,OD)}
for n in range(5): SEG[f'p{n+1}']=portrait(n)
CUTS={'s1':[F1.st[k] for k in F1.order]+F1.HITS+[F1.SAY['shop'][1]['t']-.18,F1.SAY['shop'][2]['t']-.12],'s2':[C1.st[k] for k in C1.order]+C1.HITS+[CS['crawl'][1]['t']-.45],'s3':[W1.st[k] for k in W1.order]+H3+[S3['sign'][1]['t']-.35]+[b+d for b in BLINKS for d in (0,.17)],'r1':[3.1],'r2':[3.1],'r3':[3.1,3.1+.42*(RD-3.1)],'town':[T_L,T_V,T_V2,T_F,T_F2,T_D,T_D2,T_S,T_S2,T_S3],'outro':[O_F,O_Y,O_A,O_S]}

SKIP={'town':[(0,T_L)],'outro':[(0,O_F),(O_A,O_S)]} # covered by the montage and the five strips
