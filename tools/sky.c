// Milky Way sky: unresolved starlight + dust extinction (with reddening) + ~200k resolved stars with a camera PSF.
// gcc -O3 -march=native -ffast-math sky.c -o sky -lm ; ./sky W H scale out.f32   (scale = px per panel unit, origin at panel x=-35,y=-15)
#include <stdio.h>
#include <stdlib.h>
#include <math.h>
#include <stdint.h>
static uint32_t h2(int x,int y,int s){uint32_t h=x*374761393u+y*668265263u+s*2246822519u;h=(h^(h>>13))*1274126177u;return h^(h>>16);}
static float vn(float x,float y,int s){int i=floorf(x),j=floorf(y);float f=x-i,g=y-j;f=f*f*f*(f*(f*6-15)+10);g=g*g*g*(g*(g*6-15)+10);
 float a=h2(i,j,s)/4294967296.f,b=h2(i+1,j,s)/4294967296.f,c=h2(i,j+1,s)/4294967296.f,d=h2(i+1,j+1,s)/4294967296.f;return a+(b-a)*f+(c-a)*g+(a-b-c+d)*f*g;}
static float fbm(float x,float y,int o,int s){float a=.5,r=0,n=0;for(int i=0;i<o;i++){r+=a*vn(x,y,s+i);n+=a;a*=.52;float t=x*1.62f-y*1.18f;y=x*1.18f+y*1.62f;x=t;}return r/n;}
static float ridge(float x,float y,int o,int s){float a=.5,r=0,n=0,w=1;for(int i=0;i<o;i++){float v=1-fabsf(2*vn(x,y,s+i)-1);v*=v;r+=a*v*w;n+=a;w=v*1.4f>1?1:v*1.4f;a*=.55;float t=x*1.66f-y*1.12f;y=x*1.12f+y*1.66f;x=t;}return r/n;}
static uint64_t S=88172645463325252ull;static float R(){S^=S<<13;S^=S>>7;S^=S<<17;return (S>>40)/16777216.f;}
static float G(){return sqrtf(-2*logf(R()+1e-7f))*cosf(6.2831853f*R());}
static void bb(float T,float*c){ // blackbody tint, approx linear RGB
 float t=T/6500;c[0]=t<1?1:powf(t,-.95f);c[1]=t<1?powf(t,.62f):powf(t,-.42f);c[2]=t<1?powf(t,1.75f):1;}
int main(int n,char**v){int W=atoi(v[1]),H=atoi(v[2]);float k=atof(v[3]);float*I=calloc(W*H*3,4),*D=calloc(W*H,4),*T=calloc(W*H,4);
 // band axis through the core, leaning right going up
 float cx=672,cy=372,ax=.262f,ay=-.965f;
 #pragma omp parallel for schedule(dynamic,8)
 for(int j=0;j<H;j++)for(int i=0;i<W;i++){float x=i/k-35,y=j/k-15,u=(x-cx)*ax+(y-cy)*ay,q=(x-cx)*-ay+(y-cy)*ax; // u along, q across
  float wx=(fbm(x*.008f,y*.008f,5,11)-.5f)*70,wy=(fbm(x*.008f+9,y*.008f+4,5,31)-.5f)*70; float qq=q+wx*.45f,uu=u+wy*.4f;
  float hz=78+.05f*fabsf(u); float band=expf(-powf(fabsf(qq)/hz,1.55f))*(.60f+.40f*expf(-u*u/(2*260.f*260))); float bulge=1.55f*expf(-powf(sqrtf(u*u/(125.f*125)+q*q/(88.f*88)),1.25f)); float halo=.13f*expf(-fabsf(q)/230);
  float patch=.62f+.85f*fbm(x*.021f+3,y*.021f,6,51); float dens=(band+bulge)*patch+halo*(.7f+.6f*fbm(x*.01f,y*.01f,4,71));
  // dust: rift along the plane plus filaments peeling off it
  float rift=expf(-powf((qq-10-16*sinf(uu*.013f))/27,2))*(.45f+.95f*fbm(uu*.012f+5,qq*.03f,5,91)); float fil=ridge(x*.0125f+wx*.012f,y*.0125f+wy*.012f,7,111); float fil2=ridge(x*.034f+wx*.02f,y*.034f+wy*.02f,6,131);
  float cover=expf(-powf(fabsf(q-4)/98,2)); float tau=2.5f*rift*(.45f+1.1f*fil)+cover*(2.6f*powf(fil,2.3f)+1.15f*powf(fil2,2.4f)); tau*=.62f+.75f*fbm(x*.006f+7,y*.006f,3,151);
  D[j*W+i]=dens;T[j*W+i]=tau; float warm=expf(-(u*u/(190.f*190)+q*q/(120.f*120)));
  float base[3]={.80f+.24f*warm,.78f+.02f*warm,.92f-.36f*warm}; float e[3]={.62f,1.f,1.5f}; float glow[3]={.020f,.021f,.040f};
  for(int c=0;c<3;c++)I[(j*W+i)*3+c]=glow[c]*(.8f+.5f*fbm(x*.004f,y*.004f,3,171))+.36f*dens*base[c]*expf(-tau*e[c])+.012f*tau*cover*(c==0?1.1f:c==1?.62f:.5f)*expf(-tau*.5f);}
 // emission nebulae sitting near the plane
 float neb[9][4]={{655,318,13,1},{701,352,9,.8},{690,262,8,.7},{724,214,11,.9},{640,398,8,.55},{733,150,7,.6},{704,300,5,.6},{752,96,9,.55},{676,236,5,.4}};
 for(int m=0;m<9;m++)for(int j=0;j<H;j++)for(int i=0;i<W;i++){float x=i/k-35-neb[m][0],y=j/k-15-neb[m][1];float r=sqrtf(x*x+y*y)/neb[m][2];if(r>4)continue;float f=ridge(x*.09f+m*7,y*.09f+m*3,5,200+m);float a=neb[m][3]*expf(-r*1.15f)*(.35f+1.5f*f*f)*expf(-T[j*W+i]*.45f);I[(j*W+i)*3]+=.40f*a;I[(j*W+i)*3+1]+=.085f*a;I[(j*W+i)*3+2]+=.20f*a;}
 // resolved stars
 int N=230000;for(int s=0;s<N;s++){float x=R()*W,y=R()*H;int p=(int)y*W+(int)x;float ex=expf(-T[p]*1.05f);float pr=(.050f+.95f*D[p]*ex);if(R()>pr)continue;
  float m=.0052f*powf(R()+1e-6f,-1/1.28f);if(m>5)m=5; float TT=R()<.62f?3600+1900*R():6200+9000*R()*R();float c[3];bb(TT,c); c[0]*=expf(-T[p]*.12f);c[1]*=expf(-T[p]*.26f);c[2]*=expf(-T[p]*.42f);
  float sg=k*.40f,rr=m>.4f?k*5:k*2.2f;int r0=(int)rr+1;for(int j=-r0;j<=r0;j++)for(int i=-r0;i<=r0;i++){int X=(int)x+i,Y=(int)y+j;if(X<0||Y<0||X>=W||Y>=H)continue;float dx=X+.5f-x,dy=Y+.5f-y,d2=dx*dx+dy*dy;float a=m*(expf(-d2/(2*sg*sg))+.018f*expf(-sqrtf(d2)/(k*1.5f)));for(int q=0;q<3;q++)I[(Y*W+X)*3+q]+=a*c[q]*2.1f;}}
 FILE*f=fopen(v[4],"wb");fwrite(I,4,W*H*3,f);fclose(f);return 0;}
