# Does the headline depend on how rescuers were split? Five different splits.
import runpy, io, contextlib, numpy as np
from sklearn.model_selection import GroupKFold
with contextlib.redirect_stdout(io.StringIO()): w=runpy.run_path('research/wait.py')
X,y,g=w['X'],w['y'],w['g']; o=[]
for s in range(5):
    p=np.zeros(len(y))
    for tr,te in GroupKFold(5,shuffle=True,random_state=s).split(X,y,g): p[te]=w['HG']().fit(X.iloc[tr],y[tr]).predict_proba(X.iloc[te])[:,1]
    o.append((w['top'](p),np.quantile(p,.8))); print(s,'top-20%% precision %.3f cutoff %.3f'%o[-1])
print('range %.3f to %.3f'%(min(a for a,_ in o),max(a for a,_ in o)),'median cutoff %.3f'%np.median([b for _,b in o]))
