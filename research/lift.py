import sys, numpy as np, pandas as pd
rng=np.random.default_rng(int(sys.argv[2]) if len(sys.argv)>2 else 0); Z=1.645
PR={'no prior':(0,1e3),'KL as is':(np.log(.022/.0179),.0665),'KL widened':(np.log(.022/.0179)/2,.25)}
def post(a,n,b,m,pr):
    a,b=a+.5,b+.5; e=np.log(a/(n+1))-np.log(b/(m+1)); v=1/a-1/(n+1)+1/b-1/(m+1); mu,s=pr; w=1/v+1/s**2; return (e/v+mu/s**2)/w,np.sqrt(1/w)
def sim(R=20000):
    for lift in (0,.1,.23,.5):
        for N in (5000,20000,100000):
            m=N//5; n=3*N//5; a=rng.binomial(n,.02*(1+lift),R); b=rng.binomial(m,.02,R); o=[]
            for k,pr in PR.items():
                c,s=post(a,n,b,m,pr); t=np.log1p(lift); o.append(f'{k}: covers {np.mean(abs(c-t)<=Z*s):.2f} claims {np.mean(c-Z*s>0):.2f}')
            print(f'lift {lift:.0%} visitors {N}: '+' | '.join(o))
def peek(R=20000):
    for N in (20000,100000):
        for k,pr in PR.items():
            for W in (1,4,12):
                n=np.full(W,N*3//5//W); m=np.full(W,N//5//W); a=rng.binomial(n,.02,(R,W)).cumsum(1); b=rng.binomial(m,.02,(R,W)).cumsum(1); c,s=post(a,n.cumsum(),b,m.cumsum(),pr); print(f'zero lift, {N} visitors, {k}, {W} looks: false boast {np.mean((c-Z*s>0).any(1)):.3f}')
def replay(R=2000):
    d=pd.read_csv('research/data/charitable_withdummyvariables.csv'); y1=d.out_gavedum[d.treatment==1].values; y0=d.out_gavedum[d.treatment==0].values; t=np.log(y1.mean()/y0.mean()); print('full experiment lift %+.1f%%'%(100*np.expm1(t)))
    for N in (5000,20000,40000):
        for k in ('no prior','KL widened'):
            r=[]
            for _ in range(R):
                a=rng.choice(y1,N*3//5,replace=True).sum(); b=rng.choice(y0,N//5,replace=True).sum(); r.append(post(a,N*3//5,b,N//5,PR[k]))
            c,s=np.array(r).T; print(f'replay {N}, {k}: median {100*np.expm1(np.median(c)):+.0f}%, typical range [{100*np.expm1(np.median(c-Z*s)):+.0f}%, {100*np.expm1(np.median(c+Z*s)):+.0f}%], covers {np.mean(abs(c-t)<=Z*s):.2f}, claims {np.mean(c-Z*s>0):.2f}')
def size():
    for base in (.01,.02,.05):
        for lift in (.1,.23,.5):
            for q,h in ((.6,.2),(.5,.5)):
                p1=base*(1+lift); N=(1.645+.842)**2*((1-p1)/p1/q+(1-base)/base/h)/np.log1p(lift)**2; print(f'base {base:.0%} lift {lift:.0%} match {q:.0%} no sponsor {h:.0%}: {N:,.0f} visitors for 80% power')
globals()[sys.argv[1]]()
