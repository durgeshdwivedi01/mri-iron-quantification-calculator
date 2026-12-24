"""python plots.py evaluated.jsonl outdir : figures for the version 3 report."""
import sys,os,numpy as np,matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
sys.path.insert(0,os.path.dirname(__file__));from score import load
d=load(sys.argv[1]);o=sys.argv[2];os.makedirs(o,exist_ok=True);R=1000/d['T2'];c=d.k=='clean';C={'v2':'#c2571a','v3':'#0b7285'};N={'v2':'Version 2.0.0','v3':'Auto 3.1'}
plt.rcParams.update({'font.family':['Inter','DejaVu Sans'],'font.size':11,'axes.spines.top':False,'axes.spines.right':False,'axes.titlesize':12.5})
rep={m:(d[m+'_q']<2)&(d[m+'_r']>0) for m in C};err={m:100*(d[m+'_r']/R-1) for m in C};B=np.geomspace(.3,50,17);X=np.sqrt(B[1:]*B[:-1])
f,a=plt.subplots(1,2,figsize=(11,4.2))
for m in C:
    y=[];l=[];h=[];g=[]
    for i in range(16):
        z=c&(d['T2']>=B[i])&(d['T2']<B[i+1]);e=err[m][z&rep[m]];ok=len(e)>=40;y.append(np.median(e) if ok else np.nan);l.append(np.percentile(e,5) if ok else np.nan);h.append(np.percentile(e,95) if ok else np.nan);g.append(100*rep[m][z].mean())
    a[0].plot(X,y,'o-',color=C[m],label=N[m],ms=5);a[0].fill_between(X,l,h,color=C[m],alpha=.18,lw=0);a[1].plot(X,g,'o-',color=C[m],ms=5,label=N[m])
a[0].axhline(0,color='#333',lw=.8);a[0].set_title('Error of reported results (median, 5–95% band)');a[0].set_ylabel('R2* error (%)');a[1].set_title('How often a result is given');a[1].set_ylabel('Scans given a result (%)');a[1].set_ylim(0,102)
for q in a:q.set_xscale('log');q.set_xticks([.3,.5,1,2,5,10,20,50],['0.3','0.5','1','2','5','10','20','50']);q.set_xlabel('True T2* (ms)');q.minorticks_off()
a[0].legend(frameon=False,loc='lower right');f.tight_layout();f.savefig(o+'/accuracy.png',dpi=140);plt.close(f)
f,a=plt.subplots(1,3,figsize=(12,3.9),sharey=True);S=np.geomspace(5,200,10);xs=np.sqrt(S[1:]*S[:-1])
for q,(lo,hi) in zip(a,((1,2.5),(2.5,8),(8,50))):
    for m in C:
        y=[];p=[]
        for i in range(9):
            e=err[m][c&rep[m]&(d['T2']>=lo)&(d['T2']<hi)&(d.snr>=S[i])&(d.snr<S[i+1])];ok=len(e)>=30;y.append(np.median(e) if ok else np.nan);p.append(np.percentile(abs(e),95) if ok else np.nan)
        q.plot(xs,y,'o-',color=C[m],ms=5,label=N[m]);q.plot(xs,-np.array(p),':',color=C[m])
    q.axhline(0,color='#333',lw=.8);q.set_xscale('log');q.set_xticks([5,10,20,50,100,200],['5','10','20','50','100','200']);q.minorticks_off();q.set_title(f'T2* {lo:g}–{hi} ms');q.set_xlabel('Pixel SNR at TE = 0');q.set_ylim(-70,8)
a[0].set_ylabel('R2* error (%)');a[2].legend(frameon=False,loc='lower right');f.text(.5,.005,'Solid: median error. Dotted: minus the 95th percentile of absolute error.',ha='center',fontsize=9.5);f.tight_layout(rect=(0,.04,1,1));f.savefig(o+'/bias_vs_snr.png',dpi=140);plt.close(f)
G=['Normal','Borderline','Mild','Moderate','Severe'];f,a=plt.subplots(1,2,figsize=(12,4.6))
for q,m in zip(a,C):
    M=np.zeros((5,6))
    for i in range(5):
        z=d.g0==i;n=z.sum();M[i]=[100*(z&rep[m]&(d[m+'_g']==j)).sum()/n for j in range(5)]+[100*(z&~rep[m]).sum()/n]
    q.imshow(np.sqrt(M),cmap='Blues',vmin=0,vmax=10,aspect='auto');[q.text(j,i,f'{M[i,j]:.1f}' if M[i,j]>=.05 or M[i,j]==0 else f'{M[i,j]:.2f}',ha='center',va='center',color='white' if M[i,j]>45 else '#14181b') for i in range(5) for j in range(6)];q.set_xticks(range(6),G+['No grade'],rotation=25,ha='right');q.set_yticks(range(5),G);q.set_xlabel('Shown');q.set_ylabel('True');q.set_title(N[m]+' (% of each true grade)');q.spines[:].set_visible(False)
f.tight_layout();f.savefig(o+'/confusion.png',dpi=140);plt.close(f)
K=[k for k in('vessel','b0','gain','patchy','clipped','fat','missing','motion','clean') if (d.k==k).sum()>50];NM=dict(vessel='Vessel in ROI',b0='Uneven field',gain='Gain step',patchy='Patchy iron',clipped='Clipped signal',fat='Fat',missing='Missing echoes',motion='Motion',clean='No fault');f,q=plt.subplots(figsize=(9,4.4));y=np.arange(len(K))[::-1]
for s,m in((.19,'v2'),(-.19,'v3')):
    v=[100*(err[m].abs()>20)[rep[m]&(d.k==k)].mean() for k in K];q.barh(y+s,v,.36,color=C[m],label=N[m]);[q.text(x+.5,t+s,f'{x:.0f}%' if x>=1 else f'{x:.1f}%',va='center',fontsize=9.5) for x,t in zip(v,y)]
q.set_yticks(y,[NM[k] for k in K]);q.set_xlabel('Reported results with R2* wrong by more than 20% (%)');q.set_title('Effect of each fault');q.legend(frameon=False,loc='lower right');f.tight_layout();f.savefig(o+'/faults.png',dpi=140);plt.close(f)
f,a=plt.subplots(1,2,figsize=(12,4.2),sharey=True);rng=np.random.default_rng(1)
import subprocess
def lic(r,B):
    r15=np.where(B==1.5,r,(r+11)/2);return 31.94*(1000/r15)**-1.014
for q,m in zip(a,C):
    z=rep[m];t=lic(R[z],d.B[z]);e=lic(d[m+'_r'][z],d.B[z]);x=(t+e)/2;y=100*(e-t)/x;i=rng.choice(len(x),4000,replace=False);q.scatter(np.asarray(x)[i],np.asarray(y)[i],s=6,alpha=.35,color=C[m],lw=0);p=np.percentile(y,[2.5,50,97.5]);[q.axhline(v,color='#333',ls='--' if v!=p[1] else '-',lw=.9) for v in p];q.set_xscale('log');q.set_xlim(.5,60);q.set_ylim(-125,60);q.set_xticks([.5,1,2,5,10,20,50],['0.5','1','2','5','10','20','50']);q.minorticks_off();q.set_title(f'{N[m]}: middle 95% from {p[0]:.0f}% to {p[2]:+.0f}%'.replace('-','−'));q.set_xlabel('Mean of true and estimated LIC (mg/g)')
a[0].set_ylabel('LIC difference (% of mean)');f.tight_layout();f.savefig(o+'/bland_altman.png',dpi=140);plt.close(f)
