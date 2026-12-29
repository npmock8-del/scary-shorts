#include <math.h>
#include <stdint.h>
#include <string.h>
typedef struct{float x,y,z;}V;
#define INL static inline __attribute__((always_inline))
INL V v(float x,float y,float z){V r={x,y,z};return r;}
INL V add(V a,V b){return v(a.x+b.x,a.y+b.y,a.z+b.z);} INL V sub(V a,V b){return v(a.x-b.x,a.y-b.y,a.z-b.z);}
INL V mul(V a,float k){return v(a.x*k,a.y*k,a.z*k);} INL V had(V a,V b){return v(a.x*b.x,a.y*b.y,a.z*b.z);}
INL float dot(V a,V b){return a.x*b.x+a.y*b.y+a.z*b.z;} INL float len(V a){return sqrtf(dot(a,a));} INL V nrm(V a){return mul(a,1.f/(len(a)+1e-9f));}
INL V cross(V a,V b){return v(a.y*b.z-a.z*b.y,a.z*b.x-a.x*b.z,a.x*b.y-a.y*b.x);}
INL V mixv(V a,V b,float t){return add(mul(a,1-t),mul(b,t));}
INL float mx(float a,float b){return a>b?a:b;} INL float mn(float a,float b){return a<b?a:b;}
INL float cl(float x,float a,float b){return x<a?a:x>b?b:x;} INL float ss(float a,float b,float x){x=cl((x-a)/(b-a),0,1);return x*x*(3-2*x);}
INL float mixf(float a,float b,float t){return a+(b-a)*t;}
INL float smin(float a,float b,float k){float h=mx(k-fabsf(a-b),0)/k;return mn(a,b)-h*h*k*.25f;}
INL float smax(float a,float b,float k){return -smin(-a,-b,k);}
INL float hash(int x,int y,int z){uint32_t h=(uint32_t)x*374761393u+(uint32_t)y*668265263u+(uint32_t)z*2147483647u;h=(h^(h>>13))*1274126177u;h^=h>>16;return (h&0xffffff)/16777216.f;}
static float noise(V p){int x=(int)floorf(p.x),y=(int)floorf(p.y),z=(int)floorf(p.z);float a=p.x-x,b=p.y-y,c=p.z-z;a=a*a*(3-2*a);b=b*b*(3-2*b);c=c*c*(3-2*c);
 #define N(i,j,k) hash(x+i,y+j,z+k)
 return mixf(mixf(mixf(N(0,0,0),N(1,0,0),a),mixf(N(0,1,0),N(1,1,0),a),b),mixf(mixf(N(0,0,1),N(1,0,1),a),mixf(N(0,1,1),N(1,1,1),a),b),c);}
static float fbm(V p,int o){float s=0,a=.5;while(o--){s+=a*noise(p);p=add(mul(p,2.03f),v(3.1f,1.7f,5.3f));a*=.5f;}return s;}
INL float cone(V p,V a,V b,float r0,float r1){V pa=sub(p,a),ba=sub(b,a);float h=cl(dot(pa,ba)/dot(ba,ba),0,1);return len(sub(pa,mul(ba,h)))-mixf(r0,r1,h);}
INL float ell(V p,V c,V r){p=sub(p,c);V q=v(p.x/r.x,p.y/r.y,p.z/r.z);float k0=len(q);V w=v(q.x/r.x,q.y/r.y,q.z/r.z);float k1=len(w);return k1<1e-6f?-mn(r.x,mn(r.y,r.z)):k0*(k0-1)/k1;}
INL float box(V p,V b){V q=v(fabsf(p.x)-b.x,fabsf(p.y)-b.y,fabsf(p.z)-b.z);V o=v(mx(q.x,0),mx(q.y,0),mx(q.z,0));return len(o)+mn(mx(q.x,mx(q.y,q.z)),0);}
