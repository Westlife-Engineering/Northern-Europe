// Broken cumulus over Aurland. A local density field in metres, integrated twice:
// along lines of sight for HDR illumination and along sunlight for the shadow map.
#include <cstdio>
#include <cmath>
#include <cstdlib>
#include <algorithm>
#include <cuda_runtime.h>
#define CU(x) do{cudaError_t r=x;if(r!=cudaSuccess){fprintf(stderr,"%d: %s\n",__LINE__,cudaGetErrorString(r));exit(1);}}while(0)
using V=float3;
__device__ __forceinline__ V v(float x,float y,float z){return make_float3(x,y,z);}
__device__ __forceinline__ V operator+(const V&a,const V&b){return v(a.x+b.x,a.y+b.y,a.z+b.z);}
__device__ __forceinline__ V operator-(const V&a,const V&b){return v(a.x-b.x,a.y-b.y,a.z-b.z);}
__device__ __forceinline__ V operator*(const V&a,const float b){return v(a.x*b,a.y*b,a.z*b);}
__device__ __forceinline__ float dot(const V&a,const V&b){return a.x*b.x+a.y*b.y+a.z*b.z;}
__device__ __forceinline__ float sat(float a){return fminf(1.f,fmaxf(0.f,a));}
__device__ __forceinline__ float mix(float a,float b,float t){return a+t*(b-a);}
__device__ __forceinline__ V mix(const V&a,const V&b,float t){return a+(b-a)*t;}
__device__ __forceinline__ float sm(float t){t=sat(t);return t*t*(3-2*t);}
__device__ __forceinline__ float hash(unsigned int x){
    x^=x>>16;x*=0x7feb352d;x^=x>>15;x*=0x846ca68b;x^=x>>16;
    return float(x)*(1.f/4294967296.f);
}
__device__ __forceinline__ float noise(V p){
    float x=floorf(p.x),y=floorf(p.y),z=floorf(p.z);
    float u=sm(p.x-x),s=sm(p.y-y),t=sm(p.z-z);
    unsigned int k=(int)x+(int)y*7919u+(int)z*329383u;
    float a=mix(hash(k),hash(k+1),u);
    float b=mix(hash(k+7919u),hash(k+7920u),u);
    k+=329383u;
    float c=mix(hash(k),hash(k+1),u);
    float d=mix(hash(k+7919u),hash(k+7920u),u);
    return mix(mix(a,b,s),mix(c,d,s),t);
}
__device__ __forceinline__ V octave(V p){
    return v(.8f*p.x-.6f*p.y,.48f*p.x+.64f*p.y-.60f*p.z,.36f*p.x+.48f*p.y+.8f*p.z)*2.012f+v(11.72f,9.51f,-3.11f);
}
__device__ V offset;
__device__ __forceinline__ float vapour(const V& pt, bool quality){
    V p=pt+offset;
    float h=(pt.z-1910.f)*.0012f;
    if(h<-.41f||h>1.45f)return 0;
    V q=v(p.x+.27f*p.y,p.y*.82f,p.z*.83f)*.00077f;
    float sheet=noise(v(.54f*q.x,.48f*q.y,2.69f));
    float d=.50f*noise(q)+.25f*sheet-.364f;
    d-=.43f*fmaxf(-h-.031f,0.f)+.20f*fmaxf(h-.07f,0.f);
    if(d<-.25f)return 0;
    q=octave(q); d+=.171f*(noise(q)-.56f);
    q=octave(q); d+=.099f*(noise(q)-.53f);
    q=octave(q); d+=.064f*(noise(q)-.61f);
    if(quality){
        q=octave(q);d+=.036f*(noise(q)-.5f);
        q=octave(q);d+=.024f*(noise(q)-.6f);
        q=octave(q);d+=.015f*(noise(q)-.48f);
        q=octave(q);d+=.009f*(noise(q)-.48f);
    }
    return sat(d*3.82f)*sm((h+.41f)*6.1f)*sm((1.45f-h)*3.6f);
}
__device__ __forceinline__ V sunlight(){
    V s=v(.64f,-.55f,.864f);
    return s*rsqrtf(dot(s,s));
}
__device__ __forceinline__ float cloudshadow(V p,V sun){
    float tau=0.f,t=11.f;
    #pragma unroll 6
    for(int j=0;j<6;j++){
        tau+=vapour(p+sun*t,false)*t*.031f;
        t*=2.29f;
    }
    return tau;
}
__global__ void illuminate(V *out,int w,int h,int n){
    int x=blockIdx.x*blockDim.x+threadIdx.x,y=blockIdx.y*blockDim.y+threadIdx.y;
    if(x>=w||y>=h)return;
    int i=x+w*y;
    float a=(.5f-(x+.5f)/w)*6.28318530718f;
    float b=(1.f-(y+.5f)/h)*1.57079632679f;
    V eye=v(cosf(a)*cosf(b),sinf(a)*cosf(b),sinf(b));
    V sun=sunlight();
    float cost=dot(sun,eye);
    float lobe=fmaxf(cost,0.f);
    // Short band of scattered light below denser cloud. Solar disc is separate.
    V sky=mix(v(1.58f,1.92f,2.41f),v(.195f,.513f,1.03f),sm(1.24f*powf(eye.z,.65f)));
    sky=sky+v(.63f,.55f,.44f)*(1.5f*powf(lobe,6.f)+3.10f*powf(lobe,80.f));
    V col=v(0.f,0.f,0.f);
    float T=1.f;
    if(eye.z>.048f){
        float spacing=1550.f/n;
        float t=(1561.f+spacing*hash(i+73))/eye.z;
        float step=spacing/eye.z;
        float phase=.92f+.42f*powf(lobe,4.3f)+3.2f*powf(lobe,24.f);
        for(int j=0;j<n;j++,t+=step){
            V pos=eye*t;
            float k=vapour(pos,true);
            if(k<=.0001f)continue;
            float tau=cloudshadow(pos,sun);
            float inscatter=expf(-tau)*.68f+.32f*expf(-.22f*tau);
            float scatter=inscatter*phase*(1.21f-.44f*k);
            float up=sm((pos.z-1650.f)/1120.f);
            V light=mix(v(.43f,.54f,.67f),v(1.17f,1.29f,1.38f),up);
            light=light+v(2.41f,2.21f,1.86f)*scatter;
            light=mix(light,v(1.39f,1.7f,2.15f),1.f-expf(-t*.000028f));
            float absorb=1.f-expf(-k*step*.035f);
            col=col+light*(T*absorb);
            T*=1.f-absorb;
            if(T<.004f)break;
        }
    }
    out[i]=mix(sky,col+sky*T,sm((eye.z-.048f)/.087f));
}
__global__ void shadow(float *out,int w){
    int x=blockIdx.x*blockDim.x+threadIdx.x,y=blockIdx.y*blockDim.y+threadIdx.y;
    if(x>=w||y>=w)return;
    V pos=v(((x+.5f)/w-.5f)*16000.f,(.5f-(y+.5f)/w)*16000.f,2270.f);
    V sun=sunlight();
    float sum=0;
    for(float t=-1010;t<1310;t+=38.f)sum+=vapour(pos+sun*t,true);
    out[x+y*w]=.045f+.955f*expf(-sum*.976f);
}
int main(int argc,char **argv){
    int width=argc>1?atoi(argv[1]):8192;
    int samples=argc>2?atoi(argv[2]):90;
    int w=width/2,h=width/4;
    V offset_xy=make_float3(argc>3?atof(argv[3]):193.f,argc>4?atof(argv[4]):2456.f,135.f);
    CU(cudaMemcpyToSymbol(offset,&offset_xy,sizeof(V)));
    V *image;
    CU(cudaMalloc(&image,width*h*sizeof(V)));
    V *cpu=new V[width*h];
    dim3 g(16,8);
    illuminate<<<dim3(width/16,h/8),g>>>(image,width,h,samples);
    CU(cudaGetLastError());CU(cudaMemcpy(cpu,image,width*h*sizeof(V),cudaMemcpyDeviceToHost));
    FILE*f=fopen("sky.f32","wb");fwrite(cpu,sizeof(V),width*h,f);fclose(f);
    shadow<<<dim3(w/16,w/8),g>>>((float*)image,w);
    CU(cudaGetLastError());CU(cudaMemcpy(cpu,image,w*w*sizeof(float),cudaMemcpyDeviceToHost));
    f=fopen("sun.f32","wb");fwrite(cpu,sizeof(float),w*w,f);fclose(f);
    CU(cudaFree(image));delete []cpu;
}
