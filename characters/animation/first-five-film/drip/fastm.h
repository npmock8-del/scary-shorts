// quick versions of the slow math calls; accurate to about 1e-5, plenty for shapes and light
static inline __attribute__((always_inline)) float fsin_(float x){float k=floorf(x*.15915494f+.5f);x-=k*6.2831853f;float a=fabsf(x);a=a>1.5707963f?3.1415927f-a:a;float s=a*a;float r=a*(1+s*(-.16666657f+s*(.0083330f+s*(-.00019808f+s*2.6e-6f))));return x<0?-r:r;}
static inline __attribute__((always_inline)) float fatan2_(float y,float x){float ax=fabsf(x),ay=fabsf(y);float mxx=ax>ay?ax:ay,mnn=ax>ay?ay:ax;float a=mnn/(mxx+1e-12f),s=a*a;float r=((-.0464964749f*s+.15931422f)*s-.327622764f)*s*a+a;if(ay>ax)r=1.57079637f-r;if(x<0)r=3.14159274f-r;return y<0?-r:r;}
static inline float fexp_(float x){if(x<-30)return 0;union{float f;int32_t i;}u;float t=x*1.44269504f;float fi=floorf(t);float f=t-fi;float p=1+f*(.6931472f+f*(.2402265f+f*(.0555041f+f*(.0096181f+f*.0013333f))));u.f=p;u.i+=((int)fi)<<23;return u.f;}
#define sinf fsin_
#define cosf(x) fsin_((x)+1.5707963f)
#define atan2f fatan2_
#define expf fexp_
