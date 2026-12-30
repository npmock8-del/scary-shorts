// Hollow Hank: the scarecrow, the red jacket and his field. Shared bits (normals, shadow, render loop) come from part_*.h
#include "lib.h"
#include "fastm.h"
#include "u.h"
static U_ U; static const float*TX; static int TW,TH; static const float*CT; static int CW,CH;
static float cy_,sy_,jc,js;static V Hx,Hy,Hz,Tx_,Ty_,Tz_,L[3],Lc[3],HC;
enum{GROUND=1,WOOD,SIGN,SNOWM,COAT,TROUS,BOOT,SACK,SOCKET,EYE,STITCH,SEAM,ROPE,STRAW,HATM,BAND,BUTTON,TWIG,JACK,JRIB,JIN,CORD,CROW,CBEAK,CEYE,WALLP,FLOOR,CEIL,TRIM,HOOKM,DOORM,RAIL,MOUTHM};
#define PUT(e,m) do{float q_=(e);if(q_<d){d=q_;*mat=m;}}while(0)
INL V toL(V p){p=sub(p,U.root);return v(p.x*cy_-p.z*sy_,p.y,p.x*sy_+p.z*cy_);}
INL V dL(V p){return v(p.x*cy_-p.z*sy_,p.y,p.x*sy_+p.z*cy_);}
INL V toT(V p){p=sub(p,U.hip);return v(dot(p,Tx_),dot(p,Ty_),dot(p,Tz_));}
INL V toH(V p){p=sub(p,HC);return v(dot(p,Hx),dot(p,Hy),dot(p,Hz));}
INL V toJ(V p){p=sub(p,U.jp);return v(p.x*jc-p.z*js,p.y,p.x*js+p.z*jc);}
// a bunch of straw stalks coming out of point o along D
static float tuft(V p,V o,V D,float spr,float ln,int n,int seed){float b=len(sub(p,o));if(b>ln*1.5f+.06f)return b-ln*1.35f;float d=1e9;V X=nrm(cross(D,v(.31f,.2f,.93f))),Y=cross(D,X);
 for(int i=0;i<n;i++){float a=hash(i,seed,1)*6.2832f,r=spr*(.25f+.75f*hash(i,seed,2)),l=ln*(.55f+.6f*hash(i,seed,3));V dir=nrm(add(D,add(mul(X,cosf(a)*r),mul(Y,sinf(a)*r))));V s=add(o,mul(add(mul(X,cosf(a)),mul(Y,sinf(a))),.030f*hash(i,seed,4)));V m=add(s,mul(dir,l*.55f)),e=add(m,add(mul(dir,l*.45f),v(0,-.05f*l*(1+2*hash(i,seed,5)),0)));d=mn(d,mn(cone(p,s,m,.0036f,.0030f),cone(p,m,e,.0030f,.0012f)));}return d*.9f;}
// long branch fingers. D along the arm, g = how closed
static float twigs(V p,V w,V D,float g,float s,V fw){float b=len(sub(p,w));if(b>.36f)return b-.31f;V dn=nrm(sub(v(0,-1,0),mul(D,-D.y)));V S=mul(nrm(sub(fw,mul(D,dot(fw,D)))),1);float d=cone(p,w,add(w,mul(D,.055f)),.020f,.024f);
 for(int i=0;i<5;i++){int th=i==4;float a=th?.95f:(i-1.5f)*.30f*(1-.5f*g);float l1=th?.075f:.115f-.008f*fabsf(i-1.5f),l2=th?.07f:.115f-.010f*fabsf(i-1.5f);V o=add(w,add(mul(D,th?.02f:.05f),mul(S,th?.022f:(i-1.5f)*.0125f)));
  V d1=nrm(add(add(mul(D,cosf(a)),mul(S,sinf(a))),mul(dn,.18f+.5f*g+.10f*hash(i,3,3))));V k=add(o,mul(d1,l1));V d2=nrm(add(mul(d1,1-.75f*g),mul(dn,.38f+1.2f*g+.18f*hash(i,5,3))));if(g>.5f)d2=nrm(add(d2,mul(D,-(g-.5f)*1.3f)));V e=add(k,mul(d2,l2));V m=add(mul(add(k,e),.5f),mul(S,.006f*(hash(i,6,6)-.5f)*2));
  d=smin(d,cone(p,o,k,.0095f,.0072f),.010f);d=smin(d,len(sub(p,k))-.0112f,.006f);d=mn(d,mn(cone(p,k,m,.0072f,.0056f),cone(p,m,e,.0056f,.0016f)));d=smin(d,len(sub(p,m))-.0074f,.004f);d=mn(d,cone(p,m,add(m,mul(add(S,dn),.022f)),.0030f,.0010f));}
 return (d+.0014f*sinf(p.x*190+p.y*230)*sinf(p.z*210))*.85f;}
INL float mouthy(float x){return -.074f+5.0f*x*x;}
INL float mopen(float x){return (.0050f+.034f*U.mouth)*ss(.092f,.045f,fabsf(x));}
static float headD(V q,int*mat){float d=1e9;*mat=SACK;float R=len(sub(q,v(0,.16f,0)));if(R>.60f)return R-.50f;
 float an=atan2f(q.x,q.z);
 float e=smin(ell(q,v(0,.030f,0),v(.128f,.150f,.128f)),ell(q,v(0,-.085f,.004f),v(.094f,.098f,.094f)),.07f);e+=.0035f*sinf(an*9+q.y*16)*ss(-.02f,-.15f,q.y)+.0022f*sinf(q.y*55+3*sinf(an*3));
 V m=v(fabsf(q.x),q.y,q.z);
 float so=ell(m,v(.050f,.030f,.130f),v(.038f,.037f,.052f));e=smax(e,-so,.008f);
 float my=q.y-mouthy(q.x);float mo=mx(fabsf(my)-mopen(q.x),fabsf(q.x)-.090f);if(q.z>0)e=smax(e,-mx(mo,.050f-q.z),.004f);PUT(e*.75f,SACK);
 if(!U.wear||1)PUT(len(sub(m,v(.050f,.030f,.092f)))-.0098f,EYE);
 if(q.z>.03f){float g=q.x/.0165f;float id=cl(floorf(g+.5f),-5,5);for(int k=-1;k<=0;k++){float i=cl(id+k+(g>id?1:0),-5,5);float x=i*.0165f,y=mouthy(x),z=sqrtf(mx(.0001f,1-x*x/.0132f))*.098f+.008f;float l=.016f+.034f*U.mouth*ss(.092f,.045f,fabsf(x))+.005f*hash((int)i+9,1,1);PUT(cone(q,v(x-.003f,y+l,z),v(x+.003f,y-l,z-.002f),.0024f,.0020f)*.8f,STITCH);}
  {float y=(q.y-.105f)/.020f;float id2=cl(floorf(y+.5f),-3,1);float yy=.105f+id2*.020f;float zs=.128f*sqrtf(mx(.02f,1-(yy-.03f)*(yy-.03f)/.0225f))+.001f;PUT(cone(q,v(-.013f,yy+.002f,zs),v(.013f,yy-.002f,zs),.0021f,.0021f)*.8f,STITCH);}
  PUT(cone(m,v(.024f,.074f,.122f),v(.074f,.094f,.089f),.0030f,.0020f)*.8f,STITCH);}
 PUT(smax(fabsf(sqrtf(q.x*q.x+q.z*q.z)-.066f)-.015f,fabsf(q.y+.168f)-.015f,.012f)+.0025f*sinf(an*22+q.y*160),ROPE);
 if(U.wear<.5f){for(int i=0;i<9;i++){float a=(i-4)*.36f;V o=v(sinf(a)*.055f,-.175f,cosf(a)*.055f);PUT(tuft(q,o,nrm(v(sinf(a),-1.0f,cosf(a)*.9f)),.55f,.15f,4,i+3),STRAW);}
  // hat: crooked cone, wavy brim
  V h=sub(q,v(0,.112f,-.006f));float hr=sqrtf(h.x*h.x+h.z*h.z*1.12f);float wv=.018f*sinf(an*2+.6f)+.010f*sinf(an*5+1)-.10f*mx(0,hr-.15f)*(1+.6f*sinf(an*2+2));float br=smax(fabsf(h.y-wv-.004f)-.0062f,hr-.262f-.012f*sinf(an*7)-.010f*sinf(an*13+2),.006f);PUT(br*.62f,HATM);
  float bx=U.hat;V c0=v(0,.0f,0),c1=v(-.012f,.17f,-.010f),c2=v(-.022f+.35f*bx,.335f,-.028f),c3=v(.050f+1.0f*bx,.455f,-.034f);float cr=smin(cone(h,c0,c1,.142f,.092f),cone(h,c1,c2,.092f,.038f),.05f);cr=smin(cr,cone(h,c2,c3,.036f,.003f),.03f);cr+=.007f*ss(.10f,.22f,h.y)*ss(.40f,.28f,h.y)*sinf(h.y*58+1.5f*sinf(an));cr+=(.004f*sinf(h.y*42+2*sinf(an*2))+.003f*sinf(an*8+h.y*20))*ss(.42f,.30f,h.y);cr=smax(cr,.0f-h.y,.01f);PUT(cr*.75f,HATM);PUT(smax(fabsf(cr-.004f)-.006f,fabsf(h.y-.032f-.012f*sinf(an))-.017f,.004f)*.75f,BAND);
  PUT(tuft(q,v(.205f,.112f,.07f),nrm(v(.8f,-.35f,.35f)),.5f,.13f,8,40),STRAW);}
 else{// his hood is your hood
  float ho=ell(q,v(0,.030f,-.028f),v(.170f,.205f,.180f))+.004f*sinf(q.y*30+2*sinf(an*3));ho=smax(ho,-(ho+.020f),.006f);float opn=ell(q,v(0,.000f,.170f),v(.122f,.165f,.150f));ho=smax(ho,-opn,.014f);ho=smax(ho,-.20f-q.y,.01f);PUT(ho*.75f,JACK);for(int s=-1;s<=1;s+=2)PUT(cone(q,v(s*.05f,-.165f,.125f),v(s*.055f,-.36f,.135f),.0050f,.0050f),CORD);
  for(int i=0;i<5;i++){float a=(i-2)*.6f;PUT(tuft(q,v(sinf(a)*.08f,-.15f,cosf(a)*.08f),nrm(v(sinf(a),-.7f,cosf(a))),.6f,.10f,4,i+3),STRAW);}}
 return d;}
static float hank(V w,int*mat){V p=toL(w);float d=1e9;*mat=COAT;V S0=add(U.hip,mul(Ty_,.43f));
 float bb=cone(p,v((U.ar.x+U.al.x)*.5f,mn(U.ar.y,U.al.y)+.1f,(U.ar.z+U.al.z)*.5f),add(U.hip,mul(Ty_,.3f)),.40f,.32f);bb=mn(bb,mn(cone(p,U.kr,U.ar,.20f,.26f),cone(p,U.kl,U.al,.20f,.26f)));bb=mn(bb,mn(cone(p,S0,U.wr,.30f,.40f),cone(p,S0,U.wl,.30f,.40f)));bb=mn(bb,len(sub(p,add(HC,mul(Hy,.16f))))-.52f);if(bb>.12f)return bb+.02f;
 {int m;float e=headD(toH(p),&m);if(e<d){d=e;*mat=m;}}
 V t=toT(p);int wr=U.wear>.5f;V z=v(t.x,t.y,t.z*1.28f);float an=atan2f(t.x,t.z);
 float body=cone(p,U.hip,S0,.34f,.34f);
 if(body<.30f||p.y<U.hip.y+.1f){
  float fo=.0060f*sinf(an*9+t.y*5)+.0045f*sinf(t.y*27+2.5f*sinf(an*2));
  float e=smin(cone(z,v(0,-.02f,0),v(0,.36f,0),.158f,.150f),cone(z,v(-.115f,.430f,0),v(.115f,.430f,0),.078f,.078f),.10f)+fo;
  float hemy=wr?U.hip.y-.10f:.50f;V a=U.hip,b=v(U.hip.x+U.sk.x,hemy,U.hip.z+U.sk.z);V pz=v(p.x,p.y,a.z+(p.z-a.z)*1.12f),bz=v(b.x,b.y,a.z+(b.z-a.z)*1.12f);float hh=cl((a.y-p.y)/(a.y-b.y+1e-4f),0,1);
  float sk=cone(pz,a,bz,.160f,wr?.172f:.235f)+(.014f*hh)*sinf(an*8+1.3f*sinf(p.y*9))+.006f*sinf(an*17+p.y*8)*hh;
  if(!wr){V hr=add(U.hip,v(.085f,-.03f,0)),hl=add(U.hip,v(-.085f,-.03f,0));sk=smin(sk,mn(cone(p,hr,U.kr,.10f,.105f),cone(p,hl,U.kl,.10f,.105f)),.07f);}
  float g=(an+3.1416f)*13/6.2832f;int gi=(int)floorf(g);float tr=1-fabsf(2*(g-gi)-1);float cut=wr?hemy-p.y:(hemy+.10f-(.05f+.15f*hash(gi%13,4,4))*tr)-p.y;
  sk=smax(sk,-(sk+.016f),.002f);sk=mx(sk,cut*.62f);if(!wr)sk=smax(sk,-(mx(fabsf(p.x-b.x)-.10f*mx(0,.84f-p.y),-(p.z-b.z*.5f))),.010f);
  e=smin(e,mx(sk,p.y-U.hip.y-(wr?.16f:.05f)),.05f);PUT(e*(wr?.5f:.60f),wr?JACK:COAT);
  if(!wr){for(int i=0;i<4;i++)PUT(ell(t,v(.004f,.34f-.115f*i,.122f+.004f*(i==0)),v(.0150f,.0150f,.012f)),BUTTON);
   float br=e;PUT((smax(fabsf(br-.004f)-.010f,fabsf(t.y+.030f-.012f*sinf(an))-.011f,.008f)+.002f*sinf(an*60+t.y*260))*.7f,ROPE);PUT(tuft(t,v(.03f,-.04f,.140f),nrm(v(.05f,-1,.45f)),.55f,.17f,12,60),STRAW);}
  else{PUT((smax(fabsf(sk-.002f)-.010f,fabsf(p.y-hemy-.028f)-.028f,.006f)+.0007f*sinf(an*70))*.45f,JRIB);}}
 for(int i=0;i<2;i++){float s=i?-1.f:1.f;V S=add(U.hip,add(mul(Tx_,s*.150f),mul(Ty_,.425f))),E=i?U.el:U.er,W=i?U.wl:U.wr;float g=i?U.gl:U.gr;float al=mn(cone(p,S,E,.30f,.30f),cone(p,E,W,.30f,.30f));
  if(al>.10f){PUT(al+.0f,COAT);}else{V D=nrm(sub(W,S));float Ln=len(sub(W,S));V D2=nrm(sub(W,E));V r=sub(p,S);float u=dot(r,D);
   float k=smin(cone(p,S,E,.074f,.068f),cone(p,E,W,.068f,wr?.050f:.074f),.02f)+.012f*(noise(v(u*17,p.y*8,p.z*8+i))-.5f)+.0022f*sinf(u*48+3*sinf(p.y*20)+4*noise(v(u*6,1,i)));k=smax(k,dot(sub(p,W),D2)-.0f,.008f);PUT(k*.75f,wr?JACK:COAT);
   if(!wr){V dn=nrm(sub(v(0,-1,0),mul(D,-D.y))),N=cross(D,dn);float yy=dot(r,dn),zz=dot(r,N);float ph=U.time*2.1f+i*2;zz-=.030f*sinf(u*13+ph)*ss(.05f,.30f,yy)+.018f*sinf(yy*20-ph*1.3f)*ss(.05f,.25f,yy);float gg=u/.092f;int gi=(int)floorf(gg);float tr=1-fabsf(2*(gg-gi)-1);float dep=.075f+(.07f+.15f*hash(gi,i,4))*tr;float sh=mx(fabsf(zz)-.0065f,mx(yy-dep,mx(-yy,mx(.05f-u,u-Ln+.005f))));PUT(sh*.42f,COAT);
    PUT((smax(fabsf(len(sub(sub(p,W),mul(D2,dot(sub(p,W),D2))))-.070f)-.012f,fabsf(dot(sub(p,W),D2)+.030f)-.012f,.006f)),ROPE);}
   else PUT(smax(len(sub(sub(p,W),mul(D2,dot(sub(p,W),D2))))-.052f,fabsf(dot(sub(p,W),D2)+.012f)-.028f,.008f)+.0016f*sinf(atan2f(p.y-W.y,p.z-W.z)*26),JRIB);
   PUT(tuft(p,sub(W,mul(D2,.02f)),D2,.85f,.15f,14,20+i),STRAW);PUT(twigs(p,W,D2,g,s,v(0,.0f,1)),TWIG);}
  V hj=add(U.hip,v(s*.085f,-.03f,0)),K=i?U.kl:U.kr,A=i?U.al:U.ar;float pt=i?U.pl:U.pr;float lg=mn(cone(p,hj,K,.10f,.09f),cone(p,K,A,.09f,.17f));if(lg>.12f){PUT(lg-.03f,TROUS);continue;}
  float k=smin(cone(p,hj,K,.074f,.056f),cone(p,K,A,.054f,.050f),.02f)+.016f*(noise(v(p.x*10,p.y*15,p.z*10+i))-.5f)+.0018f*sinf(p.z*40+p.y*36);k=mn(k,1e3f);PUT(k*.75f,TROUS);{float kn=len(sub(p,K));PUT(kn-.060f,TROUS);}
  V b=sub(p,A);if(dot(b,b)>.09f){PUT(len(b)-.225f,BOOT);continue;}float c=cosf(pt),sn=sinf(pt);b=v(b.x,b.y*c-b.z*sn,b.y*sn+b.z*c);
  float bo=smin(cone(b,v(0,.085f,-.008f),v(0,-.03f,0),.062f,.056f),ell(b,v(0,-.045f,.065f),v(.052f,.045f,.115f)),.03f);bo=smax(bo,-.082f-b.y,.008f);bo=smax(bo,b.y-.10f,.008f);PUT(bo*.9f,BOOT);PUT(smax(ell(b,v(0,-.078f,.045f),v(.062f,.040f,.135f)),fabsf(b.y+.080f)-.012f,.006f),WOOD);PUT(tuft(b,v(0,.09f,0),v(0,1,0),.8f,.09f,7,70+i),STRAW);}
 return d*.93f;}
// your jacket. f = how full it is
static float jacket(V w,int*mat){V p=toJ(w);float d=1e9;*mat=JACK;float bb=mn(cone(p,v(0,.12f,0),v(0,-.55f,0),.30f,.34f),mn(mn(cone(p,v(.15f,-.03f,0),U.jer,.2f,.2f),cone(p,U.jer,U.jwr,.2f,.3f)),mn(cone(p,v(-.15f,-.03f,0),U.jel,.2f,.2f),cone(p,U.jel,U.jwl,.2f,.3f))));if(bb>.12f)return bb+.02f;
 float f=U.jfill;float fz=mixf(2.7f,1.22f,f);V z=v(p.x,p.y,p.z*fz);float an=atan2f(p.x,z.z);float fo=.022f*(noise(v(p.x*7,p.y*9,3))-.5f)+(.010f-.004f*f)*sinf(p.x*31+1.5f*sinf(p.y*7))*ss(-.05f,-.3f,p.y);
 float e=smin(cone(z,v(0,-.10f,0),v(0,-.50f,0),.150f+.012f*f,.168f+.016f*f),cone(z,v(-.115f,-.035f,0),v(.115f,-.035f,0),.062f+.012f*f,.062f+.012f*f),.08f)+fo;e=smax(e,-.60f-p.y,.012f);PUT(e*(f>.5f?.68f:.40f),JACK);
 PUT((smax(fabsf(e)-.008f,fabsf(p.y+.585f)-.026f,.006f)+.0009f*sinf(an*46))*.45f,JRIB);
 {float pk=box(v(p.x,p.y+.40f,z.z-.165f),v(.105f-.25f*mx(0,p.y+.40f),.075f,.030f))-.012f;PUT(smax(pk,e-.012f,.006f)*.40f,JACK);}
 for(int i=0;i<2;i++){float s=i?-1.f:1.f;V S=v(s*.150f,-.040f,0),E=i?U.jel:U.jer,W=i?U.jwl:U.jwr;V D=nrm(sub(W,E));float r0=.050f+.022f*f;V q=p;float k=smin(cone(q,S,E,r0+.010f,r0),cone(q,E,W,r0,r0-.012f),.03f);float u=dot(sub(p,E),D);k+=(U.jh>.5f?.013f+.007f*f:.011f)*(noise(v(u*13+2*atan2f(p.z,p.y-S.y+.001f)*.0f,p.y*11+p.x*5,p.z*11+i))-.5f)+(U.jh>.5f?.0030f*sinf(u*44+3*sinf(p.z*26)+6*noise(v(u*5,2,i)))+.0022f*sinf(u*95+dot(p,v(0,30,60))+5*noise(v(u*9,p.z*20,i))):.0022f*sinf(u*30+p.z*60+7*noise(v(u*4,p.z*9,i))));k=smax(k,dot(sub(p,W),D),.006f);PUT(k*.72f,JACK);
  float uw=dot(sub(p,W),D);V ax=sub(sub(p,W),mul(D,uw));float cr=smax(len(ax)-(r0-.008f),fabsf(uw+.022f)-.030f,.008f)+.0016f*sinf(atan2f(ax.y,ax.z)*24);cr=smax(cr,-mx(len(ax)-(r0-.018f),-uw-.02f),.004f);PUT(cr*.8f,JRIB);
  if(f>.25f){PUT(tuft(p,sub(W,mul(D,.02f)),D,.65f,.055f+.14f*f,(int)(5+13*f),30+i),STRAW);if(f>.8f)PUT(twigs(p,W,D,U.jg,s,v(0,0,1)),TWIG);}}
 if(U.jh>.5f){float a=U.jhp;V q=sub(p,v(0,.015f,-.035f));q=v(q.x,q.y*cosf(a)+q.z*sinf(a),-q.y*sinf(a)+q.z*cosf(a));q=sub(q,v(0,.135f,.0f));V qz=v(q.x,q.y,q.z*mixf(1.9f,1.f,f));float ho=ell(qz,v(0,0,0),v(.128f,.172f,.140f))+.005f*sinf(q.y*34+q.x*22);ho=smax(ho,-(ho+.020f),.006f);float op=ell(qz,v(0,-.012f,.135f),v(.088f,.128f,.125f));ho=smax(ho,-op,.014f);PUT(ho*(f>.5f?.75f:.45f),JACK);PUT(ell(qz,v(0,0,-.015f),v(.110f,.150f,.10f))*(f>.5f?.8f:.45f),JIN);
  if(f>9.f)for(int i=0;i<5;i++){float b=(i-2)*.55f;PUT(tuft(qz,v(sinf(b)*.075f,-.115f,.085f*cosf(b)),nrm(v(sinf(b),-.6f,1.f)),.6f,.09f,5,80+i),STRAW);}}
 for(int s=-1;s<=1;s+=2){float sw=.012f*sinf(U.time*1.7f+s);V a=v(s*.042f,-.030f,.075f/fz*1.1f+.040f),b=v(s*.048f+sw,-.24f+(s>0?.03f:0),.165f/fz+.024f);PUT(cone(p,a,b,.0050f,.0050f)*.9f,CORD);PUT(cone(p,b,add(b,v(0,-.02f,0)),.0072f,.0066f)*.9f,CORD);}
 return d*.95f;}
static float crow(V w,int*mat){V p=sub(w,U.crp);float b=len(p);*mat=CROW;if(b>.45f)return b-.36f;float c=cosf(U.cryaw),s=sinf(U.cryaw);p=v(p.x*c-p.z*s,p.y,p.x*s+p.z*c);float d=1e9;
 float e=smin(ell(p,v(0,.085f,0),v(.052f,.056f,.098f)),cone(p,v(0,.10f,.05f),v(0,.150f,.085f),.040f,.034f),.03f);V h=sub(p,v(0,.168f,.092f));float hc=cosf(U.crh),hs=sinf(U.crh);h=v(h.x*hc-h.z*hs,h.y,h.x*hs+h.z*hc);e=smin(e,ell(h,v(0,0,.004f),v(.034f,.033f,.040f)),.015f);e+=.0016f*sinf(p.z*120+p.y*60);
 float tl=box(sub(p,v(0,.055f,-.145f)),v(.026f,.006f,.075f))-.005f;e=smin(e,tl,.03f);PUT(e*.8f,CROW);PUT(cone(h,v(0,-.002f,.032f),v(0,-.010f,.085f),.0125f,.0020f)*.9f,CBEAK);PUT(len(sub(v(fabsf(h.x),h.y,h.z),v(.0285f,.008f,.018f)))-.0056f,CEYE);
 for(int q=-1;q<=1;q+=2)PUT(cone(p,v(q*.018f,.05f,0),v(q*.020f,-.002f,.008f),.0045f,.0040f),CBEAK);
 if(U.crf>.01f){V m=v(fabsf(p.x),p.y-.115f,p.z);float a=1.0f*sinf(U.time*24)*U.crf;float y=m.y*cosf(a)-m.x*sinf(a),x=m.x*cosf(a)+m.y*sinf(a);float g=x/.045f;float w_=mx(mx(fabsf(y)-.005f,x-.36f),fabsf(m.z+.02f)-.085f-.02f*fabsf(g-floorf(g)-.5f));PUT(w_*.6f,CROW);}
 return d;}
// ---------- places
INL float groundH(V p){float r=.026f*sinf(p.x*9.5f+.6f*sinf(p.z*1.3f));return r+.05f*(fbm(v(p.x*2.3f,1,p.z*2.3f),3)-.45f);}
static float woodbox(V p,V b){return box(p,b)-.008f+.0030f*sinf(p.x*40+6*noise(v(p.x*9,p.y*3,p.z*9)))*1.f;}
static float postD(V p,int k,int*mat){float d=1e9;*mat=WOOD;V q=sub(p,v(0,0,-.135f));PUT(woodbox(sub(q,v(0,.95f,0)),v(.050f,.98f,.045f))*.85f,WOOD);PUT(woodbox(sub(q,v(0,1.715f,.020f)),v(k?.74f:.80f,.036f,.034f))*.85f,WOOD);float r=mn(fabsf(q.y-1.715f+q.x),fabsf(q.y-1.715f-q.x));PUT(mx(mx(r*.7f-.010f,fabsf(q.z-.02f)-.065f),mx(fabsf(q.x),fabsf(q.y-1.715f))-.062f),ROPE);if(U.snow>.5f)PUT(ell(q,v(0,1.755f,.02f),v(.78f,.030f,.045f)),SNOWM);return d;}
static float fieldD(V p,int*mat){float d=1e9;*mat=GROUND;if(p.y<.35f)PUT((p.y-groundH(p))*.8f,GROUND);else PUT(p.y-.15f,GROUND);
 if(U.posts>.5f){V b=sub(p,v(0,1,-.13f));float bb=box(b,v(.86f,1.05f,.14f));if(bb>.12f)PUT(bb+.02f,WOOD);else{int m;float e=postD(p,0,&m);if(e<d){d=e;*mat=m;}}
  V q=sub(p,U.p2);bb=box(sub(q,v(0,1,-.13f)),v(.86f,1.05f,.14f));if(bb>.12f)PUT(bb+.02f,WOOD);else{int m;float e=postD(q,1,&m);if(e<d){d=e;*mat=m;}}}
 if(U.sign>.5f){V s=sub(p,v(-.10f,0,.95f));float b=box(sub(s,v(0,1.0f,0)),v(.85f,1.1f,.2f));if(b>.2f)PUT(b+.03f,WOOD);else{V m=v(fabsf(s.x),s.y,s.z);PUT(box(sub(s,v(0,1.42f,0)),v(.60f,.36f,.028f))-.006f-.0035f*sinf(s.x*9+5*noise(v(s.x*3,s.y*60,1))),SIGN);PUT(box(sub(m,v(.42f,.6f,-.04f)),v(.045f,.62f,.035f))-.006f,WOOD);}}
 return d;}
static float porchD(V p,int*mat){float d=1e9;*mat=GROUND; // your porch rail, looking out at the dark yard
 if(p.y<.2f)PUT((p.y+.35f-groundH(p))*.8f,GROUND);else PUT(p.y+.2f,GROUND);
 {float g=p.z/.14f;float z=(g-floorf(g)-.5f)*.14f;float dk=mx(mx(fabsf(z)-.064f,fabsf(p.y+.03f)-.03f),-p.z-.12f);PUT(dk,FLOOR);}
 {V q=v(p.x,p.y,p.z);PUT(box(sub(q,v(0,.92f,0)),v(4,.030f,.055f))-.010f,RAIL);PUT(box(sub(q,v(0,.16f,0)),v(4,.030f,.030f))-.006f,RAIL);float g=(p.x)/.17f;float x=(g-floorf(g)-.5f)*.17f;PUT(box(v(x,p.y-.54f,p.z),v(.017f,.36f,.017f))-.004f,RAIL);PUT(box(sub(q,v(.30f,.62f,0)),v(.055f,.62f,.055f))-.010f,RAIL);PUT(ell(q,v(.30f,1.29f,0),v(.060f,.055f,.060f)),RAIL);PUT(box(sub(q,v(-.86f,1.4f,0)),v(.07f,1.6f,.07f))-.01f,RAIL);}
 return d;}
static float hallD(V p,int*mat){float d=1e9;*mat=FLOOR;PUT(p.y,FLOOR);PUT(mx(.92f-fabsf(p.x),-3.06f-p.z),WALLP);PUT(mx(2.62f-p.y,-3.06f-p.z),CEIL);PUT(3.2f-p.z,WALLP);float wz=p.z+3.f;float dh=mx(fabsf(p.x)-.56f,p.y-2.16f);if(wz>-.25f){PUT(mx(fabsf(wz)-.06f,-dh),WALLP);PUT(mx(fabsf(dh-.05f)-.05f,fabsf(wz)-.085f),TRIM);}
 PUT(mx(mx(.90f-fabsf(p.x),p.y-.15f),-3.f-p.z),TRIM);PUT(mx(mx(.905f-fabsf(p.x),fabsf(p.y-1.58f)-.05f),-2.9f-p.z),TRIM);
 {V l=sub(p,v(-.56f,1.06f,-3.f));float c=cosf(1.35f),s=sinf(1.35f);l=v(l.x*c+l.z*s,l.y,-l.x*s+l.z*c);PUT(box(sub(l,v(.54f,0,0)),v(.54f,1.05f,.02f)),DOORM);PUT(len(v(l.x-.98f,l.y+.02f,fabsf(l.z)-.06f))-.028f,HOOKM);}
 {float g=(p.z-.1f)/.34f;float id=cl(floorf(g+.5f),-6,2);V q=v(.90f-fabsf(p.x),p.y-1.58f,p.z-.1f-id*.34f);PUT(mn(cone(q,v(0,0,0),v(.085f,.0f,0),.010f,.009f),mn(cone(q,v(.085f,.0f,0),v(.10f,.05f,0),.009f,.012f),cone(q,v(.02f,-.02f,0),v(.05f,-.06f,0),.008f,.010f))),HOOKM);}
 return d;}
static float map(V p,int*mat){int sc=(int)U.sc;float d=sc<=1?fieldD(p,mat):sc==2?porchD(p,mat):hallD(p,mat);int m;if(U.show>.5f){float n=hank(p,&m);if(n<d){d=n;*mat=m;}}if(U.jk>.5f){float n=jacket(p,&m);if(n<d){d=n;*mat=m;}}if(U.crw>.5f){float n=crow(p,&m);if(n<d){d=n;*mat=m;}}return d;}
#include "part_post.h"
static int SOFT;static V skyh(V d){ // painted dusk: plum, dark red, orange; or the frozen night
 V M=nrm(U.mv);float m=mx(dot(d,M),0);float y=d.y;float cl_=SOFT?.42f:fbm(v(d.x*2.2f/(y+.35f)+U.time*.010f,y*9,d.z*1.5f),4);V c;
 if((int)U.sc!=0){c=mixv(v(.050f,.080f,.140f),v(.008f,.013f,.034f),ss(-.02f,.6f,y));c=add(c,mul(v(.14f,.19f,.27f),U.sunvis*(powf(m,14)*.5f+powf(m,110)*1.f)*(.5f+cl_)));c=add(c,mul(v(.05f,.065f,.095f),cl_*cl_*(.4f+.7f*m*m)*ss(-.02f,.2f,y)));c=add(c,mul(v(1.1f,1.2f,1.3f),(SOFT?0:1)*U.sunvis*ss(.9966f,.9972f,m)*(.55f+.6f*noise(mul(d,45)))*(1.15f-cl_)));return c;}
 float hot=.18f+.82f*ss(-.4f,.95f,dot(d,M));c=mixv(v(.62f,.215f,.040f),v(.30f,.070f,.022f),ss(.0f,.20f,y));c=mixv(c,v(.085f,.022f,.024f),ss(.14f,.42f,y));c=mixv(c,v(.022f,.010f,.022f),ss(.38f,.80f,y));c=mixv(mul(v(c.x*.35f,c.y*.42f,c.z*1.2f),.8f),c,hot);
 c=mul(c,1-.55f*ss(.42f,.72f,cl_)*ss(.0f,.12f,y));c=add(c,mul(v(.55f,.20f,.05f),powf(m,24)*.55f));float dk=ss(.9890f,.9900f,m);if(SOFT)return c;c=mixv(c,mul(v(1.55f,.86f,.27f),.80f+.40f*ss(.3f,.6f,cl_)-.35f*ss(.10f,-.02f,y)),dk*U.sunvis);
 if(U.birds>.5f&&y>.06f){float az=atan2f(d.x,-d.z);for(int i=0;i<7;i++){float A=-.42f+.14f*i+.05f*hash(i,1,1)+.012f*U.time*(.6f+hash(i,2,1)),E=.17f+.36f*hash(i,3,1)+.008f*sinf(U.time*1.1f+i);float s=.020f+.018f*hash(i,4,1);float x=(az-A)/s,q=(atanf(y/sqrtf(1-y*y+1e-4f))-E)/s;if(fabsf(x)>1.2f)continue;float fl=.35f+.45f*sinf(U.time*(5+2*hash(i,5,1))+i*2);float ax=fabsf(x);float wy=fl*ax*(1.5f-ax)-.10f;float th=.13f*(1-ax*.85f)+.10f*ss(.18f,.0f,ax);c=mul(c,1-.93f*ss(th+.05f,th-.03f,fabsf(q-wy))*ss(1.05f,.95f,ax));}}
 return c;}
static V sky(V d){return skyh(d);}
INL float airlight(V ro,V rd,float T,V P){V q=sub(ro,P);float b=dot(q,rd),h=sqrtf(mx(dot(q,q)-b*b,1e-4f)+.006f);return (atanf((T+b)/h)-atanf(b/h))/h;}
INL float inv_(V n,V r){return 1-mx(-dot(n,r),0);}
static void bump(V*n,V q,float f,float a){*n=nrm(add(*n,mul(v(noise(mul(q,f))-.5f,noise(add(mul(q,f),v(5,0,0)))-.5f,noise(add(mul(q,f),v(0,5,0)))-.5f),a)));}
INL V fogcol(V rd){SOFT=1;V s=skyh(nrm(v(rd.x,mx(rd.y,.035f),rd.z)));SOFT=0;float k=(int)U.sc==0?.50f:.75f;return add(mul(v(mn(s.x,.70f),mn(s.y,.40f),mn(s.z,.30f)),k),U.fogc);}
static float clothweave(V q){return .55f+.45f*noise(mul(q,330));}
static V shade(V ro,V rd,float*depth,int bounce){int sc=(int)U.sc;float t=bounce?.02f:.05f,T=sc<=1?26:sc==2?22:12;int m=0,hit=0;V p;int N=bounce?70:190;for(int i=0;i<N;i++){p=add(ro,mul(rd,t));float d=map(p,&m);if(d<.0005f*t+.00012f){hit=1;break;}t+=d;if(t>T)break;}
 V c;if(!hit){t=T;c=skyh(rd);if(sc==3&&!bounce)t=11;}else{V n=normal(p,mx(.0007f,.0006f*t));V alb=v(.1f,.1f,.1f),em=v(0,0,0);float gl=.05f,sp=14,sn=0,fz=.06f,sss=0;V q;
  switch(m){
  case GROUND:{float g=fbm(mul(p,3.1f),4),g2=noise(v(p.x*60,3,p.z*60));alb=mul(sc==2?v(.030f,.036f,.030f):v(.105f,.052f,.024f),.35f+.9f*g+.3f*g2);float s1=noise(v(p.x*34+p.z*21,1,p.z*7-p.x*5)),s2=noise(v(p.x*6-p.z*9,7,p.z*38+p.x*17));float st=mx(ss(.80f,.86f,s1),ss(.80f,.86f,s2))*ss(.35f,.6f,noise(mul(p,3.3f)));alb=mixv(alb,v(.36f,.22f,.08f),st*(sc==2?.15f:.75f));bump(&n,p,26,.35f);gl=.10f;fz=.04f;if(U.snow>.5f)sn=ss(.42f,.52f,g+.10f*(n.y-.9f)+.10f);}break;
  case WOOD:{float g=noise(v(p.x*70,p.y*5,p.z*70)),g2=fbm(v(p.x*20,p.y*2,p.z*20),3);alb=mul(v(.080f,.046f,.028f),.35f+.6f*g+.6f*g2);gl=.20f;sp=20;bump(&n,v(p.x,p.y*.15f,p.z),90,.35f);if(U.snow>.5f)sn=ss(.55f,.8f,n.y);}break;
  case RAIL:{float g=fbm(v(p.x*5,p.y*5,p.z*30),4);alb=mul(v(.46f,.43f,.38f),.55f+.6f*g);float pe=ss(.60f,.66f,fbm(add(mul(p,11),v(3,1,2)),4));alb=mixv(alb,v(.10f,.07f,.05f),pe);gl=.25f;sp=26;}break;
  case SIGN:{float g=noise(v(p.x*5,p.y*70,1));int b=(int)floorf((p.y-1.06f)/.24f);alb=mul(v(.115f,.066f,.038f),.45f+.8f*g+.2f*hash(b,1,1));float sy=(p.y-1.06f)/.24f;alb=mul(alb,ss(0,.03f,fabsf(sy-floorf(sy+.5f)))*.8f+.2f);float u=(p.x+.10f+.60f)/1.2f,w=1-(p.y-1.06f)/.72f;if(n.z>.5f&&u>0&&u<1&&w>0&&w<1){float a=TX[((int)(w*(TH-1)))*TW+(int)(u*(TW-1))];alb=mixv(alb,v(.66f,.60f,.50f),a*(.75f+.4f*(g-.5f)));}gl=.12f;}break;
  case SNOWM:sn=1;break;
  case COAT:{V l=toL(p);q=toT(l);float g=fbm(mul(l,6),4);alb=mul(v(.026f,.025f,.034f),.45f+1.1f*g);alb=mul(alb,.6f+.6f*clothweave(l));fz=.20f;gl=.10f;bump(&n,l,150,.22f);
    // seams and patches
    float nz=dL(n).z;if(nz>.05f&&q.z>0){static const float P[4][4]={{-.085f,.150f,.040f,.045f},{.080f,.255f,.036f,.034f},{.075f,-.100f,.046f,.044f},{-.060f,-.200f,.046f,.046f}};static const float K[4][3]={{.150f,.052f,.026f},{.165f,.092f,.030f},{.090f,.036f,.050f},{.160f,.096f,.034f}};for(int i=0;i<4;i++){float a=.10f*(i-1.5f);float x=(q.x-P[i][0])*cosf(a)-(q.y-P[i][1])*sinf(a),y=(q.x-P[i][0])*sinf(a)+(q.y-P[i][1])*cosf(a);float bx=mx(fabsf(x)-P[i][2],fabsf(y)-P[i][3]);if(bx<.012f){float w=.5f+.5f*sinf(x*420)*sinf(y*420);if(bx<0)alb=mul(v(K[i][0],K[i][1],K[i][2]),(.55f+.6f*w)*(.8f+.9f*g));float u=x/.016f;float stx=fabsf(u-floorf(u)-.5f)*.016f;if(stx<.0022f&&fabsf(fabsf(y)-P[i][3])<.010f)alb=v(.60f,.38f,.14f);if(fabsf(bx)<.0016f)alb=mul(alb,.3f);}}
     float se=mn(fabsf(q.x-.004f),mn(fabsf(q.x-.105f-.05f*q.y),fabsf(q.x+.105f+.05f*q.y)));alb=mul(alb,1-.6f*ss(.0035f,.001f,se));}if(U.snow>.5f)sn=ss(.40f,.75f,n.y+.35f*(g-.5f))*.9f;}break;
  case TROUS:{V l=toL(p);float g=fbm(mul(l,9),3);alb=mul(v(.034f,.029f,.030f),.4f+1.f*g);bump(&n,l,150,.2f);fz=.16f;}break;
  case BOOT:alb=mul(v(.030f,.022f,.018f),.5f+fbm(mul(toL(p),30),3));gl=.55f;sp=24;fz=.10f;break;
  case SACK:{q=toH(toL(p));float an=atan2f(q.x,q.z);float a=an*62,b=q.y*520;float fa=ss(3.2f,1.1f,t);float wv=mx(powf(fabsf(cosf(a*1.0f)),2.f)*(.6f+.4f*sinf(b)),powf(fabsf(cosf(b*.5f)),2.f)*(.6f-.4f*sinf(b)));float g=fbm(mul(q,16),4),g2=fbm(add(mul(q,7),v(3,1,2)),3);alb=mul(mixv(v(.40f,.245f,.105f),v(.20f,.105f,.045f),ss(.35f,.7f,g2)),mixf(.72f,.38f+.72f*wv,fa)*(.50f+.85f*g));V f=v(fabsf(q.x),q.y,q.z);if(q.z>0){float so=len(v(f.x-.050f,f.y-.030f,0));alb=mul(alb,mixf(.03f,1,ss(.031f,.056f,so)));float my=fabsf(q.y-mouthy(q.x));float mk=ss(.105f,.080f,f.x);alb=mul(alb,mixf(1,mixf(.22f,1,ss(.004f,.026f,my-mopen(q.x))),mk));if(my<mopen(q.x)+.0010f||so<.030f){alb=v(.0025f,.0018f,.0015f);fz=0;sss=0;}float se=fabsf(q.x-.003f*sinf(q.y*70));if(q.y>.03f)alb=mul(alb,1-.85f*ss(.004f,.0015f,se));}alb=mul(alb,.45f+.55f*ss(-.17f,-.05f,q.y));n=nrm(add(n,mul(v(noise(mul(q,170))-.5f,(wv-.5f)*.45f*fa,noise(add(mul(q,170),v(5,0,0)))-.5f),.45f)));if(alb.x>.004f){fz=.13f;sss=.10f;}if(U.snow>.5f&&alb.x>.004f)sn=ss(.5f,.9f,n.y)*.5f*ss(.060f,.075f,len(v(f.x-.050f,f.y-.030f,0)));}break;
  case SOCKET:alb=v(.004f,.003f,.003f);break;
  case EYE:{q=toH(toL(p));float k=len(v(fabsf(q.x)-.050f,q.y-.030f,0));em=mul(v(2.3f,1.22f,.30f),U.eyes*(.45f+1.f*ss(.009f,.002f,k)));alb=v(.02f,.01f,.01f);}break;
  case STITCH:alb=v(.46f,.285f,.105f);gl=.2f;fz=.1f;break;
  case ROPE:{float g=noise(mul(p,130));alb=mul(v(.34f,.195f,.075f),.5f+.8f*g);bump(&n,p,120,.4f);fz=.14f;}break;
  case STRAW:{float g=hash((int)floorf(p.x*90),(int)floorf(p.y*60),(int)floorf(p.z*90));alb=mul(v(.62f,.385f,.125f),.55f+.65f*g);sss=.55f;fz=.10f;gl=.25f;}break;
  case HATM:{V l=toH(toL(p));float g=fbm(mul(l,9),4);alb=mul(v(.024f,.022f,.030f),.4f+1.2f*g);bump(&n,l,130,.25f);fz=.20f;gl=.12f;if(U.snow>.5f)sn=ss(.35f,.7f,n.y+.3f*(g-.5f));}break;
  case BAND:alb=mul(v(.30f,.055f,.028f),.5f+.8f*noise(mul(p,160)));fz=.15f;break;
  case BUTTON:alb=v(.36f,.18f,.055f);gl=.7f;sp=30;break;
  case TWIG:{float g=noise(mul(p,120)),g2=noise(mul(p,38));alb=mul(v(.115f,.072f,.042f),.35f+.7f*g+.4f*g2);bump(&n,p,150,.5f);fz=.10f;gl=.12f;}break;
  case JACK:case JRIB:{q=U.wear>.5f?toL(p):toJ(p);float g=fbm(mul(q,7),4),w=noise(mul(q,300));alb=mul(v(.42f,.024f,.022f),(.55f+.45f*w)*(.55f+.8f*g));if(m==JRIB)alb=mul(alb,.72f);if(U.wear<.5f&&U.jk>.5f){float x=q.x,y=q.y+.40f;float pk=mx(fabsf(x)-(.112f-.25f*mx(0,y)),fabsf(y)-.082f);if(q.z>0)alb=mul(alb,1-.55f*ss(.005f,.001f,fabsf(pk)));}bump(&n,q,170,.25f);fz=.22f;sss=.10f;if(U.snow>.5f)sn=ss(.6f,.9f,n.y)*.8f;}break;
  case JIN:alb=v(.012f,.003f,.003f);break;
  case CORD:alb=v(.62f,.56f,.46f);fz=.1f;break;
  case CROW:{alb=mul(v(.012f,.012f,.018f),.7f+.8f*noise(mul(p,90)));gl=.9f;sp=20;fz=.12f;bump(&n,v(p.x,p.y,p.z*.4f),120,.4f);}break;
  case CBEAK:alb=v(.03f,.028f,.028f);gl=.9f;sp=30;break;
  case CEYE:alb=v(.02f,.01f,.0f);em=v(1.6f,.75f,.10f);break;
  case WALLP:{float u=fabsf(p.x)>.85f?p.z:p.x;float s=u/.17f;float x=s-floorf(s)-.5f;alb=mixv(v(.070f,.082f,.092f),v(.095f,.110f,.118f),ss(.40f,.44f,fabsf(x)));if(p.y>1.02f)alb=mul(v(.080f,.090f,.110f),.8f+.4f*ss(.3f,.0f,fabsf(x)));alb=mul(alb,.45f+1.05f*fbm(mul(p,2),4));gl=.10f;}break;
  case CEIL:alb=mul(v(.045f,.05f,.06f),.4f+fbm(mul(p,2.5f),3));break;
  case TRIM:alb=mul(v(.11f,.115f,.12f),.6f+.7f*fbm(mul(p,9),3));gl=.35f;sp=26;break;
  case DOORM:alb=mul(v(.075f,.055f,.045f),.5f+.9f*fbm(v(p.x*9,p.y*2,p.z*9),4));gl=.3f;sp=26;break;
  case HOOKM:alb=v(.20f,.14f,.07f);gl=1.6f;sp=36;break;
  case FLOOR:{float s=(sc==2?p.z/.14f:p.x/.13f);int i=(int)floorf(s);float zz=(sc==2?p.x:p.z)+hash(i,1,1)*3;float h=hash(i,(int)floorf(zz/1.3f),2);float gr=sc==2?noise(v(p.x*4+h*30,1,p.z*90)):noise(v(p.x*90,1,p.z*4+h*30));alb=mul(sc==2?v(.13f,.095f,.065f):v(.095f,.060f,.042f),(.45f+.5f*h)*(.55f+.8f*gr));float e=mn(s-i,1-(s-i));alb=mul(alb,.15f+.85f*ss(0,.035f,e));gl=.5f;sp=30;}break;
  default:break;}
  float sng=0;if(sn>0){float g=fbm(mul(p,22),3);sng=noise(mul(p,420));alb=mixv(alb,mul(v(.60f,.67f,.77f),.72f+.5f*g),sn);n=nrm(add(n,mul(v(noise(mul(p,50))-.5f,0,noise(add(mul(p,50),v(7,0,0)))-.5f),.28f*sn)));gl=mixf(gl,.12f,sn);}
  float ao=1;if(!bounce){float s=0,w=1;for(int i=1;i<=4;i++){float h=.012f*i*i+.006f;int mm;s+=w*mx(h-map(add(p,mul(n,h)),&mm),0);w*=.62f;}ao=cl(1-2.6f*s,.05f,1);}
  V o=mul(had(alb,mixv(U.ad,U.au,.5f+.5f*n.y)),ao);float inv=1-mx(-dot(n,rd),0);float rim=inv*inv*inv;V pe=add(p,mul(n,.004f+.001f*t));
  if(U.mc.x+U.mc.z>.001f){float nl=dot(n,U.md);float bk=mx(-nl,0)*sss;nl=mx(nl,0);float f=rim*mx(0,.3f+dot(rd,U.md))*fz*1.6f;if(nl+f+bk>.002f){float s=bounce?1:shadow(add(pe,mul(U.md,bk>0?.03f:0)),U.md,3.4f,14);V h=nrm(sub(U.md,rd));float sp_=gl*powf(mx(dot(n,h),0),sp)*(sp+8)*.04f*nl;o=add(o,had(U.mc,mul(add(mul(alb,nl+bk),v(sp_+f,sp_+f,sp_+f)),s)));if(sn>.3f&&sng>.88f)o=add(o,mul(U.mc,nl*s*.5f));}}
  for(int i=0;i<3;i++){float I=Lc[i].x+Lc[i].y+Lc[i].z;if(I<.001f)continue;V l=sub(L[i],p);float d2=dot(l,l),dl=sqrtf(d2);l=mul(l,1/dl);float nl=dot(n,l),k=1/(d2+.015f);float bk=mx(-nl,0)*sss;nl=mx(nl,0);if(I*k<.0015f)continue;float f=rim*fz*mx(0,.25f+dot(rd,l))*1.4f;if(nl+bk+f<.002f)continue;float s=1;if(U.lflag[i]>.5f&&!bounce)s=shadow(add(pe,mul(l,bk>0?.03f:0)),l,dl-.07f,U.lflag[i]>1.5f?26:9);V h=nrm(sub(l,rd));float sp_=gl*powf(mx(dot(n,h),0),sp)*(sp+8)*.04f*nl;o=add(o,had(Lc[i],mul(add(mul(alb,nl+bk),v(sp_*.5f+f,sp_*.5f+f,sp_*.5f+f)),k*s)));}
  if(U.show>.5f&&U.eyes>.05f&&(m==SACK||m==STITCH||m==HATM)){q=toH(toL(p));for(int s=-1;s<=1;s+=2){float r=len(sub(q,v(s*.050f,.030f,.115f)));o=add(o,mul(had(alb,v(1.f,.55f,.16f)),U.eyes*.0016f/(r*r+.0012f)));}}
  c=add(o,em);if(sc!=3||t>0){float f=expf(-t*U.fogd);V fc=sc<=2?fogcol(rd):U.fogc;c=add(mul(c,f),mul(fc,1-f));}}
 // corn: painted sheets of real-looking stalks standing in rows, front to back
 if(!bounce&&U.ncp>.5f){float ts[14];int id[14],nn=0;for(int i=0;i<(int)U.ncp;i++){float*a=U.cp+7*i;int zx=a[0]<.5f;float rr=zx?rd.z:rd.x,oo=zx?ro.z:ro.x;if(fabsf(rr)<.02f)continue;float q=(a[1]-oo)/rr;if(q<.12f||q>(hit?t:200.f))continue;float y=ro.y+rd.y*q;if(y<-.4f||y>a[4]+.3f)continue;float s=zx?ro.x+rd.x*q:ro.z+rd.z*q;if(s<a[2]||s>a[3])continue;ts[nn]=q;id[nn++]=i;}
  for(int i=1;i<nn;i++)for(int j=i;j>0&&ts[j]>ts[j-1];j--){float a=ts[j];ts[j]=ts[j-1];ts[j-1]=a;int b=id[j];id[j]=id[j-1];id[j-1]=b;}
  float T0=1;for(int k=0;k<nn;k++){float*a=U.cp+7*id[k];int zx=a[0]<.5f;float q=ts[k];float y=ro.y+rd.y*q,s=zx?ro.x+rd.x*q:ro.z+rd.z*q;float H=a[4];float yy=(y-a[6])/H;if(yy<0||yy>=1)continue;s+=.045f*yy*yy*(sinf(U.time*1.1f+a[5]*3+s*.7f)+.5f*sinf(U.time*2.3f+s*1.9f+a[5]));float u=(s+a[5]*1.37f)*(2.3f/H)/4.6f;u-=floorf(u);float X=u*(CW-1),Y=(1-yy)*(CH-1);
   float px=q*tanf(U.fov*.5f)*2/1280*(CH/H);int st=px<1.5f?1:px<3?2:px<6?4:px<12?8:16;float A=0,Q=0;for(int j=0;j<2;j++)for(int i=0;i<2;i++){int xi=((int)(X/st)+i)*st%CW,yi=((int)(Y/st)+j)*st;if(yi>CH-1)yi=CH-1;float fx=X/st-floorf(X/st),fy=Y/st-floorf(Y/st);float w=(i?fx:1-fx)*(j?fy:1-fy);int lv=st==1?0:st==2?1:st==4?2:st==8?3:4;const float*z=CT+2*((size_t)lv*CW*CH+yi*CW+xi);A+=w*z[0];Q+=w*z[1];}
   if(A<.004f)continue;Q/=A;V M=nrm(U.mv);float bk=mx(dot(rd,M),0);V cc;if(sc==0){cc=add(mul(v(.050f,.021f,.010f),.35f+Q),mul(v(.70f,.27f,.055f),Q*Q*(.10f+.50f*bk*bk*bk)*(.35f+.65f*yy)));if(dot(rd,M)<0)cc=add(cc,mul(v(.42f,.17f,.055f),Q*.42f*(.25f+.75f*yy)));}else{cc=mul(v(.030f,.044f,.070f),.3f+1.3f*Q);cc=add(cc,mul(v(.10f,.14f,.20f),Q*Q*bk*bk*.6f*yy));if(U.snow>.5f)cc=add(cc,mul(v(.20f,.25f,.32f),ss(.55f,.95f,Q)*.55f));}
   for(int i=0;i<3;i++){V P=add(ro,mul(rd,q));V l=sub(L[i],P);float d2=dot(l,l)+.2f;cc=add(cc,mul(Lc[i],.10f*Q/d2));}
   float f=expf(-q*U.fogd);cc=add(mul(cc,f),mul(fogcol(rd),1-f));A=cl(A,0,1);c=add(mul(c,1-A),mul(cc,A));if(A>.5f)T0=q,t=mn(t,q);}
  (void)T0;}
 if(!bounce)for(int i=0;i<3;i++){float I=Lc[i].x+Lc[i].y+Lc[i].z;if(I>.001f){float a=mn(airlight(ro,rd,t,L[i]),14);c=add(c,mul(Lc[i],U.glow*a*(.7f+.6f*noise(add(mul(add(ro,mul(rd,mn(t,1.5f))),2.f),v(U.time*.2f,-U.time*.1f,0))))));}}
 *depth=t;return c;}
void corntex(const float*c,int w,int h){CT=c;CW=w;CH=h;}
void setup(const float*u,const float*tx,int w,int h){memcpy(&U,u,sizeof(U_));TX=tx;TW=w;TH=h;cy_=cosf(U.yaw);sy_=sinf(U.yaw);jc=cosf(U.jyaw);js=sinf(U.jyaw);U.md=nrm(U.md);Ty_=nrm(U.up);{V z=v(sinf(U.tw),0,cosf(U.tw));Tx_=nrm(cross(Ty_,z));Tz_=cross(Tx_,Ty_);}HC=add(U.hip,mul(Ty_,.715f));
 float a=U.hr.x,b=U.hr.y,g=U.hr.z;V X=v(cosf(a),0,-sinf(a)),Y=v(0,1,0),Z=v(sinf(a),0,cosf(a));V Y2=add(mul(Y,cosf(b)),mul(Z,sinf(b))),Z2=sub(mul(Z,cosf(b)),mul(Y,sinf(b)));Hz=Z2;Hx=add(mul(X,cosf(g)),mul(Y2,sinf(g)));Hy=sub(mul(Y2,cosf(g)),mul(X,sinf(g)));
 for(int i=0;i<3;i++){L[i]=v(U.lp[3*i],U.lp[3*i+1],U.lp[3*i+2]);Lc[i]=v(U.lc[3*i],U.lc[3*i+1],U.lc[3*i+2]);}}
#include "part_tail.h"
