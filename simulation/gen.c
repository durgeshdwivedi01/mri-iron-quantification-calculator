/* Pixel-level multi-echo GRE simulator. Reads conditions on stdin, writes float64 ROI signals.
   Line: seed reps L npix snr T2 n te1 dte ff field dphi hetero vesselfrac vesselT2 motion clip scale missing cplx
   dphi = linear intravoxel dephasing (Hz across voxel); hetero = CV of pixel R2*; motion = SD of a random multiplicative
   error on one random echo; clip = ceiling as fraction of S0 (0 none); scale = gain change after a random echo;
   missing = number of echoes set to NaN. cplx=1 also writes ROI-mean complex data (single combined channel). */
#include <stdio.h>
#include <stdlib.h>
#include <math.h>
#include <stdint.h>
static uint64_t S[4]; static inline uint64_t rl(uint64_t x,int k){return(x<<k)|(x>>(64-k));}
static uint64_t nx(void){uint64_t r=rl(S[1]*5,7)*9,t=S[1]<<17;S[2]^=S[0];S[3]^=S[1];S[1]^=S[2];S[0]^=S[3];S[2]^=t;S[3]=rl(S[3],45);return r;}
static void seed(uint64_t z){for(int i=0;i<4;i++){z+=0x9e3779b97f4a7c15ULL;uint64_t x=z;x=(x^(x>>30))*0xbf58476d1ce4e5b9ULL;x=(x^(x>>27))*0x94d049bb133111ebULL;S[i]=x^(x>>31);}}
static inline double U(void){return(nx()>>11)*0x1.0p-53;}
static int hv=0;static double sv;static inline double N(void){if(hv){hv=0;return sv;}double u,v,s;do{u=2*U()-1;v=2*U()-1;s=u*u+v*v;}while(s>=1||s==0);s=sqrt(-2*log(s)/s);sv=v*s;hv=1;return u*s;}
static double chi2(int k){/* sum of k squared normals */ if(k<4){double r=0;while(k--){double z=N();r+=z*z;}return r;} double d=k/2.0-1/3.0,c=1/sqrt(9*d);for(;;){double x=N(),v=1+c*x;if(v<=0)continue;v=v*v*v;double u=U();if(log(u)<0.5*x*x+d-d*v+d*log(v))return 2*d*v;}}
int main(void){double seedv;int reps,L,np,n,miss,cx;double snr,T2,te1,dte,ff,B,dphi,het,vf,vT,mot,clip,scl;
 static const double ppm[6]={5.3,4.2,2.75,2.1,1.3,0.9},am[6]={.047,.039,.006,.120,.700,.088};
 while(scanf("%lf %d %d %d %lf %lf %d %lf %lf %lf %lf %lf %lf %lf %lf %lf %lf %lf %d %d",&seedv,&reps,&L,&np,&snr,&T2,&n,&te1,&dte,&ff,&B,&dphi,&het,&vf,&vT,&mot,&clip,&scl,&miss,&cx)==20){
  seed((uint64_t)seedv);hv=0;double S0=1000,sg=S0/snr,out[32],cr[32],ci[32],fr[32],fi[32],te[32],D[32];
  for(int j=0;j<n;j++){te[j]=te1+j*dte;fr[j]=1-ff;fi[j]=0;for(int p=0;p<6;p++){double w=2*M_PI*(ppm[p]-4.7)*42.577*B*1e-3*te[j];fr[j]+=ff*am[p]*cos(w);fi[j]+=ff*am[p]*sin(w);}double x=M_PI*dphi*te[j]*1e-3;D[j]=x>1e-9?fabs(sin(x)/x):1;}
  double sl=het>0?sqrt(log(1+het*het)):0;
  for(int r=0;r<reps;r++){for(int j=0;j<n;j++)out[j]=cr[j]=ci[j]=0;
   int nv=(int)floor(vf*np+U());
   for(int i=0;i<np;i++){double t=i<nv?vT:T2;if(het>0&&i>=nv)t=T2/exp(sl*N()-sl*sl/2);
    double e=exp(-te1/t),q=exp(-dte/t);for(int j=0;j<n;j++,e*=q){double a=S0*e*D[j],x,y;if(i<nv){x=a;y=0;}else{x=a*fr[j];y=a*fi[j];}
      double m0=cx?0:sqrt(x*x+y*y);
      if(cx){double p=x+sg*N(),u=y+sg*N();cr[j]+=p;ci[j]+=u;out[j]+=sqrt(p*p+u*u);}
      else{double p=m0+sg*N();out[j]+=sqrt(p*p+sg*sg*chi2(2*L-1));}}}
   int je=(int)(U()*n);double g=1+mot*N();int js=1+(int)(U()*(n-1));
   for(int j=0;j<n;j++){out[j]/=np;cr[j]/=np;ci[j]/=np;if(mot>0&&j==je)out[j]*=g<0.05?0.05:g;if(scl>0&&j>=js)out[j]*=scl;if(clip>0&&out[j]>clip*S0)out[j]=clip*S0;}
   for(int k=0;k<miss;k++)out[(int)(U()*n)]=NAN;
   fwrite(out,8,n,stdout);if(cx){fwrite(cr,8,n,stdout);fwrite(ci,8,n,stdout);}}}
 return 0;}
