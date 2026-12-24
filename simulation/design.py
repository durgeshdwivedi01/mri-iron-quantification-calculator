"""Writes the development grid. Seeds: development family = 1e9 + index."""
import json, sys
T2=[.3,.5,.7,.9,1.2,1.5,2,2.5,3,4,6,9,13,20,30,50]; P={'A .5/.3x20':(.5,.3,20),'B .7/.7x16':(.7,.7,16),'C .93/1x16':(.93,1.0,16),'D 1.2/.93x16':(1.2,.93,16),'E 1.4/1.05x16':(1.4,1.05,16),'F 1/1x6':(1,1,6),'G 1/1x12':(1,1,12),'H 2/2x8':(2,2,8)}
C=[]
def add(study,T,te1,dte,n,snr,L=1,np=20,**k): C.append(dict(study=study,T2=T,te1=te1,dte=dte,n=n,snr=snr,L=L,np=np,**k))
for nm,(a,b,n) in P.items():
    for T in T2:
        for s in (5,10,20,50,100,200):
            for L,np in ((1,20),(1,100),(8,20)): add('core',T,a,b,n,s,L,np,proto=nm)
for a in (.5,.75,1,1.25,1.5,2):
    for b in (.3,.5,.7,1,1.5,2):
        for T in (.7,1,1.5,3): add('te',T,a,b,12,50)
for n in (6,8,12,16,20):
    for T in (.9,1.5,2.5,4,6,13,20,30):
        for s in (20,50): add('echoes',T,.9,1.0,n,s)
for np in (10,30,100,400):
    for T in (1.2,2,4,8,13,25):
        for s in (10,50): add('roi',T,.9,1.0,16,s,1,np)
for B in (1.5,3):
    for ff in (0,.05,.1,.2,.3):
        for T in (1.5,3,6,12,25):
            for nm in ('B .7/.7x16','D 1.2/.93x16','F 1/1x6'): add('fat',T,*P[nm],50,ff=ff,B=B,proto=nm)
for d in (0,20,50,100):
    for T in (1.5,4,10,25): add('b0',T,1.2,.93,16,50,dphi=d)
for T in (1.5,3,6,12,25):
    for nm,k in {'clean':{},'motion 10%':dict(mot=.1),'motion 30%':dict(mot=.3),'2 missing':dict(miss=2),'clipped 70%':dict(clip=.7),'gain x1.3':dict(scl=1.3),'patchy 30%':dict(het=.3),'patchy 60%':dict(het=.6),'vessel 10%':dict(vf=.1,vT=25),'vessel 20%':dict(vf=.2,vT=25),'vessel 30%':dict(vf=.3,vT=15)}.items(): add('artifact',T,1.2,.93,16,50,1,40,kind=nm,**k)
for i,c in enumerate(C): c['reps']=int(sys.argv[1]); c['seed']=10**9+i
json.dump(C,open(sys.argv[2],'w')); print(len(C),'conditions')
