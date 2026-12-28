"""Second calculation by the same implementer. No independent signoff."""
from collections import defaultdict
import pandas as pd,numpy as np,sys
from holders import N,K,load
from pathlib import Path
import math
bank=float(sys.argv[1])
df=pd.read_csv('merged.csv')
def agreement(a,b):
    assert abs(a-b)<0.0001,(a,b)
acct=pd.read_csv('portfolio.csv')
for a in pd.read_csv('accounts.csv').itertuples():
    if a.arm not in ['base','transfer','scan']:continue
    k={'base':'all','transfer':'C','scan':'Cscan'}[a.arm]
    b=acct[(acct.proxy=='H')&(acct.rule==k)].iloc[0]
    for v in ['buys','end','stress','active','wins']:agreement(getattr(a,v),b[v])
for r in acct.itertuples():
    d=df[df[r.proxy].notna()&(df.cap==1)]
    # Independently rebuild each decision using quote priority and a list of future cash flows.
    prev='';actual=[];flows=[]
    for f,t in d.groupby('friday'):
        if r.rule.endswith('scan'):t=t[t.C==1]
        if r.rule=='bothscan':t=t[t[r.proxy]==1]
        if t.empty:continue
        row=min(t.to_dict('records'),key=lambda a:(a['spread'],N.index(a['name'])))
        if r.rule in ['C','both'] and not row['C']:continue
        if r.rule in ['only','both'] and not row[r.proxy]:continue
        if row['status']!='ready' or row['entry']<=prev:continue
        available=bank+sum(c for when,c in flows if when<row['entry'])
        if available<row['debit']:continue
        flows.extend([(row['entry'],-row['debit']),(row['exit'],row['proceeds'])])
        actual.append((row['entry'],row['name']))
        prev=row['exit']
    agreement(r.end,bank+math.fsum(c for _,c in flows))
    assert len(actual)==r.buys
    l=pd.read_csv('decisions.csv')
    orders=l[(l.proxy==r.proxy)&(l.rule==r.rule)&(l.outcome=='ready')]
    assert actual==list(zip(orders.date,orders.stock))
print('All 18 portfolios and SC01 archived controls reconcile')
s=load('SUBMISSION')
m=load('SUMMARYPAGE').set_index('ACCESSION_NUMBER')
o=load('INFOTABLE')
o=o[o.cusip.isin(K)]
pos=defaultdict(set)
for e in o.itertuples():pos[e.key,e.cusip].add(e.leg)
s=s[s.SUBMISSIONTYPE=='13F-HR'].copy()
s['file']=pd.to_datetime(s.FILING_DATE,format='%d-%b-%Y',errors='coerce')
s['q']=pd.to_datetime(s.PERIODOFREPORT,format='%d-%b-%Y',errors='coerce')
s=s[s['q'].dt.is_quarter_end & ((s.file-s.q).dt.days.between(0,50))]
s=s.sort_values(['file','ACCESSION_NUMBER']).drop_duplicates(['CIK','q']).join(m,on='ACCESSION_NUMBER')
for table,label in [('holders','H'),('wide','Hwide')]:
    good=s[(s.ISCONFIDENTIALOMITTED.isin(['N'] if label=='H' else ['N','']))&(pd.to_numeric(s.TABLEENTRYTOTAL,errors='coerce')>0)]
    bydate={q:dict(zip(c.CIK,c.ACCESSION_NUMBER)) for q,c in good.groupby('q')}
    merged=pd.read_csv(table+'.csv')
    for day,t in merged.groupby('cohort'):
        q=pd.Timestamp(day)
        a,b=bydate[q-pd.offsets.QuarterEnd()],bydate[q]
        ids=a.keys()&b.keys()
        scores={}
        for y in t.itertuples():
            u=K[N.index(y.name)]
            before=add=leave=0
            for key in ids:
                lp=len(pos.get((a[key],u),()))
                rp=len(pos.get((b[key],u),()))
                before+=lp>0
                add+=lp==0 and rp==2
                leave+=lp==2 and rp==0
            assert (before,add,leave)==(y.before,y.enter,y.leave)
            scores[y.name]=(add-leave)/max(1,before)
        leaders=sorted(N,key=lambda v:-scores[v])[:8]
        assert all(y.H==(y.name in leaders and scores[y.name]>0 and y.enter>=3) for y in t.itertuples())
    w=df.merge(merged[['name','cohort','cut','H']].rename(columns={'H':'flagcheck'}),on=['name','cohort'])
    assert len(w)==len(df) and (w.signal>w.cut).all() and (w.flagcheck==w[label]).all()
print('960 issuer-cohort checks and holding availability pass')
e=pd.read_csv('external.csv')
assert not e.symbol.isin(N).any() and not e.duplicated(['symbol','week']).any()
m=pd.read_csv('external_results.csv')
for metric in ['scaled','abs','big']:
    delta=[]
    for week,group in e.groupby('week'):
        q=group[group.flag][metric];v=group[~group.flag][metric]
        if len(q)*len(v):delta.append(math.fsum(q)/len(q)-math.fsum(v)/len(v))
    agreement(np.mean(delta)*100,m[(m.period=='other')&(m.metric==metric)].paired.iloc[0])
print('All external primary contrasts match')