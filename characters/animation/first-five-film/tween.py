# render every second frame for real; build the one between from motion, and render it for real too when the motion is not smooth
import numpy as np,cv2,os
D_=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); GX=None
def ton(a): c=a[...,:3]; return (c/(c+.35))**.6
def mid(a,b):
    global GX
    h,w=a.shape[:2]
    if GX is None or GX[0].shape!=(h,w): g=np.mgrid[0:h,0:w].astype('f4'); GX=(g[0],g[1])
    ta,tb=ton(a),ton(b); F=D_.calc((ta.mean(2)*255).astype('u1'),(tb.mean(2)*255).astype('u1'),None); y,x=GX
    A=cv2.remap(a,x-F[...,0]/2,y-F[...,1]/2,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE); B=cv2.remap(b,x+F[...,0]/2,y+F[...,1]/2,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    e=cv2.blur(np.abs(ton(A)-ton(B)).mean(2),(9,9)); bad=np.partition(e.ravel(),-e.size//400)[-e.size//400]
    return np.ascontiguousarray((A+B)*.5),float(bad)
def run(raw,post,n,fps,out,lock,tol=.075,cuts=(),save=None,chunk=12):
    os.makedirs(out,exist_ok=True); path=lambda i:f'{out}/{i:04d}.jpg'; st=[0,0]
    W,N=int(os.environ.get('W',0)),int(os.environ.get('N',1))
    for c in range(0,n,chunk):
        if (c//chunk)%N!=W: continue
        idx=[i for i in range(c,min(n,c+chunk)) if not os.path.exists(path(i))]
        if not idx: continue
        lk=f'{out}/.{lock}_{c}'
        try: os.close(os.open(lk,os.O_CREAT|os.O_EXCL))
        except FileExistsError: continue
        R={}
        def get(i):
            if i not in R: R[i]=raw(i/fps); st[0]+=1
            return R[i]
        for i in idx:
            r=None
            if i%2 and i+1<n and not any(i-1<x*fps<=i+1 for x in cuts):
                a,b=get(i-1),get(i+1); o,bad=mid(a[0],b[0])
                if bad<tol: m=save(i/fps); r=(o,)+tuple(m); st[1]+=1
            if r is None: r=get(i)
            cv2.imwrite(path(i)[:-4]+'_t.jpg',post(i/fps,*r)[...,::-1],[1,96]); os.rename(path(i)[:-4]+'_t.jpg',path(i))
            for k in [k for k in R if k<i-1]: del R[k]
        print(out,c,st,flush=True)
