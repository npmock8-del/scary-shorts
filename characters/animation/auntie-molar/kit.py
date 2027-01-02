from base import *
mat=lambda M:C.Matrix(M[0,0],M[1,0],M[0,1],M[1,1],M[0,2],M[1,2])
km=lambda M:math.sqrt(abs(np.linalg.det(M[:2,:2])))
def xy(M,x,y): v=M@np.array([x,y,1.]); return float(v[0]),float(v[1])
def blobl(r,col,p=2.2):
    y,x=np.mgrid[0:H,0:W].astype('f4'); q=np.clip(1-np.hypot(x-540,y-960)/r,0,1)**p; c=np.array(hx(col),'f4')[::-1]; return Spr(raw=np.dstack([q[...,None]*c,(q[...,None]>.003).astype('f4')]))
GLOW=blobl(520,'#a9c0ff'); DOT=blobl(60,'#ffffff',1.6); RED=blobl(520,'#ff3a40')
def glow(d,x,y,r,op,s=None): draw(d,s or GLOW,T(x,y)@Sc(r/(60 if s is DOT else 520))@T(-540,-960),op,True)
COLD=[(-9,-5,'#b4caf5',.85,7),(9,-6,'#93a8dc',.6,7)]
class Fig(L):
    """vector layer drawn fresh every frame, then edge-lit and laid on the picture"""
    def __init__(s,M): super().__init__(); s.M=M; s.c.set_matrix(mat(M)); s.st=[]
    def push(s,M): s.st.append(s.c.get_matrix()); s.c.transform(mat(M))
    def pop(s): s.c.set_matrix(s.st.pop())
    def lay(s,d,rims=COLD,k=None,op=1,gain=1.):
        s.s.flush(); a=np.frombuffer(s.s.get_data(),np.uint8).reshape(H,W,4); al=a[...,3]
        ys=np.flatnonzero(al.max(1)); xs=np.flatnonzero(al.max(0))
        if not len(ys): return
        y0,y1,x0,x1=ys[0],ys[-1]+1,xs[0],xs[-1]+1; a=a[y0:y1,x0:x1].copy(); k=k or km(s.M)
        if rims:
            f=2; A=a[...,3].astype('f4')/255; A=cv2.copyMakeBorder(A,40,40,40,40,cv2.BORDER_CONSTANT)
            # where the figure runs off the screen there must be no edge light
            if y1>=H: A[-40:]=A[-41]
            if x1>=W: A[:,-40:]=A[:,-41:-40]
            if x0<=0: A[:,:40]=A[:,40:41]
            if y0<=0: A[:40]=A[40]
            B=cv2.resize(A,None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA); th=cv2.GaussianBlur(cv2.resize(B,None,fx=.25,fy=.25,interpolation=cv2.INTER_AREA),(0,0),max(.8,20*k/8)); th=np.clip((cv2.resize(th,(B.shape[1],B.shape[0]))-.3)/.35,.22,1)
            add_=np.zeros(B.shape+(3,),'f4')
            for dx,dy,h,g,w in rims:
                sh=cv2.warpAffine(B,np.float32([[1,0,-dx*k/f],[0,1,-dy*k/f]]),(B.shape[1],B.shape[0])); r=np.clip(B-cv2.GaussianBlur(sh,(0,0),max(.6,w*k/f)),0,1)*B*th*g*gain; add_+=r[...,None]*np.array(hx(h)[::-1],'f4')
            add_=cv2.resize(add_,(A.shape[1],A.shape[0]),interpolation=cv2.INTER_LINEAR)*A[...,None]; add_=add_[40:-40,40:-40]*255
            a[...,:3]=np.minimum(a[...,:3]+add_,a[...,3:]).astype('u1')
        r=np.ascontiguousarray(d[y0:y1,x0:x1]); a=np.ascontiguousarray(a); px.over(r.ctypes.data,a.ctypes.data,r.shape[0]*r.shape[1],op); d[y0:y1,x0:x1]=r
sm_=lambda a,b,x:(lambda u:u*u*(3-2*u))(min(1,max(0,(x-a)/(b-a))))
def arm(l,S,T_,U,F,w0=78,w1=32,bend=1):
    """shoulder to wrist with a real elbow"""
    dx,dy=T_[0]-S[0],T_[1]-S[1]; D=max(60,min(U+F-2,math.hypot(dx,dy))); a=math.atan2(dy,dx); b=math.acos(max(-1,min(1,(U*U+D*D-F*F)/(2*U*D)))); E=(S[0]+U*math.cos(a+b*bend),S[1]+U*math.sin(a+b*bend))
    m=lambda p,q,u:(p[0]+(q[0]-p[0])*u,p[1]+(q[1]-p[1])*u)
    p=[S,m(S,E,.55),(E[0]+(m(S,T_,.5)[0]-E[0])*.1,E[1]+(m(S,T_,.5)[1]-E[1])*.1),m(E,T_,.5),T_]; l.limb(p,w0,w1,K)
    ang=math.degrees(math.atan2(T_[1]-E[1],T_[0]-E[0])); 
    for q in (0,1): v=m(E,T_,.62+.1*q); l.el(v[0],v[1],w1*.62,7,INK,1,ang+90)
    return ang
