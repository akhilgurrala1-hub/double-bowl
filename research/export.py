# Train the wait model on all listings and write it as plain JSON for the browser.
import json, runpy, numpy as np, io, contextlib
with contextlib.redirect_stdout(io.StringIO()): w=runpy.run_path('research/wait.py')
X,y,d=w['X'],w['y'],w['d']; m=w['HG']().fit(X.values,y)
T=[]
for (p,) in m._predictors:
    n=p.nodes; assert not n['is_categorical'].any()
    T.append([[round(float(r['value']),5)] if r['is_leaf'] else [int(r['feature_idx']),float(r['num_threshold']),int(r['left']),int(r['right'])] for r in n])
json.dump({'features':list(X),'base':float(m._baseline_prediction.ravel()[0]),'trees':T},open('app/model.json','w'),separators=(',',':'))
i=np.random.default_rng(0).choice(len(d),500,replace=False); c=['Type','Age','Breed1','Breed2','Gender','Quantity','MaturitySize','FurLength','Fee','PhotoAmt','VideoAmt','Vaccinated','Dewormed','Sterilized','Health']
R=d.iloc[i][c].assign(words=d.Description.fillna('').str.len().iloc[i],unnamed=d.Name.isna().iloc[i]).to_dict('records')
json.dump({'rows':R,'p':m.predict_proba(X.values[i])[:,1].tolist()},open('data-private/parity.json','w'),default=lambda v:v.item())
print('trees',len(T),'nodes',sum(map(len,T)))
