import sys, numpy as np, pandas as pd
from sklearn.ensemble import HistGradientBoostingClassifier as HC
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.model_selection import GroupKFold
from sklearn.metrics import roc_auc_score
d=pd.read_csv('data-private/train.csv'); y=(d.AdoptionSpeed==4).values.astype(int); g=d.RescuerID.values
def feats(d):
    x=pd.DataFrame({'cat':d.Type.eq(2),'age':np.log1p(d.Age),'baby':d.Age.lt(3),'senior':d.Age.ge(60),'mixed':d.Breed1.eq(307)|(d.Breed2.gt(0)&d.Breed2.ne(d.Breed1)),
     'female':d.Gender.eq(2),'group':np.log(d.Quantity.clip(1)),'size':d.MaturitySize,'fur':d.FurLength,'fee':np.log1p(d.Fee),'free':d.Fee.eq(0),
     'photos':np.log1p(d.PhotoAmt),'nophoto':d.PhotoAmt.eq(0),'video':d.VideoAmt.gt(0),'words':np.log1p(d.Description.fillna('').str.len()),'unnamed':d.Name.isna()})
    for c in ('Vaccinated','Dewormed','Sterilized'):
        x[c+'_yes']=d[c].eq(1); x[c+'_no']=d[c].eq(2)
    x['unwell']=d.Health.gt(1); return x.astype(float)
X=feats(d)
LR=lambda:make_pipeline(StandardScaler(),LogisticRegression(max_iter=1000))
HG=lambda:HC(max_depth=4,learning_rate=.05,max_iter=200,min_samples_leaf=60,l2_regularization=1,early_stopping=False)
def cv(mk,Z):
    p=np.zeros(len(d))
    for tr,te in GroupKFold(5,shuffle=True,random_state=0).split(Z,y,g): p[te]=mk().fit(Z.iloc[tr],y[tr]).predict_proba(Z.iloc[te])[:,1]
    return p
P={'age rule':X.age.values+np.random.default_rng(0).random(len(d))*1e-6,'small logistic':cv(LR,X[['cat','age','fee','photos']]),'logistic':cv(LR,X),'trees':cv(HG,X)}
top=lambda p,w=None:y[np.argsort(-p)[:len(p)//5]].mean()
print('pets',len(d),'rescuers',len(set(g)),'long wait share %.3f'%y.mean())
for k,p in P.items():
    print(f'{k:15s} AUC {roc_auc_score(y,p):.3f}  top-20% precision {top(p):.3f}  dogs {roc_auc_score(y[d.Type==1],p[d.Type==1]):.3f} cats {roc_auc_score(y[d.Type==2],p[d.Type==2]):.3f}')
q=pd.qcut(P['logistic'],10); print('calibration logistic',[(round(a,2),round(b,2)) for a,b in pd.DataFrame({'p':P['logistic'],'y':y}).groupby(q,observed=True).mean().values])
q=pd.qcut(P['trees'],10); print('calibration trees   ',[(round(a,2),round(b,2)) for a,b in pd.DataFrame({'p':P['trees'],'y':y}).groupby(q,observed=True).mean().values])
ids={r:np.flatnonzero(g==r) for r in np.unique(g)} if len(set(g))<200 else d.groupby('RescuerID').indices
R=list(ids); rng=np.random.default_rng(1); B={('logistic','age rule'):[],('trees','age rule'):[],('trees','logistic'):[],('logistic','small logistic'):[]}
for _ in range(1000):
    i=np.concatenate([ids[R[j]] for j in rng.integers(0,len(R),len(R))]); yy=y[i]; k=len(i)//5
    t={n:yy[np.argpartition(-p[i],k)[:k]].mean() for n,p in P.items()}
    for a,b in B: B[a,b].append(t[a]-t[b])
for (a,b),v in B.items(): print(f'{a} minus {b}: {np.mean(v):+.3f} [{np.quantile(v,.025):+.3f}, {np.quantile(v,.975):+.3f}]')
