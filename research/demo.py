# Listing facts for the demo pets (contest test table, never used in training). Writes app/pets.json.
import json, pandas as pd, pathlib, sys
d=pd.read_csv('data-private/test.csv').set_index('PetID'); keep=sys.argv[1].split(',') if len(sys.argv)>1 else sorted({p.name[:9] for p in pathlib.Path('data-private/photos').glob('*.jpg')})
c=['Type','Age','Breed1','Breed2','Gender','Quantity','MaturitySize','FurLength','Fee','PhotoAmt','VideoAmt','Vaccinated','Dewormed','Sterilized','Health','State']
out=[{'id':i,'name':None if pd.isna(d.Name[i]) else str(d.Name[i]),'words':len(str(d.Description[i])) if pd.notna(d.Description[i]) else 0,'unnamed':bool(pd.isna(d.Name[i])),**{k:int(d[k][i]) for k in c}} for i in keep]
# Neutral ids: the contest's own pet ids stay in data-private/ and never reach the site.
ids={p['id']:f'pet-{n+1:02d}' for n,p in enumerate(out)}; json.dump(ids,open('data-private/demo_ids.json','w'),indent=1)
for p in out: p['id']=ids[p['id']]
json.dump(out,open('app/pets.json','w'),indent=0)
