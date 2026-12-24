import json,numpy as np,matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
plt.rcParams.update({'font.size':11,'axes.spines.top':False,'axes.spines.right':False,'figure.dpi':130});C1,C2='#c2571a','#0b7285'
D=[json.loads(l) for l in open('/tmp/sim/held.jsonl')];col=lambda i:np.array([np.nan if d[i] is None else d[i] for d in D],float);k=np.array([d[0] for d in D]);B,T,te1,dte,n,snr,us,L0,g0=[col(i) for i in(1,2,3,4,5,6,9,10,11)];R=1000/T;cl=k=='clean'
V={'Version 2.0.0':(col(12),col(13),col(14),col(15),C1),'Prototype Auto':(col(16),col(17),col(18),col(19),C2)};O='simulation/figures/'
bins=np.geomspace(.3,50,17);mid=np.sqrt(bins[1:]*bins[:-1])
f,ax=plt.subplots(1,2,figsize=(12,4.4))
for nm,(r,h,q,g,c) in V.items():
    e=100*(r/R-1);rep=(q<2)&(r>0)&cl;md=[];lo=[];hi=[];fr=[]
    for a,b in zip(bins,bins[1:]):
        m=rep&(T>=a)&(T<b);x=e[m];ok=len(x)>30;md.append(np.median(x) if ok else np.nan);lo.append(np.quantile(x,.05) if ok else np.nan);hi.append(np.quantile(x,.95) if ok else np.nan);w=cl&(T>=a)&(T<b);fr.append(100*rep[w].mean())
    ax[0].plot(mid,md,'o-',color=c,label=nm);ax[0].fill_between(mid,lo,hi,color=c,alpha=.15);ax[1].plot(mid,fr,'o-',color=c,label=nm)
ax[0].axhline(0,color='k',lw=.7);ax[0].set(xscale='log',xlabel='True T2* (ms)',ylabel='R2* error (%)',title='Accuracy of reported results (median, 5–95% band)',ylim=(-70,60));ax[1].set(xscale='log',xlabel='True T2* (ms)',ylabel='Scans given a result (%)',title='How often a result is given',ylim=(0,100));ax[0].legend(frameon=False)
for a in ax:a.set_xticks([.3,.5,1,2,5,10,20,50]);a.set_xticklabels(['0.3','0.5','1','2','5','10','20','50'])
plt.tight_layout();plt.savefig(O+'accuracy_vs_t2star.png');plt.close()
f,ax=plt.subplots(1,2,figsize=(12,4.4),sharey=True)
for a,(nm,(r,h,q,g,c)) in zip(ax,V.items()):
    m=np.flatnonzero((q<2)&(r>0)&cl);LL=np.array([d[10] or np.nan for d in D],float);sc=lambda x,b:31.94*(1000/np.where(b>2,(x+11)/2,x))**-1.014;est=sc(r[m],B[m]);tr=LL[m];d=est-tr;p=np.random.default_rng(1).choice(len(m),4000,False);rel=100*d/((est+tr)/2);a.scatter(((est+tr)/2)[p],rel[p],s=4,alpha=.25,color=c);b,s=np.median(rel),np.quantile(rel,[.025,.975])
    for y in(b,*s):a.axhline(y,color='k',lw=.8,ls='--');a.text(60,y,f'{y:.0f}%',va='bottom',ha='right',fontsize=9)
    a.set(xscale='log',xlabel='Mean of true and estimated LIC (mg/g)',title=nm+f' (n = {len(m):,})',ylim=(-120,80),xlim=(.5,62))
ax[0].set_ylabel('LIC difference (% of mean)');plt.tight_layout();plt.savefig(O+'bland_altman_lic.png');plt.close()
f,ax=plt.subplots(1,2,figsize=(12,5));lab=['Normal','Borderline','Mild','Moderate','Severe']
for a,(nm,(r,h,q,g,c)) in zip(ax,V.items()):
    M=np.zeros((5,6))
    for i in range(5):
        w=g0==i;rep=(q<2)&(r>0)
        for j in range(5):M[i,j]=(w&rep&(g==j)).sum()
        M[i,5]=(w&~rep).sum()
    Pm=100*M/M.sum(1,keepdims=True);a.imshow(Pm,cmap='Blues',vmin=0,vmax=100,aspect='auto')
    for i in range(5):
        for j in range(6):a.text(j,i,f'{Pm[i,j]:.1f}',ha='center',va='center',color='white' if Pm[i,j]>55 else 'black',fontsize=10)
    a.set_xticks(range(6),lab+['No grade'],rotation=30,ha='right');a.set_yticks(range(5),lab);a.set(title=nm+' (% of each true grade)',xlabel='Shown',ylabel='True')
plt.tight_layout();plt.savefig(O+'confusion.png');plt.close()
sb=np.geomspace(5,200,9);sm=np.sqrt(sb[1:]*sb[:-1]);f,ax=plt.subplots(1,3,figsize=(13,4),sharey=True)
for a,(lo,hi) in zip(ax,((1,2.5),(2.5,8),(8,50))):
    for nm,(r,h,q,g,c) in V.items():
        e=100*(r/R-1);rep=(q<2)&(r>0)&cl&(T>=lo)&(T<hi);md=[(lambda x:(np.median(x),np.quantile(np.abs(x),.9)) if len(x)>30 else(np.nan,np.nan))(e[rep&(snr>=x0)&(snr<x1)]) for x0,x1 in zip(sb,sb[1:])];a.plot(sm,[x[0] for x in md],'o-',color=c,label=nm);a.plot(sm,[-x[1] for x in md],':',color=c)
    a.axhline(0,color='k',lw=.7);a.set(xscale='log',xlabel='Pixel SNR at TE = 0',title=f'T2* {lo}–{hi} ms');a.set_xticks([5,10,20,50,100,200]);a.set_xticklabels([5,10,20,50,100,200]);a.minorticks_off()
ax[0].set(ylabel='R2* error (%)',ylim=(-70,15));ax[0].legend(frameon=False,fontsize=9);f.text(.5,.0,'Solid: median error. Dotted: minus the 90th percentile of absolute error.',ha='center',fontsize=9);plt.tight_layout(rect=(0,.03,1,1));plt.savefig(O+'bias_vs_snr.png');plt.close()
# where reliable: by first TE / T2*, clean
print('reported & |e|<=20% share of all clean scans by TE1/T2* and dTE/T2*')
r,h,q=col(16),col(17),col(18);x=te1/T;ok=(q<2)&(np.abs(r/R-1)<=.2)
for a,b in((0,.1),(.1,.25),(.25,.5),(.5,.75),(.75,1),(1,1.5),(1.5,9)):
    m=cl&(snr>=20)&(x>=a)&(x<b);v=V['Version 2.0.0'];print(f'TE1/T2* {a}-{b}: n {m.sum()}, prototype given {100*(q[m]<2).mean():.0f}% right among given {100*ok[m].sum()/max(1,(q[m]<2).sum()):.1f}% | v2 given {100*(v[2][m]<2).mean():.0f}% right {100*((v[2][m]<2)&(np.abs(v[0][m]/R[m]-1)<=.2)).sum()/max(1,(v[2][m]<2).sum()):.1f}%')
for nm,(r,h,q,g,c) in V.items():
    fn=(g0>=2)&(q<2)&(g==0);print(nm,'false normal by type',{z:(int((fn&(k==z)).sum()),round(100*(fn&(k==z)).sum()/((g0>=2)&(k==z)).sum(),2)) for z in np.unique(k)},'with T2*<TE1:',int((fn&(T<te1)).sum()),'labeled Acceptable:',int((fn&(q==0)).sum()))
    for b in(1.5,2.89,3):m=(B==b)&cl&(q<2);print('  field',b,'grade wrong % clean',round(100*(g[m]!=g0[m]).mean(),2),'>20%',round(100*(np.abs(r[m]/R[m]-1)>.2).mean(),2))
import collections;w=cl&(us>=5)&(snr>=20)&(q==2);print('A4 rejects',collections.Counter(f for i in np.flatnonzero(w) for f in D[i][22].split()))
