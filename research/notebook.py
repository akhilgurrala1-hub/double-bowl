# Builds notebook.ipynb from the tested scripts, so the notebook and the app cannot drift apart.
import nbformat as nf, re
rd=lambda f:open('research/'+f).read()
wait=rd('wait.py').replace("import sys, numpy","import numpy").replace("pd.read_csv('data-private/train.csv')","pd.read_csv(find('train.csv','AdoptionSpeed'))")
lift=rd('lift.py').replace("import sys, numpy","import numpy"); lift=re.sub(r"rng=np\.random\.default_rng\(.*?\); Z","rng=np.random.default_rng(0); Z",lift).replace("pd.read_csv('research/data/charitable_withdummyvariables.csv')","pd.read_csv(find('charitable_withdummyvariables.csv'))").replace("globals()[sys.argv[1]]()","")
ab=rd('abuse.py').replace("import sys, numpy","import numpy")
M=nf.v4.new_markdown_cell; C=nf.v4.new_code_cell
cells=[M("""# Double Bowl: does a sponsor's match really bring in extra gifts?
A sponsor doubles small gifts to the pets likely to wait longest. Visitors are split at random: 60% see the match, 20% see only the sponsor's name and 20% see no sponsor, so the sponsor can see what the money caused. This notebook builds and tests the three parts behind the demo:
1. **Who gets matched:** a model of which listings wait more than 100 days, against a simple age rule.
2. **What the sponsor is told:** a lift estimate that must not claim success when nothing happened.
3. **Who tries to cheat:** match limits against self-donation, on synthetic attacks.

Tests were written down before the outcomes were opened. Two ideas failed and are reported at the end."""),
C("""import os; os.environ.setdefault('OMP_NUM_THREADS','4')   # shared machines report more cores than they give
import pathlib, time, pandas as pd
ROOTS=[pathlib.Path(p) for p in ('/kaggle/input','data-private','research/data','../data-private') if pathlib.Path(p).exists()]
def find(name, column=None):
    for r in ROOTS:
        for depth in range(5):                      # look level by level: a full search would list every pet photo
            for f in sorted(r.glob('*/'*depth+name)):
                if column is None or column in pd.read_csv(f, nrows=2).columns: print('using',f,time.strftime('%X')); return f
    raise FileNotFoundError(name+' is not attached to this notebook')"""),
M("""## 1. Which pets wait longest
Data: PetFinder.my adoption table (14,993 listings). A long wait means `AdoptionSpeed` = 4: still listed after 100 days. Folds are split **by rescuer**, so no rescuer is in both training and test, and rescuer identity is never an input. Intervals resample rescuers."""),
C(wait),
C("""assert P['trees'] is not None and len(d)==14993
gap=np.array(B[('trees','age rule')]); assert np.quantile(gap,.025)>0, 'the model must beat the age rule'
print('PASS: the model beats the age rule by %.0f points in the top fifth'%(100*gap.mean()))
bins=pd.cut(d.PhotoAmt,[-1,0,1,3,5,30],labels=['0','1','2-3','4-5','6+']); print((100*pd.Series(y).groupby(bins.values,observed=True).mean()).round(1).to_string())"""),
M("""The photo pattern is a description, not advice: rescuers who post more photos may differ in other ways.

## 2. A report that does not flatter
The estimate compares how often the two groups gave, starting from half the effect published by [Karlan and List (2007)](https://doi.org/10.1257/aer.97.5.1774), held loosely. [Huck, Rasul and Shephard](https://cepr.org/publications/dp9648) concluded that naming a donor without matching raises more, so the past alone cannot settle it.

First check: does the 90% range hold the truth, and how often does it claim success when the true lift is zero? `KL as is` shows what happens if you simply trust the published study."""),
C(lift+"\nsim()"),
M("Second check: looking every week raises false claims, so the report is read once, at month end."),C("peek()"),
M("Third check: replay the real experiment (50,083 letters; CC BY 4.0, American Economic Association) at the size of a sponsor's month."),C("replay()"),
M("Fourth check: visitors needed. A single small sponsor often cannot be measured alone, so the product pools sponsors and says \"We can't tell yet\"."),C("size()"),
M("""Fifth check: the third group. The sponsor is told to match, to name themselves instead, or that it is too early to say. "works" means the match beat no sponsor but not clearly naming. When nothing works, about one month in ten still says something firm. When one option is truly better, the wrong one is almost never advised."""),C(rd("groups.py")),
M("""## 3. Limits against cheating
**All traffic here is synthetic.** Attack A: one person, one card. B: ten cards on one device. C: 15 friends on their own devices. D: C spread thin."""),
C(ab),
M("""## What failed
- **Choosing which donors see a match.** On the real experiment, neither model separated people a match moves from people it does not (gap +0.48 points, interval −0.04 to 0.99, and +0.19 points, interval −0.32 to 0.70). Not used.
- **Holding rescuers whose givers support only them.** It held 52% of honest rescuers. Dropped. Limits and the device check do not stop friends giving in turn (attack C), so match money is paid to the clinic, never in cash.

## Limits
The giving data are letters to past donors of a US political nonprofit in 2005, not pet lovers in Malaysia online. No real giving data for this product exist yet. The random comparison group is how it would collect them.""")]
nb=nf.v4.new_notebook(cells=cells,metadata={'kernelspec':{'name':'python3','display_name':'Python 3','language':'python'}}); nf.write(nb,'notebook.ipynb')
