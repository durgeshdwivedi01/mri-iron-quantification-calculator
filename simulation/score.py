"""Scores version 2.0.0 and the prototype against the pre-specified criteria."""
import json,sys,numpy as np
D=[json.loads(l) for l in open(sys.argv[1])]; col=lambda i:np.array([np.nan if d[i] is None else d[i] for d in D],float); k=np.array([d[0] for d in D]); B,T,te1,snr,us,L0,g0=[col(i) for i in (1,2,3,6,9,10,11)]; R=1000/T; clean=k=='clean'; res={}
for nm,(r,h,q,g) in {'v2.0.0':(12,13,14,15),'prototype':(16,17,18,19)}.items():
    r,h,q,g=[col(i) for i in (r,h,q,g)]; rep=(q<2)&(r>0); e=r/R-1; ae=np.abs(e); o={}
    o['reported %']=100*rep.mean(); o['acceptable %']=100*(rep&(q==0)).mean()
    for lo,hi in ((.3,1),(1,1.5),(1.5,2.5),(2.5,5),(5,10),(10,20),(20,50)):
        m=rep&clean&(T>=lo)&(T<hi); o[f'A1 median bias % T2* {lo}-{hi} clean']=100*np.median(e[m]) if m.sum()>20 else np.nan
    o['A2 >20% wrong among reported, clean %']=100*(ae[rep&clean]>.2).mean(); o['A2 >20% wrong among Acceptable, clean %']=100*(ae[rep&clean&(q==0)]>.2).mean()
    o['A2 >20% wrong among reported, all %']=100*(ae[rep]>.2).mean(); o['A2 >20% wrong among Acceptable, all %']=100*(ae[rep&(q==0)]>.2).mean()
    hi=g0>=2; o['A3 false normal, % of scans with LIC>=3.2']=100*(hi&rep&(g==0)).sum()/hi.sum(); o['A3 same, any label shown (count)']=int((hi&rep&(g==0)).sum())
    ws=clean&(us>=5)&(snr>=20); o['A4 false rejection, well sampled %']=100*(~rep[ws]).mean(); c=np.abs(r-R)<=h; o['A5 interval contains truth, reported clean %']=100*c[rep&clean].mean(); o['A5 same, all %']=100*c[rep].mean()
    w5=ws&(T>=5)&(r>0); o['A6 median |error| % T2*>=5 well sampled']=100*np.median(ae[w5]); o['grade wrong among reported, clean %']=100*(g[rep&clean]!=g0[rep&clean]).mean(); o['grade wrong by 2+ among reported, all %']=100*(np.abs(g[rep]-g0[rep])>=2).mean()
    for z in ('fat','vessel','patchy','motion','missing','clipped','b0','gain'):
        m=rep&(k==z); o[f'{z}: reported %']=100*rep[k==z].mean(); o[f'{z}: >20% wrong among reported']=100*(ae[m]>.2).mean()
    res[nm]=o
print(len(D),'exams'); 
for i in res['v2.0.0']: print('%-62s %9.2f %9.2f'%(i,res['v2.0.0'][i],res['prototype'][i]))
if len(sys.argv)>2: json.dump(res,open(sys.argv[2],'w'),indent=1)
