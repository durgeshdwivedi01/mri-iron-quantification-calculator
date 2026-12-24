"""Complex fat- and noise-robust fit against magnitude fits. Known-spectrum model: s=(W+F*c(t))exp(-R t)exp(i(phi+2pi psi t)).
Uses ROI-mean COMPLEX data, which the website never receives. Development seeds."""
import subprocess,numpy as np,json
from scipy.optimize import least_squares
ppm=np.array([5.3,4.2,2.75,2.1,1.3,.9]);am=np.array([.047,.039,.006,.12,.7,.088]);out=[]
def gen(seed,reps,T,te1,dte,n,snr,ff,B,npx=40):
    b=subprocess.run(['/tmp/gen'],input=f"{seed} {reps} 1 {npx} {snr} {T} {n} {te1} {dte} {ff} {B} 0 0 0 1 0 0 0 0 1\n".encode(),capture_output=True).stdout
    a=np.frombuffer(b).reshape(reps,3,n);return a[:,0],a[:,1]+1j*a[:,2]
def cfit(t,s,c):
    def model(p):
        E=np.exp((-p[0]+1j*p[1])*t);A=np.c_[E,E*c];A=np.r_[np.c_[A.real,-A.imag],np.c_[A.imag,A.real]] if False else A
        x=np.linalg.lstsq(A,s,rcond=None)[0];return A@x
    best=None
    for r0 in (.05,.3,.9):
        f=lambda p:(lambda r:np.r_[r.real,r.imag])(model(p)-s);r=least_squares(f,[r0,0],bounds=([1e-4,-.6],[8,.6]),x_scale=[.1,.05])
        if best is None or r.cost<best.cost:best=r
    return best.x[0]
def mono(t,s):
    r=least_squares(lambda p:np.exp(p[0]-p[1]*t)-s,[np.log(s[0])+.1*t[0],.1],x_scale=[1,.1]);return r.x[1]
sd=2*10**9
for B in (1.5,3):
    for T in (1,2,4,10,25):
        for ff in (0,.05,.15,.3):
            sd+=1;n,te1,dte=16,1.0,1.0;t=te1+dte*np.arange(n);c=(am*np.exp(2j*np.pi*np.outer(t,(ppm-4.7)*42.577*B*1e-3))).sum(1);m,z=gen(sd,200,T,te1,dte,n,30,ff,B)
            C=np.array([cfit(t,x,c) for x in z]);Mm=np.array([mono(t,x) for x in m]);e=C*T-1;g=Mm*T-1
            out.append(dict(B=B,T2=T,ff=ff,complex_med=100*np.median(e),complex_p90=100*np.quantile(abs(e),.9),mono_med=100*np.median(g),mono_p90=100*np.quantile(abs(g),.9)))
json.dump(out,open('/tmp/sim/complex.json','w'));print('B  T2  ff  complex med/p90   magnitude mono med/p90')
for o in out:
    if o['ff'] in(0,.15,.3):print(o['B'],o['T2'],o['ff'],'%6.1f %6.1f   %6.1f %6.1f'%(o['complex_med'],o['complex_p90'],o['mono_med'],o['mono_p90']))
