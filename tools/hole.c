// Ray-traced Schwarzschild black hole (rs = 1). Photon paths are integrated backwards from the camera through a turbulent,
// volumetric accretion disc with Doppler and gravitational shift; escaping rays sample a lensed star field.
// gcc -O3 -march=native -ffast-math -fopenmp hole.c -o hole -lm ; ./hole W H scale nframes out_prefix [x0 y0 w h of the animated crop, panel units]
#include <stdio.h>
#include <stdlib.h>
#include <math.h>
#include <stdint.h>
#include <string.h>
#define TS 4096
#ifndef SS
#define SS 4
#endif
static uint32_t h3(int x,int y,int z,int s){uint32_t h=x*374761393u+y*668265263u+z*2147483647u+s*2246822519u;h=(h^(h>>13))*1274126177u;h^=h>>16;h*=2654435761u;return h^(h>>15);}
static inline float fd(float f){return f*f*f*(f*(f*6-15)+10);}
static float n3(float x,float y,float z,int s){int i=floorf(x),j=floorf(y),k=floorf(z);float f=fd(x-i),g=fd(y-j),h=fd(z-k),v[8];for(int q=0;q<8;q++)v[q]=h3(i+(q&1),j+((q>>1)&1),k+(q>>2),s)*(1/4294967296.f);
 float a=v[0]+(v[1]-v[0])*f,b=v[2]+(v[3]-v[2])*f,c=v[4]+(v[5]-v[4])*f,d=v[6]+(v[7]-v[6])*f;a+=(b-a)*g;c+=(d-c)*g;return a+(c-a)*h;}
static float f3(float x,float y,float z,int o,int s){float a=.5,r=0,n=0;for(int i=0;i<o;i++){r+=a*n3(x,y,z,s+i);n+=a;a*=.55f;x=x*2.03f+7.1f;y=y*2.03f+3.7f;z=z*2.11f+1.3f;}return r/n;}
static uint64_t S=88172645463325252ull;static float R(){S^=S<<13;S^=S>>7;S^=S<<17;return (S>>40)/16777216.f;}
static void bb(float T,float*c){float t=T/6500;c[0]=t<1?1:powf(t,-.95f);c[1]=t<1?powf(t,.98f):powf(t,-.42f);c[2]=t<1?powf(t,2.5f):1;}
static float*TX;
static void sky(void){TX=calloc(TS*TS*3,4);
 #pragma omp parallel for schedule(dynamic,16)
 for(int j=0;j<TS;j++)for(int i=0;i<TS;i++){float x=(i-TS/2)/(float)TS*8,y=(j-TS/2)/(float)TS*8;float q=y*.80f+x*.60f-.55f+.35f*(f3(x*.7f,y*.7f,2,4,5)-.5f),u=x*.8f-y*.6f; // a band crossing behind the hole
  float b=expf(-powf(fabsf(q)/.62f,1.5f)),ns=f3(x*1.5f,y*1.5f,0,6,21),du=f3(x*2.2f+ns,y*2.2f,1,7,41);du=powf(fmaxf(0,1-fabsf(2*du-1)*1.7f),2.2f);float tau=(1.9f*du+1.5f*expf(-powf((q-.05f)/.16f,2))*f3(u*1.6f,q*3,3,5,61))*expf(-q*q*2);
  float d=b*(.4f+ns)*.030f;float g[3]={.0016f,.0017f,.0032f};float c[3]={1.0f,.86f,.80f},e[3]={.7f,1.05f,1.5f};for(int k=0;k<3;k++)TX[(j*TS+i)*3+k]=g[k]+d*c[k]*expf(-tau*e[k]);}
 for(int s=0;s<26000;s++){float x=R()*TS,y=R()*TS;float X=(x-TS/2)/TS*8,Y=(y-TS/2)/TS*8,q=Y*.8f+X*.6f-.55f;if(R()>.30f+.70f*expf(-powf(fabsf(q)/.6f,1.5f)))continue;float m=.020f*powf(R()+1e-6f,-1/1.35f);if(m>7)m=7;float c[3];bb(R()<.6f?3700+1800*R():6300+8000*R()*R(),c);
  float sg=.85f;int r0=m>.8f?9:4;for(int j=-r0;j<=r0;j++)for(int i=-r0;i<=r0;i++){int px=(int)x+i,py=(int)y+j;if(px<0||py<0||px>=TS||py>=TS)continue;float dx=px+.5f-x,dy=py+.5f-y,d2=dx*dx+dy*dy;float a=m*(expf(-d2/(2*sg*sg))+.014f*expf(-sqrtf(d2)/2.6f));for(int k=0;k<3;k++)TX[(py*TS+px)*3+k]+=a*c[k];}}}
static void look(float a,float b,float*c){float x=a/8*TS+TS/2,y=b/8*TS+TS/2;x=fabsf(fmodf(x,2.f*TS));if(x>=TS)x=2*TS-1-x;y=fabsf(fmodf(y,2.f*TS));if(y>=TS)y=2*TS-1-y;int i=x,j=y;if(i>TS-2)i=TS-2;if(j>TS-2)j=TS-2;if(i<0)i=0;if(j<0)j=0;float f=x-i,g=y-j;float*p=TX+(j*TS+i)*3;for(int k=0;k<3;k++)c[k]=(p[k]*(1-f)+p[k+3]*f)*(1-g)+(p[k+TS*3]*(1-f)+p[k+3+TS*3]*f)*g;}
static const float RI=2.55f,RO=9.6f;
static float tex(float r,float ph,float z,float tau,int s){float a=ph-.7071f*powf(r,-1.5f)*tau;float c=cosf(a),d=sinf(a);float lr=logf(r);float w=f3(c*1.6f,d*1.6f,lr*3.1f+z*.8f,3,s+50)-.5f; // long filaments: fine across the radius, slow along the orbit
 float n=f3(c*2.3f,d*2.3f,lr*15.f+w*3.2f+z*1.5f,6,s);float m=f3(c*1.1f+4,d*1.1f,lr*6.f+w*2,4,s+90);float v=fmaxf(0,(n-.40f)*3.6f);float q=f3(c*1.7f+w,d*1.7f,lr*6.5f+w*1.8f,4,s+130);q=fmaxf(0,(q-.34f)*3.f);q=q>1.3f?1.3f:q;return powf(v,1.6f)*(.05f+2.6f*m*m)*(.10f+q*q*1.25f)*1.5f;}
int main(int n,char**v){int W=atoi(v[1]),H=atoi(v[2]);float k=atof(v[3]);int N=atoi(v[4]);sky();
 const float CX=905,CY=318,F=1130,D=30,inc=12.5f*M_PI/180,roll=-13*M_PI/180,T=27;float X0=0,Y0=0;int w=W,h=H;if(n>9){X0=atof(v[6]);Y0=atof(v[7]);w=roundf(atof(v[8])*k);h=roundf(atof(v[9])*k);}
 float C[3]={0,-D*cosf(inc),D*sinf(inc)},fw[3]={0,cosf(inc),-sinf(inc)},rt[3]={1,0,0},up[3]={0,sinf(inc),cosf(inc)};float cr=cosf(roll),sr=sinf(roll);float*I=malloc(w*h*4*4);
 for(int fr=0;fr<N;fr++){float t=fr/(float)N;float t1=t,t2=t+.5f;t2-=floorf(t2);float w1=1-fabsf(2*t1-1),w2=1-w1;w1=sqrtf(w1);w2=sqrtf(w2);
 #pragma omp parallel for schedule(dynamic,4)
 for(int j=0;j<h;j++)for(int i=0;i<w;i++){float ac[4]={0,0,0,0};for(int ss=0;ss<SS;ss++){static const float sx[4]={.375f,.875f,.125f,.625f},sy[4]={.125f,.375f,.625f,.875f};float px=(i+sx[ss])/k+X0-CX,py=(j+sy[ss])/k+Y0-CY;px/=F;py/=-F;float a=px*cr-py*sr,b=px*sr+py*cr;
  float p[3]={C[0],C[1],C[2]},q[3];float l=0;for(int c=0;c<3;c++){q[c]=fw[c]+a*rt[c]+b*up[c];l+=q[c]*q[c];}l=1/sqrtf(l);for(int c=0;c<3;c++)q[c]*=l;
  float hx=p[1]*q[2]-p[2]*q[1],hy=p[2]*q[0]-p[0]*q[2],hz=p[0]*q[1]-p[1]*q[0],h2=hx*hx+hy*hy+hz*hz;float tr=1,col[3]={0,0,0};int cap=0;
  for(int st=0;st<900;st++){float r2=p[0]*p[0]+p[1]*p[1]+p[2]*p[2],r=sqrtf(r2);if(r<1.005f){cap=1;break;}if(r>34&&st>8)break;float rc=sqrtf(p[0]*p[0]+p[1]*p[1]);float hh=.021f*rc+.010f;int in=rc>RI*.92f&&rc<RO*1.06f&&fabsf(p[2])<3*hh;
   float dt=.055f*(r-.92f);if(dt<.006f)dt=.006f;if(rc<RO*1.2f&&rc>RI*.8f){float lim=in?hh*.62f:fmaxf(hh*.62f,(fabsf(p[2])-2.6f*hh)*.8f);if(dt>lim)dt=lim;}if(r>13)dt=(r-12.5f)*.35f+.4f;
   if(in){float z=p[2]/hh;float env=expf(-z*z*.9f);float e0=(rc-RI)/.55f;env*=1/(1+expf(-e0*4+2));float e1=(RO-rc)/2.6f;env*=e1<=0?0:e1>1?1:e1*e1*(3-2*e1);
    if(env>.004f){float ph=atan2f(p[1],p[0]);float d=tex(rc,ph,z*.25f,(t1-.5f)*T,3)*w1+tex(rc,ph,z*.25f,(t2-.5f)*T,203)*w2;d=.012f+d*1.05f;float rho=env*d;
     float om=.7071f*powf(rc,-1.5f);float g=sqrtf(fmaxf(.02f,1-1.5f/rc))/(1+om*(-hz)*-1.f); // hz<0 or >0 decides which limb approaches
     g=fminf(g,1.75f);float te=5600*powf(RI/rc,.74f)*g;float c[3];bb(fmaxf(1500,te),c);float br=powf(RI/rc,2.05f)*powf(g,2.6f)*5.2f;float kap=2.6f*rho*dt/hh*.55f;float al=1-expf(-kap);for(int c_=0;c_<3;c_++)col[c_]+=tr*al*br*c[c_];tr*=1-al*.93f;if(tr<.01f)break;}}
   // leapfrog
   float a0=-1.5f*h2/(r2*r2*r);for(int c=0;c<3;c++)q[c]+=a0*p[c]*dt*.5f;for(int c=0;c<3;c++)p[c]+=q[c]*dt;r2=p[0]*p[0]+p[1]*p[1]+p[2]*p[2];r=sqrtf(r2);a0=-1.5f*h2/(r2*r2*r);for(int c=0;c<3;c++)q[c]+=a0*p[c]*dt*.5f;}
  if(!cap&&tr>.01f){float l=1/sqrtf(q[0]*q[0]+q[1]*q[1]+q[2]*q[2]);float x=0,y=0,z=0;for(int c=0;c<3;c++){float s=q[c]*l;x+=s*rt[c];y+=s*up[c];z+=s*fw[c];}float th=acosf(fmaxf(-1,fminf(1,z))),m=sqrtf(x*x+y*y)+1e-9f;float A=x/m*th,B=y/m*th;float ra=A*cr+B*sr,rb=-A*sr+B*cr;float c[3];look(ra*4.2f,-rb*4.2f,c);for(int c_=0;c_<3;c_++)col[c_]+=tr*c[c_];}
  for(int c=0;c<3;c++)ac[c]+=fminf(col[c],24.f)/SS;ac[3]+=(1-tr)/SS;}
  memcpy(I+(j*w+i)*4,ac,16);}
 char f[256];snprintf(f,256,"%s_%02d.f32",v[5],fr);FILE*o=fopen(f,"wb");fwrite(I,16,w*h,o);fclose(o);fprintf(stderr,"%d ",fr);}
 return 0;}
