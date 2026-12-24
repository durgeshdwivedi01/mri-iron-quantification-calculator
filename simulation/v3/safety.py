"""Safety view: false normals against BOTH denominators, and Acceptable errors by fault."""
import sys,numpy as np;from score import load
def safety(d,m):
    R=1000/d['T2'];r,q,g=d[m+'_r'],d[m+'_q'],d[m+'_g'];rep=(q<2)&(r>0);hi=d.g0>=2;sv=d.g0==4;n=rep&(g==0);w=(r/R-1).abs()>.2;ws=(d.us>=5)&(d.snr>=20);o=dict(reported=100*rep.mean(),wrong=100*w[rep].mean(),FN_of_all_high=100*(hi&n).sum()/max(1,hi.sum()),FN_of_reported_high=100*(hi&n).sum()/max(1,(hi&rep).sum()),FN_of_reported_severe=100*(sv&n).sum()/max(1,(sv&rep).sum()),severe_reported_n=int((sv&rep).sum()),FN_n=int((hi&n).sum()),FN_acceptable=int((hi&n&(q==0)).sum()),false_rej=100*(~rep[ws]).mean() if ws.sum() else np.nan,cover=100*((d[m+'_lo']<=R)&(d[m+'_hi']>=R))[rep].mean(),acceptable=100*(q==0).mean(),acc_wrong=100*w[q==0].mean())
    return o,{k:[100*w[rep&(d.k==k)].mean(),100*w[(q==0)&(d.k==k)].mean()] for k in d.k.unique()}
if __name__=='__main__':
    d=load(sys.argv[1])
    for m in('v2','v3','v3m'):
        o,b=safety(d,m);print(m,{k:round(v,2) for k,v in o.items()})
    print({k:[round(float(x),2) for x in v] for k,v in b.items()})
