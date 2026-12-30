import numpy as np,cv2,ctypes,sys,math,os,time
import cairocffi as cairo
from direct import *
import corn
cv2.setNumThreads(1); W_,H_=1080,1920; RW,RH=684,1216
C=ctypes.CDLL(os.path.abspath('hank.so')); fp=ctypes.POINTER(ctypes.c_float); P=lambda a:a.ctypes.data_as(fp); f=ctypes.c_float; C.disk.argtypes=[fp,ctypes.c_int,ctypes.c_int]+[f]*7+[fp,ctypes.c_int,ctypes.c_int]
C.render.argtypes=[fp]+[ctypes.c_int]*3; C.corntex.argtypes=[fp,ctypes.c_int,ctypes.c_int]; C.setup.argtypes=[fp,fp,ctypes.c_int,ctypes.c_int]
assert C.usize()==4*sum(k for _,k in F)
def signtex(num,w=1024,h=614):
    s=cairo.ImageSurface(cairo.FORMAT_ARGB32,w,h); c=cairo.Context(s); c.select_font_face('Special Elite'); c.set_source_rgb(1,1,1)
    def tx(t,x,y,fs,ctr=True): c.set_font_size(fs); e=c.text_extents(t); c.move_to(x-(e[2]/2 if ctr else 0),y); c.show_text(t)
    tx('HARROW LAKE',512,235,138); tx('PEOPLE',375,470,92); tx(num,735,500,230); s.flush(); return np.ascontiguousarray(np.frombuffer(s.get_data(),'u1').reshape(h,w,4)[...,3].astype('f4')/255)
TX4=signtex('4'); TX5=signtex('5'); CN=corn.make(); C.corntex(P(CN),corn.W,corn.H); rn=np.random.default_rng(8); FL=rn.random((1400,6)); gy,gx=np.mgrid[0:H_,0:W_].astype('f4'); VIG=np.clip(1.06-.58*(((gx-W_/2)/(W_*.80))**2+((gy-H_*.45)/(H_*.72))**2),.22,1)[...,None]
blur=lambda a,s:cv2.GaussianBlur(a,(0,0),s)
_e=np.sqrt(((gx-W_/2)/(W_*.60))**2+((gy-H_*.47)/(H_*.60))**2)+.025*np.sin(np.arctan2(gy-H_*.47,gx-W_/2)*5+1)+.012*np.sin(np.arctan2(gy-H_*.47,gx-W_/2)*13); HOOD=np.clip((_e-.93)/.13,0,1)[...,None]; HOOD=HOOD*HOOD*(3-2*HOOD); _k=np.clip((_e-.93)/.35,0,1); HCOL=(np.array([.23,.016,.014],'f4')*((1-.75*_k)*(.75+.25*np.sin(gx*.9)*np.sin(gy*.9)))[...,None]*(.55+.45*np.clip(1.3-gy/H_*1.0,0,1))[...,None]).astype('f4')
def raw(t):
    sc,u,ro,ta,fov,fd,U=shot(t); y=250+int(340*sm(Z.FLIP-.35,Z.FLIP+.12,t)); TX=TX5.copy(); TX[:y]=TX4[:y]; TX[max(0,y-14):y,640:830]*=.25; C.setup(P(u),P(TX),TX.shape[1],TX.shape[0]); o=np.zeros((RH,RW,4),'f4'); C.render(P(o),RW,RH,0); C.render(P(o),RW,RH,1); return o,ro,ta,fov,fd,U,sc
def post(t,o,ro,ta,fov,fd,U,sc):
    c=np.ascontiguousarray(o[...,:3]); z=np.ascontiguousarray(o[...,3]); s_=int(U['sc']); ap=[7,7,7,7][s_]; rs=RW/648
    coc=np.clip((z-fd)/z*max(fd,.6)**-.8*ap-.7,0,5.5)*rs; far=(coc>.05).astype('f4')
    if far.max()>0:
        pm=np.minimum(c,14)*far[...,None]; out=c.copy(); pl=0
        for s in (1.4*rs,3.0*rs,5.4*rs): b=blur(pm,s)/(blur(far,s)[...,None]+1e-3); w=np.clip((coc-pl)/(s-pl),0,1)[...,None]; out=out*(1-w)+b*w; pl=s
        c=out
    near=np.clip((fd-z)/z*3.2-1.1,0,5)
    if near.max()>.2: a=blur(np.clip(near/2.5,0,1),3*rs)[...,None]; c=c*(1-a)+blur(c,3.4*rs)*a
    c=np.ascontiguousarray(cv2.resize(c,(W_,H_),interpolation=cv2.INTER_CUBIC)); np.maximum(c,0,out=c)
    Fw=ta-ro; Fw=Fw/np.linalg.norm(Fw); R=np.cross(Fw,[0,1,0]); R/=np.linalg.norm(R); Up=np.cross(R,Fw); k=math.tan(fov/2); lk=s_==1; q=FL[:[420,1400,260,200][s_]]; ps=q[:,3]
    if lk: B=A(5.,3.6,8.); pos=np.stack([(q[:,0]*B[0]-t*(1.5+.8*ps))%B[0]-B[0]/2,(q[:,1]*B[1]-t*(.75+.5*q[:,4]))%B[1],(q[:,2]*B[2]+t*.2)%B[2]-5.0],1); sz=.0030; am=A(.20,.27,.38)
    else: B=A(3.4,2.9,5.0); pos=np.stack([(q[:,0]*B[0]+.05*np.sin(t*.7+ps*40)+t*(.05+.06*ps))%B[0]-B[0]/2+(ro[0] if s_!=3 else 0)*.0+.4*(s_==0),(q[:,1]*B[1]-t*.02+.05*np.sin(t*.5+ps*70))%B[1],(q[:,2]*B[2]+t*.02)%B[2]-1.8],1); sz=.0015 if s_==0 else .0009; am=A(.55,.24,.07) if s_==0 else A(.05,.07,.10)
    L0=U['lp'][:3]; Lc=U['lc'][:3]; d=pos-ro; zz=d@Fw; X=(d@R)/(np.maximum(zz,.05)*k)*H_/2+W_/2; Y=H_/2-(d@Up)/(np.maximum(zz,.05)*k)*H_/2; ld=((pos-L0)**2).sum(1)+.03
    for j in np.nonzero((zz>(.35 if lk else .8))&(X>-60)&(X<W_+60)&(Y>-60)&(Y<H_+60))[0]:
        g=zz[j]; r=(sz+sz*q[j,5])/(g*k)*H_/2; bl=min(26,abs(g-fd)/g*max(fd,.6)**-.8*13); rr=math.sqrt(r*r+bl*bl)+.7; a=min(1,(r+.6)**2/rr**2)*math.exp(-g*.06); cc=a*np.minimum(Lc*(.30 if lk else .4)/ld[j],2.5)+a*am; C.disk(P(c),W_,H_,X[j],Y[j],rr,cc[0],cc[1],cc[2],g,P(z),RW,RH)
    s=cv2.resize(c,(W_//4,H_//4),interpolation=cv2.INTER_AREA); hi=np.minimum(np.maximum(s-(.62 if s_ else .72),0),6)*(1 if s_ else .30); g=blur(hi,3)*.40+blur(hi,11)*.30+blur(hi,34)*.30; stv=cv2.GaussianBlur(hi,(0,0),sigmaX=46,sigmaY=.9)*np.array([.9,.7,.6],'f4')*.05; c+=cv2.resize(g+stv+blur(hi,5)*np.array([.25,.03,.01],'f4'),(W_,H_),interpolation=cv2.INTER_LINEAR)
    c*=VIG*[1.62,2.3,2.2,2.4][s_]*U['exp']; x=c; c=np.clip((x*(2.51*x+.03))/(x*(2.43*x+.59)+.14),0,1)**(1/2.2); c=np.maximum(c-.016,0)**1.09*1.03; lum=c.mean(2,keepdims=True); c=c+(1-lum)**2*np.array([-.008,.002,.018],'f4')+lum*(1-lum)*np.array([.04,.008,-.03],'f4'); c=lum+(c-lum)*1.06
    if U.get('rim'): c=c*(1-HOOD)+HCOL**(1/2.2)*.62*HOOD
    c+=cv2.resize(np.random.default_rng(int(t*FPS)).standard_normal((H_//2,W_//2)).astype('f4'),(W_,H_),interpolation=cv2.INTER_LINEAR)[...,None]*.015*(1-.5*lum)
    if t>Z.J+.66: c*=0
    c=(np.clip(c,0,1)*255+.5).astype('u1'); return caption(c,t)
def chunks():
    import re,itertools
    out=[]; MAN={}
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
CH=chunks(); cc_={}; KEY={'jacket','hollow','hank','straw','post','wrong','never','empty','size','fits','you','bend'}
def capimg(tx):
    if tx not in cc_:
        s=cairo.ImageSurface(cairo.FORMAT_ARGB32,W_,220); c=cairo.Context(s); c.select_font_face('Special Elite'); fs=90; c.set_font_size(fs); w=c.text_extents(tx)[4]
        if w>900: c.set_font_size(fs*900/w); w=900
        x=(W_-w)/2; c.move_to(x,130); c.text_path(tx); c.set_source_rgba(0,0,0,.92); c.set_line_width(20); c.set_line_join(cairo.LINE_JOIN_ROUND); c.stroke(); s.flush(); a=np.frombuffer(s.get_data(),'u1').reshape(220,W_,4); a[:]=cv2.GaussianBlur(a,(0,0),3); s.mark_dirty()
        for w_ in tx.split(' '):
            c.move_to(x,130); c.set_source_rgb(*((1.,.60,.20) if w_.lower().strip('.,?!') in KEY else (.97,.95,.90))); c.show_text(w_+' '); x+=c.text_extents(w_+' ')[4]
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
        RW,RH=216,384; os.makedirs('pv',exist_ok=True)
        for i in range(int(sys.argv[2]),min(int(TOT*FPS),int(sys.argv[4]) if len(sys.argv)>4 else 10**9),int(sys.argv[3])): cv2.imwrite(f'pv/{i:04d}.jpg',cv2.resize(post(i/FPS,*raw(i/FPS)),(216,384),interpolation=3)[...,::-1])
    else:
        a,n=int(sys.argv[2]),int(sys.argv[3]); os.makedirs('fr',exist_ok=True)
        for i in sorted(range(int(TOT*FPS)),key=lambda i:(i%8!=0,i%4!=0,i))[a::n]:
            fn=f'fr/{i:04d}.jpg'
            if not os.path.exists(fn): cv2.imwrite(f't_{a}.jpg',post(i/FPS,*raw(i/FPS))[...,::-1],[1,97]); os.rename(f't_{a}.jpg',fn)
