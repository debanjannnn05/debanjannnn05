// Face-on barred spiral (the Milky Way's four arms) lit by unresolved starlight, dust lanes, star-forming regions and ~1.2M resolved stars.
// gcc -O3 -march=native -ffast-math -fopenmp galaxy.c -o galaxy -lm ; ./galaxy N out.f32
#include <stdio.h>
#include <stdlib.h>
#include <math.h>
#include <stdint.h>
static uint32_t h2(int x,int y,int s){uint32_t h=x*374761393u+y*668265263u+s*2246822519u;h=(h^(h>>13))*1274126177u;h^=h>>16;h*=2654435761u;return h^(h>>15);}
static float vn(float x,float y,int s){int i=floorf(x),j=floorf(y);float f=x-i,g=y-j;f=f*f*f*(f*(f*6-15)+10);g=g*g*g*(g*(g*6-15)+10);float a=h2(i,j,s)/4294967296.f,b=h2(i+1,j,s)/4294967296.f,c=h2(i,j+1,s)/4294967296.f,d=h2(i+1,j+1,s)/4294967296.f;return a+(b-a)*f+(c-a)*g+(a-b-c+d)*f*g;}
static float fbm(float x,float y,int o,int s){float a=.5,r=0,n=0;for(int i=0;i<o;i++){r+=a*vn(x,y,s+i);n+=a;a*=.55;float t=x*1.62f-y*1.18f;y=x*1.18f+y*1.62f;x=t;}return r/n;}
static float rdg(float x,float y,int o,int s){float a=.5,r=0,n=0,w=1;for(int i=0;i<o;i++){float v=1-fabsf(2*vn(x,y,s+i)-1);v*=v;r+=a*v*w;n+=a;w=v*1.5f>1?1:v*1.5f;a*=.58;float t=x*1.66f-y*1.12f;y=x*1.12f+y*1.66f;x=t;}return r/n;}
static uint64_t S=88172645463325252ull;static float R(){S^=S<<13;S^=S>>7;S^=S<<17;return (S>>40)/16777216.f;}
static void bb(float T,float*c){float t=T/6500;c[0]=t<1?1:powf(t,-.95f);c[1]=t<1?powf(t,.80f):powf(t,-.42f);c[2]=t<1?powf(t,2.0f):1;}
// units: kpc. returns arm strength (0..1), *lane = signed offset from the nearest ridge, along the radius
static float wrap(float a){a=fmodf(a+3*M_PI,2*M_PI);if(a<0)a+=2*M_PI;return a-M_PI;}
static float arms(float r,float th,float wob,float*lane){const float P=tanf(12.8f*M_PI/180);float best=0;*lane=9;static const float o[4]={.35f,1.92f,3.49f,5.06f},g[4]={1.f,.62f,1.f,.62f};
 for(int i=0;i<4;i++){float d=wrap(th-o[i]-logf(r/3.2f)/P+wob);float x=d*r*sinf(12.8f*M_PI/180);float w=.34f+.034f*r;float v=g[i]*expf(-x*x/(2*w*w));if(v>best)best=v;if(fabsf(x)<fabsf(*lane))*lane=x;}
 float sp=wrap(th-1.15f-logf(r/7.f)/tanf(10*M_PI/180)+wob*1.4f);if(r>5.8f&&r<9.8f){float x=sp*r*.17f;float v=.42f*expf(-x*x/.09f)*expf(-powf((r-7.9f)/1.4f,2));if(v>best)best=v;} // Orion spur, where the Sun lives
 return best;}
typedef struct{float old,yng,tau,arm;}G;
static G gal(float X,float Y){G q;float r=sqrtf(X*X+Y*Y)+1e-4f,th=atan2f(Y,X);float w1=fbm(X*.42f+3,Y*.42f,4,11)-.5f,w2=fbm(X*.42f,Y*.42f+8,4,31)-.5f;float wob=w1*1.05f*(.4f+.05f*r);float lane;float a=arms(r,th,wob,&lane);float in=1/(1+expf(-(r-3.1f)*3.2f)),out=1/(1+expf((r-13.6f)*1.15f));
 float cb=cosf(.42f),sb=sinf(.42f),bx=X*cb+Y*sb,by=-X*sb+Y*cb;float bar=expf(-powf(sqrtf(bx*bx/(3.5f*3.5f)+by*by/(1.15f*1.15f)),1.9f));float bul=expf(-powf(sqrtf(bx*bx/(1.55f*1.55f)+by*by/(1.2f*1.2f)),1.05f));
 float disc=expf(-r/3.05f)*(1-.45f*expf(-powf((r-3.f)/1.f,2)));float fl=fbm(X*1.7f+w1*3,Y*1.7f+w2*3,6,51),fi=fbm(X*4.6f,Y*4.6f,5,71);
 q.arm=a*in*out;q.old=(1.05f*disc*(.72f+.55f*fl)+.95f*a*disc*in)*out+.80f*bar*(.8f+.3f*fl)+2.5f*bul;float cl=fmaxf(0,fbm(X*2.6f+w2*2,Y*2.6f,6,91)-.40f)*3.2f;q.yng=powf(a,1.35f)*in*out*expf(-r/7.2f)*(.30f+cl*cl*1.25f)*1.45f;
 float l=(lane+.24f)/(.17f+.012f*r);float ln=expf(-l*l)*in*out*fminf(1,a*2.2f);float f1=rdg(X*1.15f+w1*2.4f,Y*1.15f+w2*2.4f,7,111),f2=rdg(X*3.1f+w1*3,Y*3.1f+w2*3,6,131);float sgn=bx>0?1:-1;float yc=sgn*(.30f+.10f*bx*bx*.30f);float bl=expf(-powf((by-yc+.10f*(f1-.5f))/(.10f+.03f*fabsf(bx)),2))*expf(-powf(bx/2.7f,4))*(1-expf(-bx*bx/.20f)); // lanes along the bar
 q.tau=(2.5f*ln*(.25f+1.35f*f1)+1.30f*powf(f1,2.6f)*in*(.25f+1.1f*a)+.75f*powf(f2,2.8f)*in+1.15f*bl*(.25f+1.2f*f1))*out*(.55f+.9f*expf(-r/9));return q;}
int main(int n,char**v){int N=atoi(v[1]);const float L=17.2f;float*I=calloc(N*N*3,4);G*g=malloc(N*(size_t)N*sizeof(G));
 #pragma omp parallel for schedule(dynamic,8)
 for(int j=0;j<N;j++)for(int i=0;i<N;i++){float X=(i+.5f-N/2)/(N/2)*L,Y=(j+.5f-N/2)/(N/2)*L;if(X*X+Y*Y>L*L){g[j*N+i]=(G){0,0,0,0};continue;}G q=g[j*N+i]=gal(X,Y);float r=sqrtf(X*X+Y*Y);float w=expf(-r/4.2f);float o[3]={1,.74f+.05f*w,.48f+.06f*(1-w)},y[3]={.50f,.70f,1.12f},e[3]={.72f,1.f,1.42f};float fr=.34f; // a third of the light sits in front of the dust
  for(int c=0;c<3;c++)I[(j*N+i)*3+c]=.30f*q.old*o[c]*(fr+(1-fr)*expf(-q.tau*e[c]*1.35f))+.46f*q.yng*y[c]*(fr+(1-fr)*expf(-q.tau*e[c]));}
 float px=N/2/L; // px per kpc
 for(int s=0;s<1500;s++){float r=3+10.5f*sqrtf(R()),th=6.2831853f*R();float X=r*cosf(th),Y=r*sinf(th);int i=X*px+N/2,j=Y*px+N/2;G q=g[j*N+i];if(R()>powf(q.arm,3.2f)*1.2f*fminf(1,q.yng*7+.1f))continue; // pink hydrogen clouds strung along the arms
  float sz=(.045f+.11f*powf(R(),3))*px,b=(.10f+.42f*R()*R())*(.5f+.5f*expf(-r/8));int rr=sz*3.2f+1;for(int y=-rr;y<=rr;y++)for(int x=-rr;x<=rr;x++){int a=i+x,c=j+y;if(a<0||c<0||a>=N||c>=N)continue;float d=sqrtf(x*x+y*y)/sz;float f=.35f+1.3f*fbm(a*.09f,c*.09f,4,300+s%7);float m=b*expf(-d*d*.8f)*f*f;float*p=I+(c*N+a)*3;p[0]+=m*1.0f;p[1]+=m*.17f;p[2]+=m*.42f;}
  for(int k=0;k<5;k++){int a=i+(R()-.5f)*sz*2.4f,c=j+(R()-.5f)*sz*2.4f;if(a<1||c<1||a>=N-1||c>=N-1)continue;float m=.5f*R()*b*5;float*p=I+(c*N+a)*3;p[0]+=m*.6f;p[1]+=m*.78f;p[2]+=m*1.1f;}}
 for(int s=0;s<2600000;s++){float r=-3.9f*logf(R()*R()+1e-9f)*.62f,th=6.2831853f*R();if(r>15.5f)continue;float X=r*cosf(th),Y=r*sinf(th);float fx=X*px+N/2,fy=Y*px+N/2;int i=fx,j=fy;if(i<1||j<1||i>=N-2||j>=N-2)continue;G q=g[j*N+i];int yg=R()<q.yng*1.6f;if(!yg&&R()>.35f+q.arm*.4f)continue;float m=(yg?.020f:.0085f)*powf(R()+1e-5f,-1/1.45f);if(m>1.1f)m=1.1f;float c[3];bb(yg?9000+9000*R():3600+2300*R(),c);
  for(int k=0;k<3;k++)c[k]*=m*expf(-q.tau*(.5f+.3f*k)*R()*1.6f);float a=fx-i,b=fy-j;for(int k=0;k<3;k++){I[(j*N+i)*3+k]+=c[k]*(1-a)*(1-b);I[(j*N+i+1)*3+k]+=c[k]*a*(1-b);I[((j+1)*N+i)*3+k]+=c[k]*(1-a)*b;I[((j+1)*N+i+1)*3+k]+=c[k]*a*b;}}
 FILE*f=fopen(v[2],"wb");fwrite(I,4,N*(size_t)N*3,f);fclose(f);return 0;}
