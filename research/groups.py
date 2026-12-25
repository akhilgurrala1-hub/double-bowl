# Independent Python check of app/core.js advise(): 60% see a match, 20% only the sponsor's name, 20% no sponsor.
import numpy as np
def gap(a,n,b,m,mu,sd=.25):
    a,b=a+.5,b+.5; e=np.log(a/(n+1))-np.log(b/(m+1)); v=1/a-1/(n+1)+1/b-1/(m+1); w=1/v+1/sd**2; c=(e/v+mu/sd**2)/w; return c-1.645/np.sqrt(w),c+1.645/np.sqrt(w)
def advice(V,match,named,R=20000,base=.02,rng=np.random.default_rng(0)):
    n,m=V*3//5,V//5; a=rng.binomial(n,base*(1+match),R); b=rng.binomial(m,base*(1+named),R); c=rng.binomial(m,base,R); half=np.log(.022/.0179)/2
    lo,hi=gap(a,n,c,m,half); lo2,hi2=gap(a,n,b,m,0); lo3,_=gap(b,m,c,m,half)
    return np.select([(hi2<0)&(lo3>0),(lo>0)&(lo2>0),lo>0,hi<0],['name','match','works','hurt'],'unclear')
def groups():
    for t,x,y in (('nothing works',0,0),('match and naming equal',.23,.23),('match is best',.23,0),('naming is best',.1,.3)):
        for V in (20000,100000,200000):
            s=advice(V,x,y); print(f'{t:23s} {V:7,d}  '+'  '.join(f'{k} {100*np.mean(s==k):.1f}%' for k in ('match','works','name','hurt','unclear')))
groups()
