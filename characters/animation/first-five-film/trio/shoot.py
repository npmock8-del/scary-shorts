import numpy as np,cv2,ctypes,sys,math,os,time,importlib
import cairocffi as cairo
from kit import *
cv2.setNumThreads(1); W_,H_,RW,RH=[int(x) for x in os.environ.get('RES','1920,1080,960,540').split(',')]; FPS=24
C=ctypes.CDLL(os.path.abspath('trio.so')); fp=ctypes.POINTER(ctypes.c_float); P=lambda a:a.ctypes.data_as(fp); f=ctypes.c_float; C.disk.argtypes=[fp,ctypes.c_int,ctypes.c_int]+[f]*7+[fp,ctypes.c_int,ctypes.c_int]
assert C.usize()==4*sum(k for _,k in F)
def signtex(num,w=1024,h=614):
    s=cairo.ImageSurface(cairo.FORMAT_ARGB32,w,h); c=cairo.Context(s); c.select_font_face('Special Elite'); c.set_source_rgb(1,1,1)
    def tx(t,x,y,fs): c.set_font_size(fs); e=c.text_extents(t); c.move_to(x-e[2]/2,y); c.show_text(t)
    tx('HARROW LAKE',512,235,138)
    if num: tx('PEOPLE',375,470,92); tx(num,735 if len(num)<2 else 760,500,230 if len(num)<2 else 170)
    s.flush(); return np.ascontiguousarray(np.frombuffer(s.get_data(),'u1').reshape(h,w,4)[...,3].astype('f4')/255)
TXS={}; rn=np.random.default_rng(8); FL=rn.random((1100,6)); gy,gx=np.mgrid[0:H_,0:W_].astype('f4'); VIG=np.clip(1.06-.60*(((gx-W_/2)/(W_*.80))**2+((gy-H_*.45)/(H_*.72))**2),.22,1)[...,None]
blur=lambda a,s:cv2.GaussianBlur(a,(0,0),s)
def tex(U):
    n=U.get('num','9')
    if isinstance(n,tuple): a,b,k=n; T=tex({'num':a}).copy(); y=250+int(340*k); T[:y]=tex({'num':b})[:y]; return T
    if n not in TXS: TXS[n]=signtex(n)
    return TXS[n]
def raw(sh,t):
    u,ro,ta,fov,fd,U=sh(t); TX=tex(U); C.setup(P(u),P(TX),TX.shape[1],TX.shape[0]); o=np.zeros((RH,RW,4),'f4'); C.render(P(o),RW,RH,0); C.render(P(o),RW,RH,1); return o,ro,ta,fov,fd,U
def post(t,o,ro,ta,fov,fd,U):
    c=np.ascontiguousarray(o[...,:3]); z=np.ascontiguousarray(o[...,3]); ap=U['ap']; rs=RW/648
    coc=np.clip((z-fd)/z*max(fd,.6)**-.8*ap-.7,0,5.5)*rs; far=(coc>.05).astype('f4')
    if far.max()>0:
        pm=np.minimum(c,14)*far[...,None]; out=c.copy(); pl=0
        for s in (1.4*rs,3.0*rs,5.4*rs): b=blur(pm,s)/(blur(far,s)[...,None]+1e-3); w=np.clip((coc-pl)/(s-pl),0,1)[...,None]; out=out*(1-w)+b*w; pl=s
        c=out
    near=np.clip((fd-z)/z*3.2*U.get('nb',1.)-1.1,0,5)
    if near.max()>.2: a=blur(np.clip(near/2.5,0,1),3*rs)[...,None]; c=c*(1-a)+blur(c,3.4*rs)*a
    c=np.ascontiguousarray(cv2.resize(c,(W_,H_),interpolation=cv2.INTER_CUBIC)); np.maximum(c,0,out=c)
    Fw=ta-ro; Fw=Fw/np.linalg.norm(Fw); R=np.cross(Fw,[0,1,0]); R/=np.linalg.norm(R); Up=np.cross(R,Fw); k=math.tan(fov/2); lk=U['snow']>0; n=int(1100*min(1,U['snow'])) if lk else 260; q=FL[:n]; ps=q[:,3]; sc_=U.get('st',t); wd=U.get('wind',1.)
    if lk: B=A(6.4,3.8,8.); pos=np.stack([(q[:,0]*B[0]+sc_*(.30+.2*ps)*wd-ro[0])%B[0]-B[0]/2+ro[0],(q[:,1]*B[1]-sc_*(.45+.35*q[:,4])-ro[1])%B[1]-B[1]/2+ro[1]+.4,ro[2]-.2-((q[:,2]*B[2]+sc_*.1+ro[2])%B[2])*np.sign(-Fw[2]+1e-6)],1); sz=.0024; am=A(.16,.23,.34)
    else: B=A(3.6,2.4,3.2); pos=np.stack([(q[:,0]*B[0]+.03*np.sin(t*.7+ps*40)+t*.012)%B[0]-B[0]/2+ro[0],(q[:,1]*B[1]-t*.012+.03*np.sin(t*.5+ps*70))%B[1]-B[1]/2+ro[1],ro[2]-((q[:,2]*B[2]+t*.01)%B[2])],1); sz=.0008; am=A(.05,.07,.10)
    L0=U['lp'][:3]; Lc=U['lc'][:3]; d=pos-ro; zz=d@Fw; X=(d@R)/(np.maximum(zz,.05)*k)*H_/2+W_/2; Y=H_/2-(d@Up)/(np.maximum(zz,.05)*k)*H_/2; ld=((pos-L0)**2).sum(1)+.03
    for j in np.nonzero((zz>(1.0 if lk else .35))&(X>-60)&(X<W_+60)&(Y>-60)&(Y<H_+60))[0]:
        g=zz[j]; r=(sz+sz*q[j,5])/(g*k)*H_/2; bl=min(11 if lk else 26,abs(g-fd)/g*max(fd,.6)**-.8*13); rr=math.sqrt(r*r+bl*bl)+.7; a=min(1,(r+.6)**2/rr**2)*math.exp(-g*.06); cc=a*np.minimum(Lc*(.30 if lk else .5)/ld[j],2.5)+a*am; C.disk(P(c),W_,H_,X[j],Y[j],rr,cc[0],cc[1],cc[2],g,P(z),RW,RH)
    s=cv2.resize(c,(W_//4,H_//4),interpolation=cv2.INTER_AREA); hi=np.minimum(np.maximum(s-(1.0 if lk else .60),0),8)*(.6 if lk else 1); g=blur(hi,3)*.40+blur(hi,11)*.30+blur(hi,34)*.30; stv=cv2.GaussianBlur(hi,(0,0),sigmaX=46,sigmaY=.9)*np.array([.6,.7,1.],'f4')*.07; c+=cv2.resize(g+stv+blur(hi,5)*np.array([.25,.03,.01],'f4'),(W_,H_),interpolation=cv2.INTER_LINEAR)
    c*=VIG*U['gain']*U['exp']; x=c; c=np.clip((x*(2.51*x+.03))/(x*(2.43*x+.59)+.14),0,1)**(1/2.2); c=np.maximum(c-.016,0)**1.09*1.03; lum=c.mean(2,keepdims=True); c=c+(1-lum)**2*np.array([-.008,.002,.018],'f4')+lum*(1-lum)*np.array([.04,.008,-.03],'f4'); c=lum+(c-lum)*1.08
    if lk: c=np.clip((c-.02)*1.05,0,1.2)**1.14
    c+=cv2.resize(np.random.default_rng(int(t*FPS)).standard_normal((H_//2,W_//2)).astype('f4'),(W_,H_),interpolation=cv2.INTER_LINEAR)[...,None]*.015*(1-.5*lum)
    if U.get('fx'): c=U['fx'](c,t)
    return (np.clip(c,0,1)*255+.5).astype('u1')
if __name__=='__main__':
    m=sys.argv[1]; mod=importlib.import_module(sys.argv[2])
    if m=='still':
        os.makedirs('st',exist_ok=True)
        for a in sys.argv[3:]:
            seg,ti=a.split(':'); t0=time.time(); r=raw(mod.SEG[seg][0],float(ti)); t1=time.time(); cv2.imwrite(f'st/{seg}_{ti}.jpg',post(float(ti),*r)[...,::-1],[1,92]); print(a,round(t1-t0,1),flush=True)
    elif m=='prev':
        fps,a,n=float(sys.argv[3]),int(sys.argv[4]),int(sys.argv[5])
        for seg in sys.argv[6:]:
            sh,D=mod.SEG[seg]; os.makedirs('pv/'+seg,exist_ok=True)
            for i in range(a,round(D*fps),n):
                if not os.path.exists(f'pv/{seg}/{i:04d}.jpg'): t=i/fps; cv2.imwrite(f'pv/{seg}/{i:04d}.jpg',post(t,*raw(sh,t))[...,::-1])
    else:
        sys.path.insert(0,'..'); import tween
        for seg in sys.argv[4:]:
            sh,D=mod.SEG[seg]
            def fix(t,o,m): u,ro,ta,fov,fd,U=sh(t); TX=tex(U); C.setup(P(u),P(TX),TX.shape[1],TX.shape[0]); C.renderm(P(o),RW,RH,m.ctypes.data_as(ctypes.c_void_p)); return o,ro,ta,fov,fd,U
            tween.run(lambda t:raw(sh,t),post,round(D*FPS),FPS,'fr/'+seg,sys.argv[3],cuts=mod.CUTS.get(seg,[]),fix=fix,skip=mod.SKIP.get(seg,[]))
