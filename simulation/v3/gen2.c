/* Second simulator, written separately from ../gen.c with different physics, to test robustness.
   Differences: spatially correlated pixels (2x2 blocks partly shared), clipping of single pixels at the scanner ceiling, 12-bit rounding,
   muscle at the ROI edge, gamma-distributed iron, Gaussian field spread as well as a linear gradient, fat with its own R2*, slow drift,
   uneven coil noise, first-echo loss. Line: seed npix snr T2 n te1 dte L B  ff gsd grad vf vT mus het clip drift lossy evar   (one scan per line) */
#include <stdio.h>
#include <stdlib.h>
#include <math.h>
#include <stdint.h>
static uint64_t s; static double U(void){s+=0x9E3779B97F4A7C15ULL;uint64_t z=s;z=(z^(z>>30))*0xBF58476D1CE4E5B9ULL;z=(z^(z>>27))*0x94D049BB133111EBULL;z^=z>>31;return ((z>>11)+0.5)/9007199254740992.0;}
static double N(void){return sqrt(-2*log(U()))*cos(6.283185307179586*U());}
static double gam(double k){if(k<1)return gam(k+1)*pow(U(),1/k);double d=k-1./3,c=1/sqrt(9*d);for(;;){double x=N(),v=1+c*x;if(v<=0)continue;v=v*v*v;if(log(U())<.5*x*x+d-d*v+d*log(v))return d*v;}}
int main(void){double sd,snr,T2,te1,dte,B,ff,gsd,grad,vf,vT,mus,het,clip,drift,lossy,evar;int np,n,L;
 static const double pp[6]={-3.80,-3.40,-2.60,-1.94,-0.39,0.60},aa[6]={.087,.693,.128,.004,.039,.048}; /* Ren/Yu-type six-peak liver fat model, relative to water */
 while(scanf("%lf %d %lf %lf %d %lf %lf %d %lf %lf %lf %lf %lf %lf %lf %lf %lf %lf %lf %lf",&sd,&np,&snr,&T2,&n,&te1,&dte,&L,&B,&ff,&gsd,&grad,&vf,&vT,&mus,&het,&clip,&drift,&lossy,&evar)==20){
  s=(uint64_t)sd*2654435761ULL+12345;double A=1200,sg=A/snr,o[32]={0},scale=4095/(A*(clip>0?clip:3));int nb=(np+3)/4;
  double *pr=malloc(sizeof(double)*32*2*16);
  for(int i=0;i<np;i++){double T=T2;int kind=0;double u=U();if(u<vf){T=vT;kind=1;}else if(u<vf+mus){T=(B>2?25:35);kind=2;}else if(het>0){double k=1/(het*het);T=T2/(gam(k)/k);}
   double prox=1+.15*N()*(L>1);if(prox<.4)prox=.4;double S0=A*(kind==2?.8:kind==1?1.1:1)*(1+.05*N());int fresh=i%4==0;
   for(int j=0;j<n;j++){double t=te1+j*dte,x,y,w=2*M_PI*42.577*B*1e-3,d=1;if(gsd>0){double q=2*M_PI*gsd*t*1e-3;d*=exp(-q*q/2);}if(grad>0){double q=M_PI*grad*t*1e-3;d*=q>1e-9?fabs(sin(q)/q):1;}
    double e=exp(-t/T);x=e;y=0;if(kind==0&&ff>0){double a=0,b=0;for(int p=0;p<6;p++){a+=aa[p]*cos(w*pp[p]*t);b+=aa[p]*sin(w*pp[p]*t);}double ef=exp(-t*(1/T+0.02));x=(1-ff)*e+ff*a*ef;y=ff*b*ef;}
    x*=S0*d*(1+drift*j/(double)n);y*=S0*d*(1+drift*j/(double)n);if(lossy>0&&j==0){x*=lossy;y*=lossy;}
    double m=0;for(int c=0;c<L;c++){double *q=pr+(j*16+c)*2;double z1=N(),z2=N();if(fresh){q[0]=z1;q[1]=z2;}double r1=.6*q[0]+.8*z1,r2=.6*q[1]+.8*z2;if(fresh){r1=z1;r2=z2;}double g=1/sqrt((double)L),a=x*g+sg*prox*r1,b=y*g+sg*prox*r2;m+=a*a+b*b;}
    double v=floor(sqrt(m)*scale+.5);if(v>4095)v=4095;o[j]+=v;}}
  if(evar>0)for(int j=0;j<n;j++)o[j]*=1+evar*N(); /* echo-to-echo variation: breathing, flow, gradient effects */
  for(int j=0;j<n;j++)o[j]=floor(o[j]/np*100+.5)/100;fwrite(o,8,n,stdout);free(pr);}
 return 0;}
