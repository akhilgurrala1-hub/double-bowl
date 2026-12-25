import sys, numpy as np, pandas as pd
from sklearn.ensemble import HistGradientBoostingClassifier as HC, HistGradientBoostingRegressor as HR
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.model_selection import StratifiedKFold
from sklearn.metrics import roc_auc_score
d=pd.read_csv('data/charitable_withdummyvariables.csv').replace(-999,np.nan)
T=d.treatment.values; Y=d.out_gavedum.values; A=d.out_amountgive.values
# stateresponse* are computed from this experiment's outcomes: leak, so excluded
X=d[[c for c in d if not c.startswith(('out_','treat','stateresponse'))]]; M=X.fillna(X.median())
def diff(y,a,b): m=y[a].mean()-y[b].mean(); s=np.sqrt(y[a].var(ddof=1)/a.sum()+y[b].var(ddof=1)/b.sum()); return f'{m:+.5f} [{m-1.96*s:+.5f}, {m+1.96*s:+.5f}]'
def avg():
    print('n',len(d),'treated',T.sum(),'| response control %.4f match %.4f'%(Y[T==0].mean(),Y[T==1].mean()),'| dollars %.3f %.3f'%(A[T==0].mean(),A[T==1].mean()))
    print('match on response',diff(Y,T==1,T==0)); print('match on dollars',diff(A,T==1,T==0))
    r2=d.treat_ratio2.values==1; r3=d.treat_ratio3.values==1; r1=(T==1)&~r2&~r3
    for n,r in (('2:1',r2),('3:1',r3)): print(n,'v 1:1 response',diff(Y,r,r1),'dollars',diff(A,r,r1))
    for n,r in (('1:1',r1),('2:1',r2),('3:1',r3)): print(n,'v none dollars',diff(A,r,T==0))
    g=Y==1; print('average gift, givers only: none %.1f match %.1f, median %.0f'%(A[g&(T==0)].mean(),A[g&(T==1)].mean(),np.median(A[g])))
def folds(seed): return StratifiedKFold(5,shuffle=True,random_state=seed).split(M,T*2+Y)
def response():
    a={k:[] for k in ('recency','logit','trees')}; top={k:[] for k in a}
    for s in range(5):
        p={k:np.zeros(len(d)) for k in a}
        for tr,te in folds(s):
            p['recency'][te]=-M.mrm2.values[te]
            p['logit'][te]=make_pipeline(StandardScaler(),LogisticRegression(C=.1,max_iter=500)).fit(M.iloc[tr],Y[tr]).predict_proba(M.iloc[te])[:,1]
            p['trees'][te]=HC(max_depth=3,learning_rate=.05,max_iter=120,min_samples_leaf=300).fit(M.iloc[tr],Y[tr]).predict_proba(M.iloc[te])[:,1]
        for k in a: a[k].append(roc_auc_score(Y,p[k])); top[k].append(A[p[k]>=np.quantile(p[k],.8)].sum()/A.sum())
    for k in a: print('gives?',k,'AUC %.3f'%np.mean(a[k]),'share of all dollars from top 20%% %.2f'%np.mean(top[k]))
def uplift(kind):
    out=[]
    for s in range(20):
        u=np.zeros(len(d))
        for tr,te in folds(s):
            y=Y[tr] if kind!='dollars' else np.minimum(A[tr],100)
            if kind=='respond_logit':
                m=lambda q:make_pipeline(StandardScaler(),LogisticRegression(C=.01,max_iter=500)).fit(M.iloc[tr][q],y[q]).predict_proba(M.iloc[te])[:,1]
                u[te]=m(T[tr]==1)-m(T[tr]==0)
            else:
                w=T[tr].mean(); z=y*(T[tr]-w)/(w*(1-w))
                u[te]=HR(max_depth=2,learning_rate=.03,max_iter=80,min_samples_leaf=1500).fit(M.iloc[tr],z).predict(M.iloc[te])
        hi=u>=np.median(u); y=Y if kind!='dollars' else A
        e=lambda q:y[q&(T==1)].mean()-y[q&(T==0)].mean(); v=lambda q:y[q&(T==1)].var()/(q&(T==1)).sum()+y[q&(T==0)].var()/(q&(T==0)).sum()
        out.append((e(hi),e(~hi),np.sqrt(v(hi)+v(~hi))))
    h,l,s=np.mean(out,0); g=h-l
    print(kind,'uplift: top half %+.4f, bottom half %+.4f, gap %+.4f [%+.4f, %+.4f]'%(h,l,g,g-1.96*s,g+1.96*s),'PASS' if g-1.96*s>0 else 'FAIL')
def simple():
    for n,q in (('likely givers (gave in last 6 mo)',M.mrm2.values<=6),('frequent (freq>=5)',M.freq.values>=5),('red state',M.red0.values==1)):
        for y,k in ((Y,'response'),(A,'dollars')): print(n,k,'effect in',diff(y,q&(T==1),q&(T==0)),'out',diff(y,~q&(T==1),~q&(T==0)))
{'avg':avg,'response':response,'simple':simple}.get(sys.argv[1],lambda:uplift(sys.argv[1]))()
