#include <stdint.h>
#include <math.h>
#define C(x) ((x)>255?255:(x)<0?0:(x))
void over(uint8_t*d,const uint8_t*s,int n,float a){int k=(int)(a*256+.5f);
 for(int i=0;i<n;i++){int A=s[4*i+3];if(!A)continue;int m=65280-A*k;for(int c=0;c<3;c++){int v=(d[3*i+c]*(m)/255+s[4*i+c]*k)>>8;d[3*i+c]=C(v);}}}
void add(uint8_t*d,const uint8_t*s,int n,float g){int k=(int)(g*256);for(int i=0;i<n;i++){int v=d[i]+((s[i]*k)>>8);d[i]=C(v);}}
void addg(uint8_t*d,const uint8_t*s,int n,float b,float g,float r){for(int i=0;i<n;i++){float v=s[i];float x=d[3*i]+v*b,y=d[3*i+1]+v*g,z=d[3*i+2]+v*r;d[3*i]=C(x);d[3*i+1]=C(y);d[3*i+2]=C(z);}}
void finish(uint8_t*d,const uint8_t*v,int n,uint32_t s,float gain){int g=(int)(gain*256);
 for(int i=0;i<n;i++){s^=s<<13;s^=s>>17;s^=s<<5;int q=((int)(s&1023)+(int)((s>>10)&1023)-1023);
  for(int c=0;c<3;c++){int x=((d[3*i+c]*v[i]*g)/255+q*2)>>8;x=C(x);d[3*i+c]=x;}}}
void dot(uint8_t*d,int w,int h,float x,float y,float r,float a){int x0=x-r-1,x1=x+r+2,y0=y-r-1,y1=y+r+2;if(x0<0)x0=0;if(y0<0)y0=0;if(x1>w)x1=w;if(y1>h)y1=h;
 for(int j=y0;j<y1;j++)for(int i=x0;i<x1;i++){float q=((i-x)*(i-x)+(j-y)*(j-y))/(r*r);if(q<1){float v=(1-q)*(1-q)*a;uint8_t*p=d+3*(j*w+i);p[0]=C(p[0]+v);p[1]=C(p[1]+v*.96f);p[2]=C(p[2]+v*.9f);}}}
