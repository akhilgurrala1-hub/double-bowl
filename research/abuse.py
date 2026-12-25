import sys, numpy as np
rng=np.random.default_rng(0)
def honest(R=400):
    ev=[]; uid=0
    for r in range(R):
        for _ in range(rng.poisson(6)):                      # passers-by; 30% also give elsewhere
            uid+=1; ev.append((r,uid,uid,rng.integers(3),rng.lognormal(np.log(20),.7)))
            if rng.random()<.3: ev.append((int(rng.integers(R)),uid,uid,rng.integers(3),rng.lognormal(np.log(20),.7)))
        if rng.random()<.25:                                 # friends and family drive
            for _ in range(rng.poisson(4)):
                uid+=1; ev.append((r,uid,uid if rng.random()>.1 else -r-1,rng.integers(3),rng.lognormal(np.log(25),.6)))
    return ev,uid
def attack(k,r,u):
    n,amt,dev={'A':(1,300,None),'B':(10,30,'one'),'C':(15,20,None),'D':(5,20,None)}[k]
    return [(r,u+i+1,-10**6-r if dev else u+i+1,rng.integers(3),amt) for i in range(n)]
def match(ev,caps,hold):
    g,a,s,by={}, {}, {}, {}
    for i in rng.permutation(len(ev)):
        r,u,d,pet,x=ev[i]; m=x
        if caps: m=max(0,min(x,20-g.get(u,0),150-a.get((r,pet),0),300-s.get(r,0)))
        g[u]=g.get(u,0)+m; a[r,pet]=a.get((r,pet),0)+m; s[r]=s.get(r,0)+m; by.setdefault(r,[]).append((u,d,m))
    held=set()
    if hold:
        where={}
        for r,u,*_ in ev: where.setdefault(u,set()).add(r)
        for r,v in by.items():
            only={u for u,_,_ in v if where[u]=={r}}; tot=sum(m for *_,m in v) or 1; share=sum(m for u,_,m in v if u in only)/tot; dv={}
            for u,d,_ in v: dv.setdefault(d,set()).add(u)
            if (share>=.5 and len(only)>=hold) or max(map(len,dv.values()))>=3: held.add(r)
    return s,held
for k in 'ABCD':
    L={}; F=[]
    for _ in range(60):
        ev,u=honest(); bad=list(range(400,410)); 
        for j,r in enumerate(bad): ev+=attack(k,r,u+100*j)
        for n,(c,h) in {'none':(0,0),'caps':(1,0),'caps+hold5':(1,5),'caps+hold10':(1,10),'caps+device':(1,999)}.items():
            s,held=match(ev,c,h); L.setdefault(n,[]).append(np.mean([0 if r in held else s.get(r,0) for r in bad])); L.setdefault(n+' honest held',[]).append(np.mean([r in held for r in range(400)]))
    print(k,' | '.join(f'{n}: '+(f'{100*np.mean(v):.1f}%' if 'held' in n else f'RM{np.mean(v):.0f}') for n,v in L.items() if n not in('none honest held','caps honest held')))
