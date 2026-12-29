#include <algorithm>
#include <cmath>
#include <cstdint>
using namespace std;
#pragma pack(push,1)
struct Vertex {uint16_t x,h,z; uint8_t c[4];};
#pragma pack(pop)
extern "C" void project(Vertex *v, uint32_t *idx, int n, float *top, uint8_t *color) {
 for(int t=0;t<n;t+=3){
  auto a=v[idx[t]],b=v[idx[t+1]],c=v[idx[t+2]];
  double x=a.x/32.-212.5,z=a.z/32.-64.5,u=(b.x-a.x)/32.,w=(b.z-a.z)/32.,p=(c.x-a.x)/32.,q=(c.z-a.z)/32.,det=u*q-w*p;
  if(abs(det)<1e-8)continue;
  for(int j=max(0,(int)ceil(min({z,z+w,z+q})));j<=min(1999.,max({z,z+w,z+q}));j++)
   for(int i=max(0,(int)ceil(min({x,x+u,x+p})));i<=min(1999.,max({x,x+u,x+p}));i++){
    double f=((i-x)*q-(j-z)*p)/det,g=((j-z)*u-(i-x)*w)/det;
    if(f< -1e-8||g< -1e-8||f+g>1.00000001)continue;
    int k=j*2000+i;
    float h=(a.h+(b.h-a.h)*f+(c.h-a.h)*g)/512.-45;
    if(h>top[k]){
     top[k]=h;
     for(int d=0;d<4;d++)color[4*k+d]=a.c[d];
    }
   }
 }
}
