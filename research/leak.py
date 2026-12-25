import numpy as np, pandas as pd, sys
from sklearn.ensemble import HistGradientBoostingClassifier as HC
from sklearn.model_selection import StratifiedKFold, cross_val_predict
from sklearn.metrics import roc_auc_score
from sklearn.inspection import permutation_importance
d=pd.read_csv('data/charitable_withdummyvariables.csv').replace(-999,np.nan); Y=d.out_gavedum; A=d.out_amountgive
X=d[[c for c in d if not c.startswith(('out_','treat','stateresponse'))]]
f=lambda Z:cross_val_predict(HC(max_depth=3,learning_rate=.05,max_iter=120,min_samples_leaf=300),Z,Y,cv=StratifiedKFold(5,shuffle=True,random_state=0),method='predict_proba')[:,1]
def rep(n,Z): p=f(Z); print(f'{n}: AUC {roc_auc_score(Y,p):.3f}, dollars in top 20% {A[p>=np.quantile(p,.8)].sum()/A.sum():.2f}')
if sys.argv[1]=='one':
    r=[]
    for c in X: r.append((roc_auc_score(Y,f(X[[c]])),c))
    print(sorted(r,reverse=True)[:12])
elif sys.argv[1]=='drop':
    rep('all',X)
    for c in ('hpa','mrm2','freq','years','ltmedmra','dormant','statecnt','cases'): rep('without '+c,X.drop(columns=c))
else:
    for c in ('hpa','mrm2','freq','years'):
        q=pd.qcut(d[c],12,duplicates='drop'); print(d.groupby(q,observed=True).agg(n=(c,'size'),gave=('out_gavedum','mean'),amt=('out_amountgive','mean')).round(4).to_string())
    print(d[Y==1][['hpa','out_amountgive','out_changeamtgive','mrm2','freq','years']].describe().round(1).to_string()); print('gift == hpa:',(A==d.hpa)[Y==1].mean(),' gift > hpa:',(A>d.hpa)[Y==1].mean()); print(d[Y==0].out_changeamtgive.add(d[Y==0].hpa).describe().round(2).to_dict())
    b=d.groupby('mrm2').out_gavedum.agg(['size','mean']); print(b.head(20).round(3).T.to_string())
