// Flåmselvi. A 320 m reach in the local DTM, outlet to the north.
// Hydrostatic-reconstruction flux shared with the close-up in river/shoal.cu.
#include <cstdio>
#include <cmath>
#include <cstdlib>
#include <algorithm>
#include <vector>
#include <cuda_runtime.h>
#include <cuda_fp16.h>
#include <sys/stat.h>
#include <chrono>
using namespace std;
using Q=float4;
#define CU(call) do {cudaError_t s=call; if(s!=cudaSuccess){fprintf(stderr,"%d %s\n",__LINE__,cudaGetErrorString(s));exit(1);}} while(0)
constexpr int X=3840,Y=3360,M=X*Y,steps=10;
constexpr float dt=1.f/(24.f*steps),dx=1.f/12.f,C=dt/dx,G=9.81f;
struct Pt{float x,y,z;};
struct Slice{__half z,u,v,a;};
__device__ inline float sat(float x){return fminf(1.f,fmaxf(x,0.f));}
__device__ inline float sq(float x){return x*x;}
__device__ inline float3 face(Q a,Q b,float ba,float bb,float rx,float ry){
    // HLL interface. The last pressure correction balances lake-at-rest states.
    float ha=fmaxf(0.f,a.x+fminf(0.f,ba-bb)),hb=fmaxf(0.f,b.x+fminf(0.f,bb-ba));
    float ua=(a.y*rx+a.z*ry),ub=(b.y*rx+b.z*ry);
    float ca=sqrtf(G*ha),cb=sqrtf(G*hb);
    float lo=fminf(fminf(ua-ca,ub-cb),0.f),hi=fmaxf(fmaxf(ua+ca,ub+cb),0.f);
    float inv=1.f/fmaxf(hi-lo,.00001f);
    float A=hi*(ua-lo)*ha*inv,B=lo*(hi-ub)*hb*inv;
    float p=G*.5f*((hi*ha*ha-lo*hb*hb)*inv+a.x*a.x-ha*ha);
    return make_float3(A+B,A*a.y+B*b.y+rx*p,A*a.z+B*b.z+ry*p);
}
__global__ void solve(const Q* __restrict__ old,Q* __restrict__ next,const float* __restrict__ bed,const Q* __restrict__ ref,float time){
    int x=blockIdx.x*blockDim.x+threadIdx.x,y=blockIdx.y*blockDim.y+threadIdx.y,i=x+y*X;
    int R=i+(x<X-1),L=i-(x>0),N=i+X*(y<Y-1),S=i-X*(y>0);
    Q q=old[i],l=old[L],r=old[R],u=old[N],d=old[S];
    if(q.x+l.x+r.x+u.x+d.x<=.000001f && ref[i].x==0){next[i]=make_float4(0,0,0,0);return;}
    float b=bed[i];
    float3 FL=face(q,l,b,bed[L],-1,0),FR=face(q,r,b,bed[R],1,0),FU=face(q,u,b,bed[N],0,1),FD=face(q,d,b,bed[S],0,-1);
    float h=fmaxf(0.f,q.x-C*(FL.x+FR.x+FU.x+FD.x));
    float k=1.f/(fmaxf(h,.002f)+.0145f*dt*sqrtf(q.y*q.y+q.z*q.z));
    float a=(q.x*q.y-C*(FL.y+FR.y+FU.y+FD.y))*k;
    float v=(q.x*q.z-C*(FL.z+FR.z+FU.z+FD.z))*k;
    float sp=sqrtf(sq(a)+sq(v));
    float limiter=fminf(1.f,5.1f/fmaxf(.01f,sp))*sat(h/.003f);
    a*=limiter; v*=limiter;
    // Radiating sponge at the entrance and at the exit. Time-varying inflow
    // seeds convected disturbances, no periodic replay during the shot.
    float inlet=sat(fmaxf(1.f-y/144.f,1.f-(X-1-x)/129.f));
    float drain=sat(1.f-(Y-1-y)/180.f);
    if(inlet>0.f||drain>0.f){
        Q p=ref[i];
        float xx=dx*x,yy=dx*y;
        float j=xx+.44f*yy;
        float wave=.054f*sinf(3*time-j*.77f)+.028f*sinf(6.32f*time+2.46f*j)+.017f*cosf(11.23f*time-4.5f*j);
        float supply=fmaxf(0.f,p.x+inlet*wave*sat(p.x/.36f));
        float fade=inlet*inlet*.067f+drain*drain*.035f;
        h+=fade*(supply-h);
        float vn=1.f+inlet*(.13f*sinf(1.17f*xx+time)+.083f*cosf(2.16f*yy+time*1.68f));
        a+=fade*(p.y*vn-a);
        v+=fade*(p.z*vn-v);
    }
    float div=.5f/dx*(l.y-r.y+d.z-u.z);
    float curl=.5f/dx*(r.z-l.z+d.y-u.y);
    float jump=sat((div-.96f)*.18f+.056f*fabsf(curl)-.042f)*sat((sp-.61f)*1.04f);
    // A thin turbulent seam along partially exposed rock shoulders.
    float sill=sat((.25f-h)*6.14f)*sat((h-.011f)*23.f)*sat((sp-.29f)*1.22f);
    jump+=sill*sat((fabsf(curl)-1.84f)*.19f)*.368f;
    float froth=q.w+C*(fmaxf(0.f,a)*(l.w-q.w)+fmaxf(0.f,-a)*(r.w-q.w)+fmaxf(0.f,v)*(d.w-q.w)+fmaxf(0.f,-v)*(u.w-q.w));
    froth=sat(froth*(1.f-dt*.773f)+dt*(1.f-froth)*jump*14.2f)*sat(h/.031f);
    next[i]=make_float4(h,a,v,froth);
}
__global__ void pack(const Q* q,const float *bed,const Q* ref,Slice *o,const int *idx,int n){
    int k=blockIdx.x*blockDim.x+threadIdx.x;
    if(k>=n)return;
    int i=idx[k];
    float current=bed[i]+q[i].x;
    if(q[i].x<.002f)current=fminf(bed[i]-.056f,ref[i].w);
    // Shift the elevation before half precision quantization.
    o[k]={__float2half(current-6.5f),__float2half(q[i].y),__float2half(q[i].z),__float2half(q[i].w)};
}
int main(int argc,char** argv){
    auto t0=chrono::high_resolution_clock::now();
    vector<float> z(M);vector<Q> init(M);
    FILE *fd=fopen("in.f32","rb");if(!fd||fread(&init[0],sizeof(Q),M,fd)!=M)return 4;fclose(fd);
    fd=fopen("active.i32","rb");if(!fd)return 5;
    fseek(fd,0,SEEK_END);int n=ftell(fd)/4;rewind(fd);
    vector<int> cells(n);if(fread(&cells[0],4,n,fd)!=n)return 6;fclose(fd);
    vector<Slice> slice(n);
    for(int i=0;i<M;i++){
        Q p=init[i];z[i]=p.x;
        init[i]=make_float4(max(0.f,p.y-p.x),p.z,p.w,p.y);
    }
    Q *a,*b,*ref;float *Z;Slice *out;int *idx;
    CU(cudaMalloc(&a,M*sizeof(Q)));CU(cudaMalloc(&b,M*sizeof(Q)));CU(cudaMalloc(&ref,M*sizeof(Q)));
    CU(cudaMalloc(&Z,M*sizeof(float)));CU(cudaMalloc(&out,n*sizeof(Slice)));CU(cudaMalloc(&idx,n*sizeof(int)));
    CU(cudaMemcpy(ref,&init[0],M*sizeof(Q),cudaMemcpyHostToDevice));
    for(int i=0;i<M;i++)init[i].w=0.f;
    CU(cudaMemcpy(a,&init[0],M*sizeof(Q),cudaMemcpyHostToDevice));
    CU(cudaMemcpy(Z,&z[0],M*sizeof(float),cudaMemcpyHostToDevice));
    CU(cudaMemcpy(idx,&cells[0],n*sizeof(int),cudaMemcpyHostToDevice));
    mkdir("cache",0700);
    int start=argc>1?atoi(argv[1]):-1344,stop=argc>2?atoi(argv[2]):211;
    for(int f=start;f<=stop;++f){
        for(int i=0;i<steps;i++){
            solve<<<dim3(X/32,Y/8),dim3(32,8)>>>(a,b,Z,ref,dt*((f+1511)*steps+i));swap(a,b);
        }
        if(f>=-10 || f%120==0){
            pack<<<(n+255)/256,256>>>(a,Z,ref,out,idx,n);CU(cudaMemcpy(&slice[0],out,n*sizeof(Slice),cudaMemcpyDeviceToHost));
            char name[80];sprintf(name,"cache/%04d.bin",997+f);
            fd=fopen(name,"wb");if(!fd||fwrite(&slice[0],sizeof(Slice),n,fd)!=n)return 8;fclose(fd);
        }
        if(f%48==0){
            CU(cudaDeviceSynchronize());printf("frame %d time %.2f s\n",f,chrono::duration<float>(chrono::high_resolution_clock::now()-t0).count());fflush(stdout);
        }
    }
    return 0;
}
