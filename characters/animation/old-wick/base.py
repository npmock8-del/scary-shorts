import sys,inspect,math,random,ctypes,numpy as np,cv2
sys.path.insert(0,'../../art-code')
from make2 import *
import make2
cv2.setNumThreads(1)
px=ctypes.CDLL('./px.so'); V_=ctypes.c_void_p;F=ctypes.c_float;I=ctypes.c_int
px.over.argtypes=[V_,V_,I,F]; px.add.argtypes=[V_,V_,I,F]; px.finish.argtypes=[V_,V_,I,ctypes.c_uint32,F]; px.dot.argtypes=[V_,I,I,F,F,F,F]
RIM=[(-10,-8,'#d6efff',.75,8),(10,-4,'#9cc9e6',.45,7)]
def bgr(b): return np.ascontiguousarray((np.clip(b,0,1)[...,::-1]*255).astype('u1'))
class Spr:
    def __init__(s,l=None,rims=RIM,tex=.09,seed=4,raw=None,bl=0):
        if raw is None:
            c,a=l.arr()
            if bl: c,a=blur(c,bl),blur(a,bl)
            if rims is not None:
                z=np.zeros((H,W,3),'f4'); c=np.clip(char(z,l,rims,tex,seed),0,1)
            raw=np.dstack([c[...,::-1],a])
        im=(np.clip(raw,0,1)*255).astype('u1'); ys,xs=np.where(im.max(2)>0)
        s.x,s.y=max(0,xs.min()-2),max(0,ys.min()-2); im=im[s.y:ys.max()+3,s.x:xs.max()+3]
        s.m=[np.ascontiguousarray(im)]
        for _ in range(2): s.m.append(np.ascontiguousarray(cv2.resize(s.m[-1],None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA)))
def T(x,y): return np.array([[1,0,x],[0,1,y],[0,0,1.]])
def Rz(d): a=math.radians(d); return np.array([[math.cos(a),-math.sin(a),0],[math.sin(a),math.cos(a),0],[0,0,1.]])
def Sc(x,y=None): return np.diag([x,x if y is None else y,1.])
def about(p,M): return T(*p)@M@T(-p[0],-p[1])
def draw(d,s,M,op=1,light=False,clip=None):
    k=math.sqrt(abs(np.linalg.det(M[:2,:2])))
    if op<=.004: return
    lv=0 if k>.6 else 1 if k>.3 else 2; im=s.m[lv]; q=s.m[0].shape[1]/im.shape[1]; q2=s.m[0].shape[0]/im.shape[0]
    A=M@T(s.x,s.y)@Sc(q,q2); h,w=im.shape[:2]
    P=(A@np.array([[0,w,w,0],[0,0,h,h],[1,1,1,1.]]))[:2]
    x0,y0=np.maximum(0,np.floor(P.min(1))-1).astype(int); x1=int(min(W,P[0].max()+2)); y1=int(min(H,P[1].max()+2))
    if clip: x0,y0,x1,y1=max(x0,clip[0]),max(y0,clip[1]),min(x1,clip[2]),min(y1,clip[3])
    if x1<=x0 or y1<=y0: return
    A=T(-x0,-y0)@A; o=np.ascontiguousarray(cv2.warpAffine(im,A[:2],(int(x1-x0),int(y1-y0)),flags=cv2.INTER_LINEAR)); r=np.ascontiguousarray(d[y0:y1,x0:x1]); n=r.shape[0]*r.shape[1]
    if light: o=np.ascontiguousarray(o[...,:3]); px.add(r.ctypes.data,o.ctypes.data,n*3,op)
    else: px.over(r.ctypes.data,o.ctypes.data,n,op)
    d[y0:y1,x0:x1]=r
def cam(bg,z,cx,cy):   # zoom keeping (cx,cy) fixed-ish inside frame
    M=np.array([[z,0,cx*(1-z)],[0,z,cy*(1-z)],[0,0,1.]]); return M
def warpbg(bg,M): return np.ascontiguousarray(cv2.warpAffine(bg,M[:2],(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE))
def light(shapes,bl): 
    l=L(); [l.el(*q) for q in shapes]; c,a=l.arr(); c=blur(c,bl) if bl else c; return Spr(raw=np.dstack([c[...,::-1],np.ones((H,W,1),'f4')*(c.max(2,keepdims=True)>.004)]))
