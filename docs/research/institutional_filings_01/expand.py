"""Post-result diagnostics, intentionally excluded from protocol evidence."""
import pandas as pd,numpy as np,glob,sys,itertools
from collections import defaultdict
from pathlib import Path
from holders import N
from scipy.stats import norm
import math
raw=[]
for path in sorted(glob.glob('occ2*.csv')):
    b=pd.read_csv(path,keep_default_na=False)
    b['date']=path[3:11]
    raw.append(b)
g=pd.concat(raw,ignore_index=True)
g=g[(g.CC+g.MC+g.FC>0)&(g.CP+g.MP+g.FP>0)].copy()
g['firmCall']=g.FC/(g.CC+g.MC+g.FC)
g['firmPut']=g.FP/(g.CP+g.MP+g.FP)
for key in ['firmCall','firmPut']:
    # Rank volume share using a separate vectorized 53-point rolling rank.
    a=g.groupby('symbol',sort=False)[key].rolling(53,min_periods=13)
    g[key+'Rank']=((a.rank(method='average')-1)/(a.count()-1)).droplevel(0)
t=g.dropna(subset=['firmPutRank','firmCallRank']).copy()
t['flag']=(t.firmCallRank>=.75)&(t.firmPutRank>=.75)
for sample in [t[t.symbol.isin(N)],t]:
    print('eligible / symbols / flagged / symbols flagged / dates',len(sample),sample.symbol.nunique(),int(sample.flag.sum()),sample[sample.flag].symbol.nunique(),sample.date.nunique())
from fetch_occ import D,targets
from hashlib import sha256
from scipy import stats
for file,h in [('sp.parquet','600dd2f649c1906c422ae1d5170abe123df2dff183e4112e6c6e5582bb38e164'),('membership_intervals.parquet','a68fc79922980db6545d2d23e2e2ad8ac90c0a03072efeeb3dcbe1f73349998b')]:
    assert sha256(Path(file).read_bytes()).hexdigest()==h
mem=pd.read_parquet('membership_intervals.parquet')
tab=[]
for f in targets:
    i=D.searchsorted(f-pd.Timedelta(16,'D'),side='right')-1
    if i<=0 or D[i-1]<pd.Timestamp('2025-01-01'):continue
    j=D.searchsorted(f,side='right')-2
    tick=mem.loc[(mem.start<=D[i])&(mem.end.isna()|(mem.end>D[i]))&(~mem.ticker.isin(N)),'ticker']
    assert tick.is_unique
    tab.append(pd.DataFrame(dict(symbol=tick,date=D[i-1].strftime('%Y%m%d'),signal=D[i],week=f,entry=D[i+1],exit=D[j],n=j-i-1)))
full=pd.concat(tab,ignore_index=True)
full=full[full.week>=full.week.unique()[12]]
x=full.merge(t[['symbol','date','flag']],on=['symbol','date'],validate='1:1')
print('possible/member-flagable',len(full),len(x),x.flag.sum(),x.symbol.nunique(),x.week.nunique(),full.groupby('week').size().min())
assert len(set(x.symbol).intersection(N))==0
x.sort_values(['week','symbol']).to_csv('external_flags.csv',index=False)
print('frozen external',sha256(Path('external_flags.csv').read_bytes()).hexdigest())
import datetime
pr=pd.read_parquet('sp.parquet',columns=['ticker','date','adj_close'],filters=[('date','>=',datetime.datetime(2024,10,1))])
assert not pr.duplicated(['ticker','date']).any()
price=pr.pivot(index='date',columns='ticker',values='adj_close').reindex(index=D,columns=x.symbol.unique())
price=price.where(price>0)
vol=np.log(price/price.shift()).rolling(60,min_periods=60).std()
def pick(panel,c):
    return panel.to_numpy()[panel.index.get_indexer(x[c]),panel.columns.get_indexer(x.symbol)]
x['sd']=pick(vol,'signal')
x['r']=pick(price,'exit')/pick(price,'entry')-1
print('missing',x.r.isna().sum(),x.sd.isna().sum(),x[x.r.isna()].flag.sum())
x=x.dropna().copy()
x['big']=(x.r.abs()>=.05).astype(float)
x['scaled']=(x.r.abs()>=2*np.sqrt(2/np.pi)*x.sd*np.sqrt(x.n)).astype(float)
x['abs']=x.r.abs()
x['quint']=x.groupby('week').sd.transform(lambda s:pd.qcut(s,5,labels=False))
x.to_csv('external.csv',index=False)
print('cases',x.symbol.nunique(),x.week.nunique(),x.groupby('flag').agg({'sd':'mean','big':['sum','count','mean'],'scaled':['sum','mean'],'abs':'mean'}).to_string())
def within(z,y):
    # Residualize on both sets of fixed effects. Two-way sandwich with cluster corrections.
    m=z[['flag',y]].astype(float).copy()
    for _ in range(50):
        old=m.copy()
        for v in ['symbol','week']:m-=m.groupby(z[v]).transform('mean')
        if (m-old).abs().max().max()<1e-11:break
    u,v=m.values.T
    beta=u@v/(u@u)
    score=pd.Series(u*(v-beta*u),index=z.index)
    var=-(score@score)*len(z)/(len(z)-1)
    for k in ['symbol','week']:
        vec=score.groupby(z[k]).sum()
        var+=vec@vec*len(vec)/(len(vec)-1)
    se=np.sqrt(max(0,var))/(u@u)
    return beta,se
def summary(q,y):
    a=q.groupby(['week','flag'])[y].mean().unstack().dropna()
    d=(a[True]-a[False]).values
    b=q.groupby(['week','quint','flag'])[y].agg(['size','mean']).unstack().dropna()
    u=b['mean'][True]-b['mean'][False]
    wt=b['size'][True]
    v=((u*wt).groupby(level=0).sum()/wt.groupby(level=0).sum()).values
    def ci(series):
        n=len(series)
        draws=np.random.default_rng(185).integers(n,size=(10000,math.ceil(n/8)))
        ids=((draws[:,:,None]+np.arange(8))%n).reshape(10000,-1)[:,:n]
        return [series.mean(),*np.percentile(series[ids].mean(axis=1),[2.5,97.5])]
    base=q.groupby('flag')[y].mean()
    return np.array([len(d)/100,base[True]-base[False],*ci(d),*ci(v),*within(q,y)])*100
rows=[]
for slice,q in [('other',x),('2025',x[x.entry.dt.year==2025]),('2026',x[x.entry.dt.year==2026]),('noGOOG',x[x.symbol!='GOOG'])]:
    for y in ['big','abs','scaled']:
        res=summary(q,y)
        print(slice,y,res.round(3))
        rows.append([slice,y,*res])
pd.DataFrame(rows,columns='period metric weeks pooled paired low high matched mlo mhi fe se'.split()).to_csv('external_results.csv',index=False)