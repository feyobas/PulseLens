import pandas as pd,numpy as np,warnings;warnings.filterwarnings('ignore')
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.model_selection import LeaveOneGroupOut,GroupKFold
from sklearn.metrics import roc_auc_score,balanced_accuracy_score
from feats import FEATS
df=pd.read_pickle('windows.pkl')
LOGF=['mean_rr','median_rr','sdnn','cv','rmssd','sd1','sd2','sd_ratio','iqr','range']
def generic(d):
    X=d[FEATS].copy()
    for f in LOGF: X[f]=np.log(X[f].clip(lower=1e-3))
    return X
def personal(d):
    X=generic(d); med=X.groupby(d.sid).transform('median'); return X-med   # deviation from own median (log-ratio)
def both(d): return pd.concat([generic(d).add_prefix('g_'),personal(d).add_prefix('p_')],axis=1)
models={'LR':lambda:make_pipeline(StandardScaler(),LogisticRegression(C=0.3,max_iter=2000,class_weight='balanced')),
        'GB':lambda:HistGradientBoostingClassifier(max_depth=3,max_iter=200,learning_rate=0.05,class_weight='balanced')}
def ev(Xf,name,mk,tr_mask=None,te_mask=None):
    X=Xf(df).values; y=df.y.values; g=df.sid.values; P=np.full(len(y),np.nan)
    for tr,te in GroupKFold(11).split(X,y,g):
        m=mk(); m.fit(X[tr],y[tr]); P[te]=m.predict_proba(X[te])[:,1]
    out={}
    for ds in ['StressPredict','VitaStress',None]:
        k=(df.ds==ds).values if ds else np.ones(len(y),bool)
        # per-subject AUC mean
        aucs=[roc_auc_score(y[k&(g==s)],P[k&(g==s)]) for s in np.unique(g[k]) if len(set(y[k&(g==s)]))==2]
        out[ds or 'ALL']=f"AUC {roc_auc_score(y[k],P[k]):.3f} | BA {balanced_accuracy_score(y[k],P[k]>.5):.3f} | kişi-içi AUC {np.mean(aucs):.3f}"
    print(f'{name:22s}',out)
    return P
for fx in ['generic','personal','both']:
    for mn,mk in models.items(): ev(globals()[fx],f'{fx}-{mn}',mk)
