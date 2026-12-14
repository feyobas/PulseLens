import pandas as pd,numpy as np,json,warnings;warnings.filterwarnings('ignore')
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler
from sklearn.model_selection import GroupKFold
from sklearn.metrics import roc_auc_score,balanced_accuracy_score,confusion_matrix
from train import generic,personal,df
y=df.y.values;g=df.sid.values
SPEC={'generic':(generic,['hr']),'personal':(personal,['hr'])}
out={'n_windows':int(len(df)),'n_subjects':int(df.sid.nunique()),'datasets':{k:int(v) for k,v in df.groupby('ds').sid.nunique().items()},'n_stress':int(y.sum()),'window_s':60}
rule=np.where(df.sdnn<50,25,np.where(df.sdnn<=100,15,5))+np.where(df.rmssd<15,25,np.where(df.rmssd<=30,15,5))+np.where(df.pnn50<10,20,np.where(df.pnn50<=20,10,5))
out['rule_auc']=round(roc_auc_score(y,rule),3)
for name,(fx,fs) in SPEC.items():
    X=fx(df)[fs].values;P=np.zeros(len(y))
    for tr,te in GroupKFold(11).split(X,y,g):
        sc=StandardScaler().fit(X[tr]);m=LogisticRegression(C=0.3,class_weight='balanced').fit(sc.transform(X[tr]),y[tr]);P[te]=m.predict_proba(sc.transform(X[te]))[:,1]
    w=[roc_auc_score(y[g==s],P[g==s]) for s in np.unique(g) if len(set(y[g==s]))==2]
    tn,fp,fn,tp=confusion_matrix(y,P>.5).ravel()
    ev=dict(auc=round(roc_auc_score(y,P),3),within=round(float(np.mean(w)),3),ba=round(balanced_accuracy_score(y,P>.5),3),sens=round(tp/(tp+fn),3),spec=round(tn/(tn+fp),3),
            sp=round(roc_auc_score(y[df.ds=='StressPredict'],P[(df.ds=='StressPredict').values]),3),vs=round(roc_auc_score(y[df.ds=='VitaStress'],P[(df.ds=='VitaStress').values]),3))
    sc=StandardScaler().fit(X);m=LogisticRegression(C=0.3,class_weight='balanced').fit(sc.transform(X),y)
    out[name]=dict(features=fs,log=[f for f in fs if f=='rmssd'],mean=sc.mean_.round(5).tolist(),scale=sc.scale_.round(5).tolist(),coef=m.coef_[0].round(5).tolist(),b=round(float(m.intercept_[0]),5),eval=ev)
    print(name,out[name])
print('rule',out['rule_auc'])
json.dump(out,open('model.json','w'),indent=1)
