static float hand(V p,V e,V w,float g,float mir,int*mat,int skin){float d=1e9;*mat=skin;float b=len(sub(p,w));if(b>.20f)return b-.165f;V D=nrm(sub(w,e)),S=nrm(cross(D,v(0,1,.001f))),N=cross(S,D);S=mul(S,mir);
 V q=sub(p,add(w,mul(D,.034f)));V l=v(dot(q,S),dot(q,D),dot(q,N));d=ell(l,v(0,0,0),v(.027f,.040f,.014f));d=smin(d,cone(p,sub(w,mul(D,.05f)),w,.016f,.017f),.02f);
 float a=.25f+g*1.15f,c=.45f+g*2.35f,c2=.6f+g*3.2f;V d1=sub(mul(D,cosf(a)),mul(N,sinf(a))),d2=sub(mul(D,cosf(c)),mul(N,sinf(c))),d3=sub(mul(D,cosf(c2)),mul(N,sinf(c2)));
 for(int i=0;i<4;i++){float s=(i-1.5f);float L_=(i==0||i==3)?.88f:1.f;V k=add(w,add(mul(D,.066f-(g>.5f?.0035f*s*s:0)),mul(S,s*(g>.5f?.0146f:.0135f))));V sp=mul(S,s*SPR*(1-g));V k1=add(k,mul(add(d1,sp),.040f*L_)),k2=add(k1,mul(add(d2,mul(sp,.5f)),.034f*L_)),k3=add(k2,mul(d3,.028f*L_));
  float f=mn(cone(p,k,k1,.0078f,.0068f),mn(cone(p,k1,k2,.0070f,.0056f),cone(p,k2,k3,.0056f,.0022f)));if(g>.5f)f=smin(f,mn(len(sub(p,k1))-.0092f,len(sub(p,k2))-.0074f),.004f);d=smin(d,f,g>.5f?.0035f:.006f);}
 V t0=add(w,add(mul(D,.022f),mul(S,-.022f))),t1=add(t0,add(mul(D,.026f),add(mul(S,-.020f+.010f*g),mul(N,-.014f-.010f*g)))),t2=add(t1,add(mul(D,.026f-.004f*g),add(mul(S,.004f+.022f*g),mul(N,-.012f-.010f*g))));
 return smin(d,mn(cone(p,t0,t1,.0092f,.0075f),cone(p,t1,t2,.0072f,.0030f)),.008f)*.9f;}
