from holders import *
from fetch_occ import D,dates,targets
from collections import defaultdict
s=pd.read_csv('analysis.csv',usecols='name friday signal C top first cap spread'.split())
s['priority']=s.name.map(dict(zip(N,range(32))))
assert len(s)==2899 and not s.duplicated(['name','friday']).any()
for table,key in [('holders','H'),('wide','Hwide')]:
    a=pd.read_csv(table+'.csv')
    cuts=a.drop_duplicates('cut').set_index('cut').cohort
    sel=s.signal.map(lambda v:cuts[cuts.index<v].iloc[-1])
    if key=='H':s['cohort']=sel
    assert (s.cohort==sel).all()
    s=s.merge(a[['name','cohort','H']].rename(columns={'H':key}),on=['name','cohort'],how='left',validate='m:1')
    assert s[key].notna().all()
weeks=targets[targets>=pd.Timestamp('2025-01-01')][-len([d for d in dates if d>='20250101']):]
hist=defaultdict(list)
records=[]
missing=gap=maxgap=0
for f in weeks:
    i=D.searchsorted(f-pd.Timedelta(16,'D'),side='right')-1
    d=D[i-1].strftime('%Y%m%d')
    p=Path('occ'+d+'.csv')
    if not p.exists():
        missing+=1
        gap+=1
        maxgap=max(gap,maxgap)
        continue
    gap=0
    z=pd.read_csv(p,index_col=0,keep_default_na=False)
    assert (z.values>=0).all() and set(z)==set('CC CP FC FP MC MP'.split())
    for name in N:
        if name not in z.index:continue
        row=z.loc[name]
        r=[]
        for c in 'PC':
            den=sum(row[x+c] for x in 'FCM')
            if den<=0:continue
            val=row['F'+c]/den
            h=hist[name,c][-52:]
            if len(h)>=12:r.append(sum((v<val)+0.5*(v==val) for v in h)/len(h))
            hist[name,c].append(val)
        if len(r)==2:records.append((name,str(f.date()),str(D[i].date()),d,int(min(r)>=.75)))
print('OCC planned/missing/max gap, eligible',len(weeks),missing,maxgap,len(records))
assert missing<=len(weeks)*.1 and maxgap<=4
s=s.merge(pd.DataFrame(records,columns=['name','friday','signal','previous','F']),how='left',on=['name','friday','signal'],validate='1:1')
assert (s.loc[s.F.notna(),'previous'].astype('int64').astype(str)<s.loc[s.F.notna(),'signal'].str.replace('-','')).all()
for k in ['H','Hwide','F']:
    base=s[(s[k]==1)&(s.C==1)&(s.cap==1)]
    idx=base.sort_values(['friday','spread','priority']).drop_duplicates('friday').index
    s[k+'pick']=s.index.isin(idx).astype(int)
    print(k,s[k].count(),s[k].sum(),len(base),len(idx))
s.sort_values(['friday','priority']).to_csv('sealed.csv',lineterminator='\n',index=False)
names=sorted([*glob.glob('*_form13f.zip'),*glob.glob('occ2*.csv'),'days.txt','analysis.csv','ifprices.csv','holders.csv','wide.csv','sealed.csv'])
Path('SEALED.sha256').write_text(''.join(hashlib.sha256(Path(p).read_bytes()).hexdigest()+'  '+p+'\n' for p in names))