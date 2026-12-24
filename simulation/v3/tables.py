"""Extra tables: methods by T2*, protocol limits, examinations, effect of image checks."""
import json,os,sys,numpy as np,pandas as pd
SIM=os.environ.get('SIM','.')
from score import load
d=load(SIM + '/h14e.jsonl');R=1000/d['T2'];c=d.k=='clean';O={}
print('METHODS clean SNR>=20: median bias / p90 abs error / %>20 wrong, NO quality rules; last = Auto reported only')
b=[(.7,1.5),(1.5,3),(3,6),(6,15),(15,50)];M={'Exponential, all echoes':d['all'],'Log-linear, all echoes':d.ln,'Constant offset':d.of,'Noise-corrected (free plateau)':d.qf,'Version 2.0.0 truncated':d.v2_r,'Auto 3.1':d.v3_r};T={}
for nm,x in M.items():
    T[nm]=[]
    for lo,hi in b:
        z=c&(d.snr>=20)&(d['T2']>=lo)&(d['T2']<hi);e=(x[z]/R[z]-1).fillna(-1);T[nm].append([100*e.median(),100*e.abs().quantile(.9),100*(e.abs()>.2).mean()])
for nm in M: print('%-32s'%nm,'  '.join('%5.1f/%4.0f/%4.1f'%tuple(v) for v in T[nm]))
O['methods']=T;rep=(d.v3_q<2)&(d.v3_r>0);w=(d.v3_r/R-1).abs()>.2
print('TE1/T2*, clean, SNR>=20: given / right');q=d.te1/d['T2'];O['te']=[]
for lo,hi in((0,.1),(.1,.25),(.25,.5),(.5,.75),(.75,1),(1,1.5),(1.5,99)):
    z=c&(d.snr>=20)&(q>=lo)&(q<hi);v=[lo,hi,int(z.sum()),100*rep[z].mean(),100*(~w[z&rep]).mean()];O['te'].append(v);print(v)
print('good protocol TE1<=1.2, spacing<=1.1, n>=12, SNR>=30, clean: by T2*');O['good']=[]
for lo,hi in((.3,.6),(.6,1),(1,1.5),(1.5,2.5),(2.5,5),(5,10),(10,50)):
    z=c&(d.te1<=1.2)&(d.dte<=1.1)&(d.n>=12)&(d.snr>=30)&(d['T2']>=lo)&(d['T2']<hi);v=[lo,hi,int(z.sum()),100*rep[z].mean(),100*w[z&rep].mean()];O['good'].append(v);print(v)
# simulated reader
G=np.array([1.2533141*np.prod([(j+.5)/j for j in range(1,int(L))]) for L in d.L]);bright=1000*np.exp(-(d.te1+d.dte)/d['T2'])>G*1000/d.snr;hi=d.g0>=2;O['reader']={}
for m in('v2','v3'):
    r=(d[m+'_q']<2)&(d[m+'_r']>0);fn=hi&r&(d[m+'_g']==0);O['reader'][m]=[int(fn.sum()),int((fn&bright).sum()),int(hi.sum())]
r2=rep&bright;O['reader']['wrong_all']=[100*w[rep].mean(),100*w[r2].mean()];O['reader']['kinds']=d.k[hi&rep&(d.v3_g==0)].value_counts().to_dict();O['reader']['lost']=100*(~bright)[rep].mean();print('reader',O['reader'])
O['flags']=d.f.str.split().explode().value_counts().head(20).to_dict();print(O['flags'])
x=pd.DataFrame(json.load(open(SIM + '/exam7.json')))
for m in('v2','v3'):
    y=pd.DataFrame(x[m].tolist(),columns=['r','lo','hi','q','g']).astype(float);rp=(y.q<2)&(y.r>0);e=y.r/x.t-1;ws=x['T0']>4;O['exam_'+m]=dict(reported=100*rp.mean(),wrong=100*(e.abs()>.2)[rp].mean(),wrong_vessel=100*(e.abs()>.2)[rp&x.v].mean(),cover=100*((y.lo<=x.t)&(y.hi>=x.t))[rp].mean(),grade_wrong=100*(y.g!=x.g0)[rp].mean(),false_normal=int(((x.g0>=2)&rp&(y.g==0)).sum()),n_hi=int((x.g0>=2).sum()),rejected_T2over4=100*(~rp)[ws].mean());print(m,O['exam_'+m])
v=pd.DataFrame(x.v3.tolist(),columns=['r','lo','hi','q','g']).astype(float);O['agg']={}
for nm,f in(('one ROI has a vessel',x.v),('uniform (CV 3%)',~x.v&(x.cv==.03)),('patchy (CV 20-30%)',~x.v&(x.cv>=.2))):
    f=f&(v.q<2);O['agg'][nm]={k:[100*(z/x.t-1)[f].median(),100*(z/x.t-1).abs()[f].quantile(.9)] for k,z in(('mean R2*',v.r),('median R2*',x.med),('mean T2*',x.mt2),('signal first',x.sig))};print(nm,O['agg'][nm])
f=x.lost&x.silent.notna();O['silent']=[int(f.sum()),100*(x.silent/x.t-1)[f].median(),100*((x.silent/x.t-1)<-.2)[f].mean()];print('if high ROIs were silently dropped',O['silent'])
json.dump(O,open(SIM + '/v31_tables.json','w'),indent=1)
