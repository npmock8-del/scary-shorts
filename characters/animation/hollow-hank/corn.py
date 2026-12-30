"""Paints one long strip of corn stalks (coverage + light) and its smaller copies, in Hank's picture style."""
import numpy as np,cairocffi as cairo,cv2,random,math
W,H=2048,1024
def make():
    random.seed(41); s=cairo.ImageSurface(cairo.FORMAT_ARGB32,W,H); c=cairo.Context(s)
    def limb(q,w0,w1,k):
        n=len(q)
        for i in range(n-1): c.set_line_width(w0+(w1-w0)*i/(n-1)); c.set_source_rgba(k,k,k,1); c.set_line_cap(cairo.LINE_CAP_ROUND); c.move_to(*q[i]); c.line_to(*q[i+1]); c.stroke()
    def bez(a,b,d,e,n=14): return [tuple((1-t)**3*a[j]+3*(1-t)**2*t*b[j]+3*(1-t)*t*t*d[j]+t**3*e[j] for j in(0,1)) for t in np.linspace(0,1,n)]
    def leaf(p,d,ln,up,wd,k):
        m=bez(p,(p[0]+d*ln*.18,p[1]-up*1.5),(p[0]+d*ln*.55,p[1]-up*2.0),(p[0]+d*ln,p[1]-up*random.uniform(-.5,1.5))); n=len(m); L=[];R=[]
        for i,(x,y) in enumerate(m):
            a=m[min(i+1,n-1)]; b=m[max(i-1,0)]; tx,ty=a[0]-b[0],a[1]-b[1]; g=math.hypot(tx,ty)+1e-6; w=wd*math.sin(math.pi*min(1,(i+.8)/n)**.62)*(1-.25*i/n); L.append((x-ty/g*w,y+tx/g*w)); R.append((x+ty/g*w,y-tx/g*w))
        for side,q in ((L,k*.72),(R,k)):
            c.move_to(*m[0]); [c.line_to(*v) for v in side]; [c.line_to(*v) for v in m[::-1]]; c.close_path(); c.set_source_rgba(q,q,q,1); c.fill()
        kk=min(1,k*1.4); c.set_source_rgba(kk,kk,kk,.8); c.move_to(*m[0]); [c.line_to(*v) for v in m]; c.stroke()
    st=[(i+random.uniform(-.3,.3))*W/34 for i in range(34)]; random.shuffle(st)
    for z,x0 in enumerate(st):
        base=.32+.45*z/34; h=H*random.uniform(.78,.95); seed=random.random()
        for off in (-W,0,W):
            r=random.getstate(); random.seed(seed); x=x0+off; lean=random.uniform(-40,40); q=bez((x,H+5),(x+lean*.1,H-h*.4),(x+lean*.5,H-h*.7),(x+lean,H-h),22); k=base*random.uniform(.8,1.15); limb(q,12,4,k*.8)
            for i in range(10):
                p=q[2+int(i*1.8)]; d=1 if (i+int(seed*10))%2 else -1; leaf(p,d,h*random.uniform(.12,.30),h*random.uniform(.05,.13),random.uniform(6.5,11),k*random.uniform(.7,1.3))
            if random.random()<.7: p=q[11]; c.save(); c.translate(p[0]+9,p[1]); c.rotate(.22); c.scale(11,38); c.arc(0,0,1,0,7); c.restore(); c.set_source_rgba(k*1.1,k*1.1,k*1.1,1); c.fill()
            t=q[-1]
            for i in range(7): a=random.uniform(-.9,.9); l=h*random.uniform(.06,.11); limb(bez(t,(t[0]+a*8,t[1]-l*.5),(t[0]+a*24,t[1]-l*.9),(t[0]+a*48,t[1]-l*.75),6),4,1.5,k*1.2)
            random.setstate(r)
    s.flush(); a=np.frombuffer(s.get_data(),'u1').reshape(H,W,4).astype('f4')/255; A=a[...,3]; Q=a[...,0]; out=[np.stack([A,Q],-1)]
    for k in (2,4,8,16): e=cv2.copyMakeBorder(out[0],0,0,64,64,cv2.BORDER_WRAP); out.append(cv2.blur(e,(k,k))[:,64:-64])
    return np.ascontiguousarray(np.stack(out).astype('f4'))
if __name__=='__main__': m=make(); cv2.imwrite('corn.png',(m[0,...,1]*m[0,...,0]*255).astype('u1'))
