import json,numpy as np,matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
plt.rcParams.update({'font.size':10.5,'axes.spines.top':False,'axes.spines.right':False,'figure.dpi':130});S='/tmp/sim/';O='simulation/figures/'
C=json.load(open(S+'dev.json'));X=np.concatenate([np.fromfile(S+f'dev{i}.bin',dtype='f4').reshape(-1,26) for i in(0,1)]);X=X[np.argsort(X[:,0],kind='stable')];nC=len(C);assert len(X)==nC*1000;X=X.reshape(nC,1000,26)
A=lambda k,d=None:np.array([c.get(k,d) for c in C]);T=A('T2').astype(float);st=A('study');snr=A('snr');L=A('L');npx=A('np');pr=A('proto','');R=1000/T
M={'Exponential, all echoes':4,'Log-linear, all':5,'Weighted log-linear':6,'Truncated (2 × plateau)':12,'Expert echoes, exponential':14,'Expert echoes, log-linear':15,'Constant offset':7,'Second moment, free':8,'Second moment, plateau fixed':9,'First moment, plateau fixed':10,'ADAPTS-like':16,'He rule, corrected':17}
def sm(mask,j):
    e=X[mask][:,:,j]/R[mask][:,None]-1;ok=np.isfinite(e);a=e[ok];return dict(fail=100*(1-ok.mean()),bias=100*np.median(a),sd=100*np.std(np.clip(a,-1,3)),rmse=100*np.sqrt(np.mean(np.clip(a,-1,3)**2)),p90=100*np.quantile(np.abs(a),.9),bad=100*(np.abs(a)>.2).mean()) if ok.any() else None
core=st=='core';short=np.array([p[0] in 'BCDEG' for p in np.where(pr=='','Z',pr)])
regs={'T2* 0.7–1.5 ms, SNR 20–200':core&short&(T>=.7)&(T<=1.5)&(snr>=20),'T2* 2–4 ms, SNR 20–200':core&short&(T>=2)&(T<=4)&(snr>=20),'T2* 6–30 ms, SNR 20–200':core&short&(T>=6)&(T<=30)&(snr>=20),'T2* 2–4 ms, SNR 5–10':core&short&(T>=2)&(T<=4)&(snr<20),'T2* 6–30 ms, SNR 5–10':core&short&(T>=6)&(T<=30)&(snr<20)}
md='| Model | '+' | '.join(regs)+' |\n|---|'+'---|'*len(regs)+'\n'
for m,j in M.items():
    r=[sm(k,j) for k in regs.values()];md+=f'| {m} | '+' | '.join(f"{x['bias']:+.1f} / {x['p90']:.0f} / {x['fail']:.0f}" for x in r)+' |\n'
open(S+'grid.md','w').write(md);print(md)
print('SD and RMSE (%), T2* 2-4 SNR>=20');[print(m,{a:round(b,1) for a,b in sm(regs['T2* 2–4 ms, SNR 20–200'],j).items()}) for m,j in M.items()]
f,ax=plt.subplots(1,2,figsize=(13,5),sharey=True);cs=plt.cm.tab10.colors;pick=['Exponential, all echoes','Log-linear, all','Constant offset','Truncated (2 × plateau)','Second moment, plateau fixed','Second moment, free']
TT=np.unique(T[core])
for a,s in zip(ax,(20,100)):
    for i,m in enumerate(pick):
        y=[(lambda q:q['bias'] if q and q['fail']<50 else np.nan)(sm(core&(pr=='D 1.2/.93x16')&(snr==s)&(npx==20)&(L==1)&(T==t),M[m])) for t in TT];a.plot(TT,y,'o-',color=cs[i],label=m)
    a.axhspan(-10,10,color='#0001');a.axhline(0,color='k',lw=.7);a.set(xscale='log',ylim=(-100,80),xlabel='True T2* (ms)',title=f'First echo 1.2 ms, spacing 0.93 ms, 16 echoes, SNR {s}');a.set_xticks([.3,.5,1,2,5,10,20,50],['0.3','0.5','1','2','5','10','20','50'])
ax[0].set_ylabel('Median R2* error (%)');ax[1].legend(frameon=False,fontsize=9);plt.tight_layout();plt.savefig(O+'models_vs_t2star.png');plt.close()
a1=[.5,.75,1,1.25,1.5,2];b1=[.3,.5,.7,1,1.5,2];te1=A('te1');dte=A('dte');f,ax=plt.subplots(2,4,figsize=(14,6.6))
for q,t in enumerate((.7,1,1.5,3)):
    for row,(j,nm) in enumerate(((1,'Version 2.0.0'),(9,'Second moment, plateau fixed'))):
        Z=np.array([[sm((st=='te')&(T==t)&(te1==x)&(dte==y),j) for x in a1] for y in b1]);Z=np.array([[z['p90'] if z and z['fail']<50 else 100 for z in r] for r in Z]);a=ax[row,q];im=a.imshow(np.minimum(Z,60),cmap='RdYlGn_r',vmin=0,vmax=40,origin='lower',aspect='auto')
        for y in range(6):
            for x in range(6):a.text(x,y,'>60' if Z[y,x]>60 else f'{Z[y,x]:.0f}',ha='center',va='center',fontsize=9)
        a.set_xticks(range(6),a1);a.set_yticks(range(6),b1);a.set_title(f'{nm}\nT2* {t} ms',fontsize=10)
        if row:a.set_xlabel('First TE (ms)')
        if q==0:a.set_ylabel('Echo spacing (ms)')
f.suptitle('90th percentile of R2* error (%), 12 echoes, SNR 50, before quality control',fontsize=12);plt.tight_layout();plt.savefig(O+'te_heatmap.png');plt.close()
f,ax=plt.subplots(1,3,figsize=(13,4),sharey=True)
for a,t in zip(ax,(1.2,3,13)):
    k=core&(pr=='D 1.2/.93x16')&(snr==20)&(npx==20)&(L==1)&(T==t);d=[np.clip(100*((lambda e:e[np.isfinite(e)])(X[k][:,:,M[m]].ravel()/R[k][0])-1),-100,150) for m in pick];a.violinplot([x if len(x)>5 else np.zeros(6) for x in d],showmedians=True,vert=False);a.axvline(0,color='k',lw=.7);a.set(title=f'T2* {t} ms, SNR 20',xlabel='R2* error (%)',xlim=(-100,150))
ax[0].set_yticks(range(1,7),pick);plt.tight_layout();plt.savefig(O+'error_distributions.png');plt.close()
print('\nartifact study, SNR50 T2* 1.5..25: median bias / p90 : v2 | mono | trunc | quad | offset');kd=A('kind','')
for z in dict.fromkeys(kd[st=='artifact']):print('%-12s'%z,' | '.join('%+.0f/%.0f'%(q['bias'],q['p90']) for q in(sm((st=='artifact')&(kd==z),j) for j in(1,4,12,9,7))))
ff=A('ff',0);B=A('B',3);print('\nfat, exponential all: bias/p90 (T2* 3-25)')
for b in(1.5,3):print(b,[(f_,'%+.0f/%.0f'%((lambda q:(q['bias'],q['p90']))(sm((st=='fat')&(B==b)&(ff==f_)&(T>=3),4)))) for f_ in(0,.05,.1,.2,.3)])
dp=A('dphi',0);print('b0 dephasing Hz: bias by T2*',{(d,t):round(sm((st=='b0')&(dp==d)&(T==t),4)['bias'],1) for d in(0,20,50,100) for t in(1.5,4,10,25)})
n=A('n');print('\nechoes used available -> p90 quad / trunc by usable count (core, plateau found)')
Y=X[core].reshape(-1,26);RR=np.repeat(R[core],1000);pl=Y[:,18]>0
for u in range(1,9):
    m=pl&(Y[:,20]==u);q=Y[m,9]/RR[m]-1;t=Y[m,12]/RR[m]-1;g=lambda e:'%+.1f/%.0f'%(100*np.nanmedian(e),100*np.nanquantile(abs(e),.9)) if np.isfinite(e).mean()>.2 else '-';print(u,m.sum(),g(q),g(t),'mono all',g(Y[m,4]/RR[m]-1))
print('\necho count: quad/auto p90, SNR 50');[print(k,[(t,'%.0f'%sm((st=='echoes')&(n==k)&(T==t)&(snr==50),9)['p90']) for t in(.9,1.5,2.5,4,6,13,20,30)]) for k in(6,8,12,16,20)]
print('ROI size p90 SNR 10',[(k,[(t,'%.0f'%sm((st=='roi')&(npx==k)&(T==t)&(snr==10),9)['p90']) for t in(1.2,2,4,8,13,25)]) for k in(10,30,100,400)])
