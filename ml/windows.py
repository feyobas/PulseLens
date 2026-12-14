import pickle,numpy as np,pandas as pd
from feats import features
S=pickle.load(open('subjects.pkl','rb')); W=60; STEP=10; rows=[]
for s in S:
    t,rr,c,y=s['t'],s['rr'],s['contig'],s['y']
    for a in np.arange(t[0],t[-1]-W,STEP):
        i0,i1=np.searchsorted(t,[a,a+W])
        if i1-i0<20: continue
        yy=y[i0:i1]; lab=yy[yy>=0]
        if len(lab)<0.8*(i1-i0): continue
        v=np.bincount(lab,minlength=3); k=v.argmax()
        if v[k]<0.9*len(lab) or k==2: continue
        cc=c[i0:i1].copy(); cc[0]=False
        f=features(rr[i0:i1],cc)
        if f is None: continue
        f.update(sid=s['sid'],ds=s['ds'],t=a,y=int(k),cover=rr[i0:i1].sum()/1000/W); rows.append(f)
df=pd.DataFrame(rows); df.to_pickle('windows.pkl')
print(df.shape); print(df.groupby(['ds','y']).size()); print(df.groupby('y')[['hr','sdnn','rmssd','pnn50','cover']].median())
