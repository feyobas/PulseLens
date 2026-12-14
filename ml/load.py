import pandas as pd, numpy as np, glob, os, pickle, datetime as dt
D='/home/claude/data'
subjects=[]  # dict(sid, ds, t (s), rr (ms), contig bool(prev beat), label per beat (-1 unlabeled, 0,1, 2=physical))
# ---------- Stress-Predict ----------
lab=pd.read_csv(f'{D}/Stress-Predict-Dataset/Processed_data/Improved_All_Combined_hr_rsp_binary.csv')
tl=pd.read_excel(f'{D}/Stress-Predict-Dataset/Processed_data/Time_logs.xlsx',header=None)
hv={}
for _,r in tl.iloc[2:].iterrows():
    sid=r[0]
    if not isinstance(sid,str) or pd.isna(r[25]): continue
    d=pd.Timestamp(r[25]).date()
    try:
        a=dt.datetime.combine(d,r[16]).replace(tzinfo=dt.timezone.utc).timestamp(); b=dt.datetime.combine(d,r[17]).replace(tzinfo=dt.timezone.utc).timestamp()
        hv[int(sid[1:])]=(a,b)
    except Exception as e: pass
print('hypervent windows',len(hv))
for p in sorted(glob.glob(f'{D}/Stress-Predict-Dataset/Raw_data/S*/IBI.csv')):
    sid=int(os.path.basename(os.path.dirname(p))[1:])
    raw=open(p).read().splitlines()
    if len(raw)<3: continue
    t0=float(raw[0].split(',')[0]); a=np.array([[float(x) for x in l.split(',')] for l in raw[1:]])
    t=t0+a[:,0]; rr=a[:,1]*1000
    contig=np.r_[False, np.abs(np.diff(a[:,0])-a[1:,1])<0.1]
    L=lab[lab.Participant==sid]; m=dict(zip(L['Time(sec)'].astype(int),L.Label.astype(int)))
    y=np.array([m.get(int(round(x)),-1) for x in t])
    if sid in hv: y[(t>=hv[sid][0])&(t<hv[sid][1])]=-1
    if (y>=0).sum()<200: print('skip SP',sid,(y>=0).sum()); continue
    subjects.append(dict(sid=f'SP{sid:02d}',ds='StressPredict',t=t,rr=rr,contig=contig,y=y))
# ---------- VitaStress ----------
for d in sorted(glob.glob(f'{D}/VitaStress/data/id_*')):
    sid=os.path.basename(d)[3:11]
    r=pd.read_csv(glob.glob(f'{d}/*_rr_interval.csv')[0])
    t=pd.to_datetime(r.date,format='ISO8601',utc=True).astype('datetime64[ns, UTC]').astype('int64').values/1e9
    o=np.argsort(t,kind='stable'); t=t[o]; rr=r.rr.values[o].astype(float)
    dtt=np.diff(t); contig=np.r_[False,(dtt>=0)&(dtt<=2.0)]
    an=pd.read_csv(glob.glob(f'{d}/*_annotation.csv')[0]); an.columns=['ts','ev']
    an['t']=pd.to_datetime(an.ts,format='ISO8601',utc=True).astype('datetime64[ns, UTC]').astype('int64')/1e9
    an['ev']=an.ev.astype(str).str.lower()
    y=np.full(len(t),-1)
    def seg(start_pat,stop_pat,val):
        st=an[an.ev.str.contains(start_pat,regex=True)].t.values; sp=an[an.ev.str.contains(stop_pat,regex=True)].t.values
        for a in st:
            b=sp[sp>a]
            if len(b): y[(t>=a)&(t<b[0])]=val
    seg(r'^baseline start',r'baseline stop',0)
    seg(r'^rest: start',r'^rest: stop',0)
    seg(r'^cognitive: start',r'^cognitive: stop',1)
    seg(r'^public speaking start',r'^public speaking stop',1)
    seg(r'^physical:? start',r'^physical: stop',2)
    subjects.append(dict(sid='VS'+sid,ds='VitaStress',t=t,rr=rr,contig=contig,y=y))
for s in subjects: s['n']={k:int((s['y']==k).sum()) for k in (-1,0,1,2)}
print(len(subjects),'subjects'); print(pd.DataFrame([dict(sid=s['sid'],**{str(k):v for k,v in s['n'].items()},contig=s['contig'].mean().round(2)) for s in subjects]).describe().round(1))
pickle.dump(subjects,open('subjects.pkl','wb'))
