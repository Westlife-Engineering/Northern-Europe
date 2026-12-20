// Conservative shallow water equations with hydrostatic reconstruction.
// The bed is rasterized from precisely the same mesh triangles as the Cycles assets.
// q = (h, u, v, entrained air), water depth, velocities, aeration.
// Scales and timestep chosen for the specific shot and channel geometry.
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
constexpr int X=1536,Y=1024,M=X*Y,steps=52;
constexpr float dt=1.f/(24.f*steps),dx=1.f/96.f,C=dt/dx,G=9.81f;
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
__global__ void solve(const Q* __restrict__ old,Q* __restrict__ next,const float* __restrict__ bed,float time){
    int x=blockIdx.x*blockDim.x+threadIdx.x,y=blockIdx.y*blockDim.y+threadIdx.y,i=x+y*X;
    int R=i+(x<X-1),L=i-(x>0),N=i+X*(y<Y-1),S=i-X*(y>0);
    Q q=old[i],l=old[L],r=old[R],u=old[N],d=old[S];
    if(y==Y-1)u.z=-u.z;
    if(y==0)d.z=-d.z;
    float b=bed[i];
    float3 FL=face(q,l,b,bed[L],-1,0),FR=face(q,r,b,bed[R],1,0),FU=face(q,u,b,bed[N],0,1),FD=face(q,d,b,bed[S],0,-1);
    float h=fmaxf(0.f,q.x-C*(FL.x+FR.x+FU.x+FD.x));
    float k=1.f/(fmaxf(h,.002f)+.009f*dt*sqrtf(q.y*q.y+q.z*q.z));
    float a=(q.x*q.y-C*(FL.y+FR.y+FU.y+FD.y))*k;
    float v=(q.x*q.z-C*(FL.z+FR.z+FU.z+FD.z))*k;
    float sp=sqrtf(sq(a)+sq(v));
    float limiter=fminf(1.f,5.1f/fmaxf(.01f,sp))*sat(h/.003f);
    a*=limiter; v*=limiter;
    float yy=dx*(y-Y/2);
    if(x<75 || x>X-110 || y<55 || y>Y-55){
        float xx=dx*(x-X/2),alpha=sat(fmaxf(fmaxf(1.f-x/75.f,1.f-(X-x-1)/110.f),fmaxf(1.f-y/55.f,1.f-(Y-1-y)/55.f)));
        float wave=.019f*sinf(11*time+4.6f*yy-3.2f*xx)+.012f*sinf(18.2f*time-7.6f*yy-6.4f*xx)+.007f*cosf(25.5f*time-12*yy-14*xx);
        float supply=fmaxf(0.f,-.009f*xx+wave-b);
        float fade=alpha*alpha*(x<75?.08f:.018f);
        h+=fade*(supply-h);
        a+=fade*((1.76f+.21f*sinf(2.2f*yy+time)+.15f*cosf(4.1f*yy-3.1f*time))*sat(supply/.21f)-a);
        v+=fade*(.22f*sinf(5*time+yy*4.5f)-v);
    }
    // Semi-Lagrangian entrained air. Source is surface convergence in a hydraulic jump.
    float div=.5f/dx*(l.y-r.y+d.z-u.z);
    float curl=.5f/dx*(r.z-l.z+d.y-u.y);
    float jump=sat((div-2.0f)*.079f+.015f*fabsf(curl)-.07f)*sat((sp-.42f)*1.4f);
    float froth=q.w+C*(fmaxf(0.f,a)*(l.w-q.w)+fmaxf(0.f,-a)*(r.w-q.w)+fmaxf(0.f,v)*(d.w-q.w)+fmaxf(0.f,-v)*(u.w-q.w));
    froth=sat(froth*(1.f-dt*.94f)+dt*(1.f-froth)*jump*23.f)*sat(h/.005f);
    next[i]=make_float4(h,a,v,froth);
}
__global__ void pack(const Q* q,const float *bed,Slice *o){
    int i=blockIdx.x*blockDim.x+threadIdx.x;
    float z=q[i].x<.002f?fminf(-.009f*dx*(i%X-X/2),bed[i]-.01f):bed[i]+q[i].x;
    // Dry cells beneath rocks remain buried, so no vertical caps cover the boulders.
    o[i]={__float2half(z),__float2half(q[i].y),__float2half(q[i].z),__float2half(q[i].w)};
}
void raster(vector<float>& z){
    FILE* f=fopen("facets.f32","rb"); if(!f)exit(7);
    Pt p[3];
    while(fread(p,sizeof(Pt),3,f)==3){
        Pt a=p[0],b=p[1],c=p[2];
        float divisor=(b.y-c.y)*(a.x-c.x)+(c.x-b.x)*(a.y-c.y);
        if(fabs(divisor)<1.e-6f)continue;
        int ymin=max(0,(int)floor(min(a.y,min(b.y,c.y)))),ymax=min(Y-1,(int)ceil(max(a.y,max(b.y,c.y))));
        int xmin=max(0,(int)floor(min(a.x,min(b.x,c.x)))),xmax=min(X-1,(int)ceil(max(a.x,max(b.x,c.x))));
        for(int y=ymin;y<=ymax;y++)for(int x=xmin;x<=xmax;x++){
            float u=((b.y-c.y)*(x-c.x)+(c.x-b.x)*(y-c.y))/divisor;
            float v=((c.y-a.y)*(x-c.x)+(a.x-c.x)*(y-c.y))/divisor;
            if(u>=0.f&&v>=0.f&&u+v<=1.f)z[x+y*X]=max(z[x+y*X],a.z*u+b.z*v+c.z*(1.f-u-v));
        }
    }
    fclose(f);
}
int main(int argc,char** argv){
    auto t0=chrono::high_resolution_clock::now();
    vector<float> z(M);vector<Slice> slice(M);vector<Q> init(M);
    FILE *fd=fopen("bed.f32","rb");if(!fd||fread(&z[0],4,M,fd)!=M)return 4;fclose(fd);
    raster(z);
    fd=fopen("terrain.f32","wb");fwrite(&z[0],4,M,fd);fclose(fd);
    for(int i=0;i<M;i++){
        float h=max(0.f,-.009f*dx*((i%X)-X/2)-z[i]);
        init[i]=make_float4(h,1.64f*min(1.f,h/.2f),.0f,.0f);
    }
    Q *a,*b;float *Z;Slice *out;
    CU(cudaMalloc(&a,M*sizeof(Q)));CU(cudaMalloc(&b,M*sizeof(Q)));
    CU(cudaMalloc(&Z,M*sizeof(float)));CU(cudaMalloc(&out,M*sizeof(Slice)));
    CU(cudaMemcpy(a,&init[0],M*sizeof(Q),cudaMemcpyHostToDevice));
    CU(cudaMemcpy(Z,&z[0],M*sizeof(float),cudaMemcpyHostToDevice));
    mkdir("cache",0700);
    int start=argc>1?atoi(argv[1]):-192,stop=argc>2?atoi(argv[2]):139;
    for(int f=start;f<=stop;++f){
        for(int i=0;i<steps;i++){
            solve<<<dim3(X/32,Y/8),dim3(32,8)>>>(a,b,Z,dt*((f+240)*steps+i));swap(a,b);
        }
        if(f>=-8 || f%24==0){
            pack<<<M/256,256>>>(a,Z,out);CU(cudaMemcpy(&slice[0],out,M*sizeof(Slice),cudaMemcpyDeviceToHost));
            char name[80];sprintf(name,"cache/%04d.bin",529+f);
            fd=fopen(name,"wb");if(!fd||fwrite(&slice[0],sizeof(Slice),M,fd)!=M)return 8;fclose(fd);
        }
        if(f%12==0){
            CU(cudaDeviceSynchronize());printf("frame %d time %.2f s\n",f,chrono::duration<float>(chrono::high_resolution_clock::now()-t0).count());fflush(stdout);
        }
    }
    return 0;
}
