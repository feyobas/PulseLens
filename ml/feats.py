import numpy as np
FEATS=['hr','mean_rr','median_rr','sdnn','cv','rmssd','pnn50','pnn20','sd1','sd2','sd_ratio','iqr','range']
def clean(rr):
    n=len(rr); ok=(rr>=300)&(rr<=2000)
    out=ok.copy()
    for i in range(n):
        if not ok[i]: continue
        loc=rr[max(0,i-5):i+6]; loc=loc[(loc>=300)&(loc<=2000)]
        m=np.median(loc); out[i]=abs(rr[i]-m)/m<=0.2
    return out
def features(rr,contig):
    """rr: ms array (beats in window, time order); contig[i]: beat i directly follows beat i-1"""
    rr=np.asarray(rr,float); contig=np.asarray(contig,bool)
    ok=clean(rr); nn=rr[ok]
    pair=np.array([contig[i] and ok[i] and ok[i-1] for i in range(1,len(rr))],bool)
    d=np.diff(rr)[pair] if len(rr)>1 else np.array([])
    if len(nn)<20 or len(d)<10: return None
    mean=nn.mean(); sdnn=nn.std(); rmssd=np.sqrt((d**2).mean()); sdsd=d.std()
    sd1=np.sqrt(.5)*sdsd; sd2=np.sqrt(max(0,2*sdnn**2-.5*sdsd**2))
    q=np.percentile(nn,[10,25,75,90])
    return dict(hr=60000/mean,mean_rr=mean,median_rr=np.median(nn),sdnn=sdnn,cv=sdnn/mean*100,rmssd=rmssd,
        pnn50=100*(np.abs(d)>50).mean(),pnn20=100*(np.abs(d)>20).mean(),sd1=sd1,sd2=sd2,sd_ratio=sd2/max(sd1,1e-6),iqr=q[2]-q[1],range=q[3]-q[0],n=len(nn),clean=ok.mean())
