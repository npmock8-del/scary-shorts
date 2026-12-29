# render every second frame for real; build the one between from motion, and render it for real too when the motion is not smooth
import numpy as np,cv2,os
D_=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); GX=None
def ton(a): c=a[...,:3]; return (c/(c+.35))**.6
def mid(a,b,tol):
    """picture halfway between a and b, and a mask of the pixels that must be drawn for real"""
    global GX
    h,w=a.shape[:2]
    if GX is None or GX[0].shape!=(h,w): g=np.mgrid[0:h,0:w].astype('f4'); GX=(g[0],g[1])
    ta,tb=ton(a),ton(b); F=D_.calc((ta.mean(2)*255).astype('u1'),(tb.mean(2)*255).astype('u1'),None); y,x=GX
    A=cv2.remap(a,x-F[...,0]/2,y-F[...,1]/2,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE); B=cv2.remap(b,x+F[...,0]/2,y+F[...,1]/2,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    e=cv2.blur(np.abs(ton(A)-ton(B)).max(2),(5,5)); dz=cv2.blur(np.abs(A[...,3]-B[...,3])/(np.minimum(A[...,3],B[...,3])+.1),(5,5))
    m=((e>tol)|((dz>.12)&(e>tol*.35))).astype('u1'); m=cv2.dilate(m,np.ones((9,9),'u1'))
    return np.ascontiguousarray((A+B)*.5),m
def run(raw,post,n,fps,out,lock,tol=.040,cuts=(),fix=None,skip=(),chunk=16):
    os.makedirs(out,exist_ok=True); path=lambda i:f'{out}/{i:04d}.jpg'; st=[0,0,0.]
    cut=lambda a,b: any(a<x*fps<=b for x in cuts)
    for c in range(0,n,chunk):
        idx=[i for i in range(c,min(n,c+chunk)) if not os.path.exists(path(i)) and not any(a<=i/fps<b-1/fps for a,b in skip)]
        if not idx: continue
        lk=f'{out}/.{lock}_{c}'
        try: os.close(os.open(lk,os.O_CREAT|os.O_EXCL))
        except FileExistsError: continue
        R={}
        def real(i):
            R[i]=raw(i/fps); st[0]+=1; return R[i]
        def get(i):
            if i in R: return R[i]
            for h,k in ((2,.8),(1,1.)):
                if (i%4==2 and h==2) or (i%2 and h==1):
                    if i-h>=0 and i+h<n and not cut(i-h,i+h):
                        o,m=mid(get(i-h)[0],get(i+h)[0],tol*k); fr=float(m.mean())
                        if fr<(.05 if h==2 else .55): R[i]=fix(i/fps,o,m); st[1]+=1; st[2]+=fr; return R[i]
            return real(i)
        for i in idx:
            r=get(i); cv2.imwrite(path(i)[:-4]+'_t.jpg',post(i/fps,*r)[...,::-1],[1,96]); os.rename(path(i)[:-4]+'_t.jpg',path(i))
            for k in [k for k in R if k<i-3]: del R[k]
        print(out,c,st[0],st[1],round(st[2]/max(1,st[1]),3),flush=True)
