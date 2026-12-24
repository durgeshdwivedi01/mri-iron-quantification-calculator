"""Scores version 2.0.0, the first prototype, version 3 and version 3 with the muscle reference on the criteria fixed in ../PROTOCOL.md (A1-A6)."""
import json,sys,numpy as np,pandas as pd
def load(f):
    d=pd.read_json(f,lines=True)
    for m in ('v2','proto','v3','v3m'):
        if m not in d: continue
        x=pd.DataFrame(d[m].tolist(),columns=[m+z for z in('_r','_lo','_hi','_q','_g')]).astype(float);d=pd.concat([d.drop(columns=m),x],axis=1)
    return d
def score(d,m):
    R=1000/d['T2'];r,q,g=d[m+'_r'],d[m+'_q'],d[m+'_g'];rep=(q<2)&(r>0);acc=rep&(q==0);e=r/R-1;w=e.abs()>.2;c=d.k=='clean';hi=d.g0>=2;fn=hi&rep&(g==0);ws=c&(d.us>=5)&(d.snr>=20);cov=(d[m+'_lo']<=R)&(d[m+'_hi']>=R);p=lambda x:100*float(x.mean());o={'reported':p(rep),'acceptable':p(acc)}
    for lo,h in((.3,1),(1,1.5),(1.5,2.5),(2.5,5),(5,10),(10,20),(20,50)): z=rep&c&(d['T2']>=lo)&(d['T2']<h);o[f'A1 bias T2* {lo}-{h}']=100*float(e[z].median()) if z.sum()>20 else None
    o.update({'A2 wrong reported clean':p(w[rep&c]),'A2 wrong reported all':p(w[rep]),'A2 wrong acceptable clean':p(w[acc&c]),'A2 wrong acceptable all':p(w[acc]),'A3 false normal':100*fn.sum()/hi.sum(),'A3 count':int(fn.sum()),'A3 count acceptable':int((fn&acc).sum()),'A3 severe or moderate shown normal':100*float(((d.g0>=3)&rep&(g==0)).sum()/(d.g0>=3).sum()),'A3 severe shown normal':100*float(((d.g0==4)&rep&(g==0)).sum()/(d.g0==4).sum()),'A4 false rejection':p(~rep[ws]),'A5 coverage clean':p(cov[rep&c]),'A5 coverage all':p(cov[rep]),'A6 median error':100*float(e.abs()[ws&(d['T2']>=5)&(r>0)].median()),'grade wrong clean':p((g!=d.g0)[rep&c]),'grade wrong all':p((g!=d.g0)[rep]),'grade off by 2+':p(((g-d.g0).abs()>=2)[rep]),'severe: reported':p(rep[d.g0==4]),'severe: right grade when reported':p((g==4)[rep&(d.g0==4)])})
    for k in('clean','fat','vessel','patchy','motion','missing','clipped','b0','gain'): z=d.k==k;o[k+': reported']=p(rep[z]);o[k+': wrong']=p(w[z&rep])
    return o
if __name__=='__main__':
    d=load(sys.argv[1]);S={m:score(d,m) for m in('v2','proto','v3','v3m')};print(len(d));f=lambda x:'      –' if x is None else '%7.2f'%x
    for k in S['v2']:print('%-38s'%k,*(f(S[m][k]) for m in S))
    if len(sys.argv)>2:json.dump(dict(n=len(d),scores=S),open(sys.argv[2],'w'),indent=1)
