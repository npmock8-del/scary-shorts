import numpy as np,cv2,ctypes,sys,math,os,time
import cairocffi as cairo
from direct import *
cv2.setNumThreads(1); W_,H_,RW,RH=[int(x) for x in os.environ.get('RES','1920,1080,960,540').split(',')]
C=ctypes.CDLL(os.path.abspath('drip.so')); fp=ctypes.POINTER(ctypes.c_float); P=lambda a:a.ctypes.data_as(fp); f=ctypes.c_float; C.disk.argtypes=[fp,ctypes.c_int,ctypes.c_int]+[f]*7+[fp,ctypes.c_int,ctypes.c_int]
assert C.usize()==4*sum(k for _,k in F)
def signtex(num,w=1024,h=614):
    s=cairo.ImageSurface(cairo.FORMAT_ARGB32,w,h); c=cairo.Context(s); c.select_font_face('Special Elite'); c.set_source_rgb(1,1,1)
    def tx(t,x,y,fs,ctr=True): c.set_font_size(fs); e=c.text_extents(t); c.move_to(x-(e[2]/2 if ctr else 0),y); c.show_text(t)
    tx('HARROW LAKE',512,235,138); tx('PEOPLE',375,470,92); tx(num,735,500,230); s.flush(); return np.ascontiguousarray(np.frombuffer(s.get_data(),'u1').reshape(h,w,4)[...,3].astype('f4')/255)
TX5=signtex('5'); TX6=signtex('6'); rn=np.random.default_rng(8); FL=rn.random((1100,6)); gy,gx=np.mgrid[0:H_,0:W_].astype('f4'); VIG=np.clip(1.06-.60*(((gx-W_/2)/(W_*.80))**2+((gy-H_*.45)/(H_*.72))**2),.22,1)[...,None]
blur=lambda a,s:cv2.GaussianBlur(a,(0,0),s)
def raw(t):
    sc,u,ro,ta,fov,fd,U=shot(t); y=250+int(340*sm(Z.FLIP-.35,Z.FLIP+.12,t)); TX=TX6.copy(); TX[:y]=TX5[:y]; TX[max(0,y-14):y,640:830]*=.25; C.setup(P(u),P(TX),TX.shape[1],TX.shape[0]); o=np.zeros((RH,RW,4),'f4'); C.render(P(o),RW,RH,0); C.render(P(o),RW,RH,1); return o,ro,ta,fov,fd,U,sc
def post(t,o,ro,ta,fov,fd,U,sc):
    c=np.ascontiguousarray(o[...,:3]); z=np.ascontiguousarray(o[...,3]); ap={0:7,1:9,2:7,3:7,4:2.5}[int(U['sc'])]; rs=RW/648
    coc=np.clip((z-fd)/z*max(fd,.6)**-.8*ap-.7,0,5.5)*rs; far=(coc>.05).astype('f4')
    if far.max()>0:
        pm=np.minimum(c,14)*far[...,None]; out=c.copy(); pl=0
        for s in (1.4*rs,3.0*rs,5.4*rs): b=blur(pm,s)/(blur(far,s)[...,None]+1e-3); w=np.clip((coc-pl)/(s-pl),0,1)[...,None]; out=out*(1-w)+b*w; pl=s
        c=out
    near=np.clip((fd-z)/z*3.2-1.1,0,5)
    if near.max()>.2: a=blur(np.clip(near/2.5,0,1),3*rs)[...,None]; c=c*(1-a)+blur(c,3.4*rs)*a
    c=np.ascontiguousarray(cv2.resize(c,(W_,H_),interpolation=cv2.INTER_CUBIC)); np.maximum(c,0,out=c)
    Fw=ta-ro; Fw=Fw/np.linalg.norm(Fw); R=np.cross(Fw,[0,1,0]); R/=np.linalg.norm(R); Up=np.cross(R,Fw); k=math.tan(fov/2); lk=U['sc']==1; n={0:260,1:900,2:900,3:240,4:60}[int(U['sc'])]; q=FL[:n]; ps=q[:,3]
    if lk: sc_=t; B=A(4.4,3.4,8.); pos=np.stack([(q[:,0]*B[0]+sc_*(.30+.2*ps)-ro[0]*1.)%B[0]-B[0]/2+ro[0],(q[:,1]*B[1]-sc_*(.45+.35*q[:,4]))%B[1],(q[:,2]*B[2]+sc_*.1)%B[2]-5.4],1); sz=.0024;am=A(.16,.23,.34)
    else: B=A(2.4,2.4,3.2); pos=np.stack([(q[:,0]*B[0]+.03*np.sin(t*.7+ps*40)+t*.012)%B[0]-B[0]/2,(q[:,1]*B[1]-t*.012+.03*np.sin(t*.5+ps*70))%B[1],(q[:,2]*B[2]+t*.01)%B[2]-1.6+0],1); sz=.0008 if U['sc']!=2 else .0022; am=A(.05,.07,.10) if U['sc']!=2 else A(.05,.20,.18)
    L0=U['lp'][:3]; Lc=U['lc'][:3]; d=pos-ro; zz=d@Fw; X=(d@R)/(np.maximum(zz,.05)*k)*H_/2+W_/2; Y=H_/2-(d@Up)/(np.maximum(zz,.05)*k)*H_/2; ld=((pos-L0)**2).sum(1)+.03
    for j in np.nonzero((zz>.22)&(X>-60)&(X<W_+60)&(Y>-60)&(Y<H_+60))[0]:
        g=zz[j]; r=(sz+sz*q[j,5])/(g*k)*H_/2; bl=min(26,abs(g-fd)/g*max(fd,.6)**-.8*13); rr=math.sqrt(r*r+bl*bl)+.7; a=min(1,(r+.6)**2/rr**2)*math.exp(-g*.06); cc=a*np.minimum(Lc*(.30 if lk else .5)/ld[j],2.5)+a*am; C.disk(P(c),W_,H_,X[j],Y[j],rr,cc[0],cc[1],cc[2],g,P(z),RW,RH)
    for pos,sr in U['drops']:
        d=pos-ro; g=float(d@Fw)
        if g<.12: continue
        X=(d@R)/(g*k)*H_/2+W_/2; Y=H_/2-(d@Up)/(g*k)*H_/2
        if not(-40<X<W_+40 and -40<Y<H_+40): continue
        r=sr/(g*k)*H_/2; bl=min(18,abs(g-fd)/g*max(fd,.6)**-.8*9); rr=math.sqrt(r*r+bl*bl)+.8; a=min(1,(r+.8)**2/rr**2); C.disk(P(c),W_,H_,X,Y,rr,.16*a,.34*a,.34*a,g,P(z),RW,RH)
    s=cv2.resize(c,(W_//4,H_//4),interpolation=cv2.INTER_AREA); hi=np.minimum(np.maximum(s-(1.0 if lk else .60),0),8)*(.6 if lk else 1); g=blur(hi,3)*.40+blur(hi,11)*.30+blur(hi,34)*.30; stv=cv2.GaussianBlur(hi,(0,0),sigmaX=46,sigmaY=.9)*np.array([.6,.7,1.],'f4')*.07; c+=cv2.resize(g+stv+blur(hi,5)*np.array([.25,.03,.01],'f4'),(W_,H_),interpolation=cv2.INTER_LINEAR)
    c*=VIG*{0:2.6,1:2.3,2:2.2,3:2.6,4:2.6}[int(U['sc'])]*U['exp']; x=c; c=np.clip((x*(2.51*x+.03))/(x*(2.43*x+.59)+.14),0,1)**(1/2.2); c=np.maximum(c-.016,0)**1.09*1.03; lum=c.mean(2,keepdims=True); c=c+(1-lum)**2*np.array([-.008,.002,.018],'f4')+lum*(1-lum)*np.array([.04,.008,-.03],'f4'); c=lum+(c-lum)*1.08
    c+=cv2.resize(np.random.default_rng(int(t*FPS)).standard_normal((H_//2,W_//2)).astype('f4'),(W_,H_),interpolation=cv2.INTER_LINEAR)[...,None]*.015*(1-.5*lum)
    if U.get('lens'): c=lens(c,int(U['lens']),t)
    if Z.J+.66<t<99: c*=0
    c=(np.clip(c,0,1)*255+.5).astype('u1'); return c
def cracks():
    g=np.random.default_rng(5); out=[]
    for (cx,cy,rad,n) in ((700,1010,330,9),(590,880,540,11),(640,960,950,15)):
        s=cairo.ImageSurface(cairo.FORMAT_ARGB32,W_,H_); c=cairo.Context(s); c.set_source_rgb(1,1,1); rays=[]
        for i in range(n):
            a=i/n*2*math.pi+g.uniform(-.2,.2); L=rad*g.uniform(.55,1.1); p=[(cx,cy)]; m=7
            for q in range(1,m+1): a+=g.uniform(-.13,.13); p.append((p[-1][0]+math.cos(a)*L/m,p[-1][1]+math.sin(a)*L/m))
            rays.append(p)
            for q in range(m): c.set_line_width(3.6*(1-q/m)+.8); c.move_to(*p[q]); c.line_to(*p[q+1]); c.stroke()
        for q in (1,2,4):
            for i in range(n):
                if g.random()<.72: c.set_line_width(1.5); c.move_to(*rays[i][q]); c.line_to(*rays[(i+1)%n][q]); c.stroke()
        s.flush(); out.append(np.frombuffer(s.get_data(),'u1').reshape(H_,W_,4)[...,3].astype('f4')/255)
    return out
CK=cracks()
def lens(c,n,t):
    m=np.zeros((H_,W_),'f4')
    for a in CK[:min(n,3)]: m=np.maximum(m,a)
    lit=.35+.65*cv2.resize(blur(cv2.resize(c.mean(2),(54,96)),4),(W_,H_)); sh=np.roll(m,(3,2),(0,1)); return c*(1-.55*sh[...,None])+(m*lit*(.55 if n<4 else .36))[...,None]*np.array([.75,1.,1.],'f4')
def chunks():
    import re,itertools
    out=[]; MAN={'So if':['So if you find','wet footprints','next to your bed'],'Harro':['Harrow Lake froze','from the bottom up.','So they sent','one man down,','to find out why']}
    for e in Z.EV:
        if e['kind']!='say': continue
        parts=[]
        for ph in re.findall(r'[^.,?]+[.,?]*',e['text']):
            ph=ph.strip()
            if not ph: continue
            ws=ph.split(); n=max(1,math.ceil(len(ph)/23)); best=None
            for m in (n,n+1):
                for cut in itertools.combinations(range(1,len(ws)),min(m,len(ws))-1):
                    c=[0,*cut,len(ws)]; L=[' '.join(ws[i:j]) for i,j in zip(c,c[1:])]; s=max(map(len,L))+.35*(max(map(len,L))-min(map(len,L)))+(40 if max(map(len,L))>25 else 0)+6*(len(L)-n)+(18*sum(' ' not in x for x in L) if len(ws)>1 else 0)+(8 if any(x.split()[-1].lower() in ('the','a','of','to','her') for x in L[:-1]) else 0)
                    if best is None or s<best[0]: best=(s,L)
            parts+=best[1]
        parts=MAN.get(e['text'][:5],parts)
        cost=[len(x)+(5 if x[-1] in '.,?' else 1) for x in parts]; tot=sum(cost)-4; acc=0; t0=e['t']
        for i,x in enumerate(parts): acc+=cost[i]; t1=e['end']+.25 if i==len(parts)-1 else e['t']+(e['end']-e['t'])*min(1,acc/tot); out.append((t0,t1,x.rstrip('.,'))); t0=t1
    return out
CH=chunks(); cc_={}; KEY={'knock','knocks','knocked','knocking','captain','drip','footprints','size','turns','yours','inside'}
def capimg(tx):
    if tx not in cc_:
        s=cairo.ImageSurface(cairo.FORMAT_ARGB32,W_,220); c=cairo.Context(s); c.select_font_face('Special Elite'); fs=90; c.set_font_size(fs); w=c.text_extents(tx)[4]
        if w>900: c.set_font_size(fs*900/w); w=900
        x=(W_-w)/2; c.move_to(x,130); c.text_path(tx); c.set_source_rgba(0,0,0,.92); c.set_line_width(20); c.set_line_join(cairo.LINE_JOIN_ROUND); c.stroke(); s.flush(); a=np.frombuffer(s.get_data(),'u1').reshape(220,W_,4); a[:]=cv2.GaussianBlur(a,(0,0),3); s.mark_dirty()
        for w_ in tx.split(' '):
            c.move_to(x,130); c.set_source_rgb(*((.38,1.,.88) if w_.lower().strip('.,?!') in KEY else (.97,.95,.90))); c.show_text(w_+' '); x+=c.text_extents(w_+' ')[4]
        s.flush(); cc_[tx]=a.astype('f4').copy()
    return cc_[tx]
def caption(d,t):
    for t0,t1,tx in CH:
        if t0<=t<t1:
            q=1-.06*(1-sm(t0,t0+.09,t)); im=cv2.warpAffine(capimg(tx),np.float32([[q,0,W_/2*(1-q)],[0,q,110*(1-q)]]),(W_,220)); r=d[1330:1550]; r[:]=np.clip(r*(1-im[...,3:]/255)+im[...,2::-1],0,255).astype('u1')
    return d
if __name__=='__main__':
    m=sys.argv[1]
    if m=='still':
        for a in sys.argv[2:]: t0=time.time(); r=raw(float(a)); t1=time.time(); cv2.imwrite(f'st_{a}.jpg',post(float(a),*r)[...,::-1],[1,92]); print(a,round(t1-t0,1),flush=True)
    elif m=='prev':
        RW,RH=384,216; os.makedirs('pv',exist_ok=True)
        for i in range(int(sys.argv[2]),min(int(TOT*FPS),int(sys.argv[4]) if len(sys.argv)>4 else 10**9),int(sys.argv[3])): cv2.imwrite(f'pv/{i:04d}.jpg',cv2.resize(post(i/FPS,*raw(i/FPS)),(384,216),interpolation=3)[...,::-1])
    else:
        sys.path.insert(0,'..'); import tween
        def fix(t,o,m): sc,u,ro,ta,fov,fd,U=shot(t); y=250+int(340*sm(Z.FLIP-.35,Z.FLIP+.12,t)); TX=TX6.copy(); TX[:y]=TX5[:y]; TX[max(0,y-14):y,640:830]*=.25; C.setup(P(u),P(TX),TX.shape[1],TX.shape[0]); C.renderm(P(o),RW,RH,m.ctypes.data_as(ctypes.c_void_p)); return o,ro,ta,fov,fd,U,sc
        if len(sys.argv)>3: tween.run(lambda t:raw(t+100),lambda t,*r:post(t+100,*r),round(5.5*FPS),FPS,'frv',sys.argv[2],cuts=[3.1],fix=lambda t,o,m:fix(t+100,o,m)); sys.exit()
        tween.run(raw,post,int(TOT*FPS),FPS,'fr',sys.argv[2],cuts=[st[k] for k in order]+[Z.CUT_S,Z.CUT_U,Z.CUT_Y,Z.J],fix=fix)
