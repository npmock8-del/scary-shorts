import cairocffi as C, numpy as np, cv2, math, random
W,H=1080,1920
def hx(h): return tuple(int(h[i:i+2],16)/255 for i in (1,3,5))
class L:
    def __init__(s):
        s.s=C.ImageSurface(C.FORMAT_ARGB32,W,H); s.c=C.Context(s.s); s.c.set_line_cap(C.LINE_CAP_ROUND); s.c.set_line_join(C.LINE_JOIN_ROUND)
    def arr(s):
        s.s.flush(); a=np.frombuffer(s.s.get_data(),np.uint8).reshape(H,W,4).astype(np.float32)/255
        return a[...,2::-1].copy(),a[...,3:].copy()
    def col(s,h,a=1): s.c.set_source_rgba(*hx(h),a)
    def spl(s,p,closed=True):
        c=s.c;n=len(p)
        g=(lambda i:p[i%n]) if closed else (lambda i:p[max(0,min(n-1,i))])
        c.move_to(*p[0])
        for i in range(n if closed else n-1):
            a,b,d,e=g(i-1),g(i),g(i+1),g(i+2)
            c.curve_to(b[0]+(d[0]-a[0])/6,b[1]+(d[1]-a[1])/6,d[0]-(e[0]-b[0])/6,d[1]-(e[1]-b[1])/6,*d)
        if closed:c.close_path()
    def blob(s,p,h,a=1): s.spl(p); s.col(h,a); s.c.fill()
    def poly(s,p,h,a=1):
        s.c.move_to(*p[0]); [s.c.line_to(*q) for q in p[1:]]; s.c.close_path(); s.col(h,a); s.c.fill()
    def rect(s,x,y,w,h,k,a=1): s.c.rectangle(x,y,w,h); s.col(k,a); s.c.fill()
    def line(s,p,w,h,a=1): s.spl(p,False); s.col(h,a); s.c.set_line_width(w); s.c.stroke()
    def el(s,x,y,rx,ry,h,a=1,rot=0):
        c=s.c;c.save();c.translate(x,y);c.rotate(math.radians(rot));c.scale(rx,ry);c.arc(0,0,1,0,7);c.restore();s.col(h,a);c.fill()
    def limb(s,p,w0,w1,h):
        P=samp(p); n=len(P)
        for i in range(n-1):
            w=w0+(w1-w0)*i/n; s.c.move_to(*P[i]); s.c.line_to(*P[i+1]); s.c.set_line_width(w); s.col(h); s.c.stroke()
    def finger(s,p,w,h):
        s.limb(p,w,w*.45,h)
        for q in p[1:-1]: s.el(q[0],q[1],w*.56,w*.56,h)
def samp(p,k=24):
    o=[];n=len(p);g=lambda i:np.array(p[max(0,min(n-1,i))],float)
    for i in range(n-1):
        a,b,c,d=g(i-1),g(i),g(i+1),g(i+2)
        for j in range(k):
            t=j/k;o.append(tuple(.5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3)))
    o.append(tuple(p[-1]));return o
def blur(a,r):
    f=4 if r>8 else 1
    s=cv2.resize(a,(W//f,H//f),interpolation=cv2.INTER_AREA) if f>1 else a
    s=cv2.GaussianBlur(s,(0,0),r/f); s=cv2.resize(s,(W,H)) if f>1 else s
    return s if s.ndim==3 else s[...,None]
def over(b,l,bl=0,op=1):
    c,a=l.arr()
    if bl:c,a=blur(c,bl),blur(a,bl)
    return b*(1-a*op)+c*op
def add(b,l,bl=0,k=1):
    c,_=l.arr(); c=blur(c,bl) if bl else c
    return 1-(1-b)*(1-np.clip(c*k,0,1))
def grad(st):
    ys=np.linspace(0,1,H);pos=[p for p,_ in st];cs=np.array([hx(c) for _,c in st])
    g=np.stack([np.interp(ys,pos,cs[:,i]) for i in range(3)],1)
    return np.repeat(g[:,None],W,1).astype(np.float32)
def noise(seed,sx,sy):
    r=np.random.default_rng(seed).random((max(2,H//sy),max(2,W//sx))).astype(np.float32)
    return cv2.resize(r,(W,H),interpolation=cv2.INTER_CUBIC)[...,None]
def fog(b,h,seed,k,y0,y1):
    n=(noise(seed,300,110)*.6+noise(seed+1,130,50)*.4)
    y=np.arange(H)[:,None,None]; m=np.clip((y-y0)/(y1-y0),0,1)
    return b+(np.array(hx(h),np.float32)-b)*np.clip(n*m*k,0,1)
def char(b,l,rims,tex=.05,seed=1):
    c,a=l.arr()
    c=c+a*tex*np.clip(noise(seed,14,90)-.45,0,1)*np.array([.8,.9,1.1],np.float32)
    A=a[...,0]
    thick=np.clip((blur(A,20)[...,0]-.3)/.35,.22,1)
    for dx,dy,h,k,w in rims:
        M=np.float32([[1,0,-dx],[0,1,-dy]])
        sh=cv2.warpAffine(A,M,(W,H)); r=np.clip(A-blur(sh,w)[...,0],0,1)*A*thick
        c=c+(r*k)[...,None]*np.array(hx(h),np.float32)
    return b*(1-a)+np.clip(c,0,1)
def fin(b,name,vig=.6,seed=5):
    y,x=np.mgrid[0:H,0:W].astype(np.float32); d=((x/W-.5)/.72)**2+((y/H-.5)/.68)**2
    b=b*(1-vig*np.clip(d,0,1)**1.3)[...,None]
    b=b+np.random.default_rng(seed).normal(0,.014,(H,W,1)).astype(np.float32)
    cv2.imwrite(name,(np.clip(b,0,1)[...,::-1]*255).astype(np.uint8))
