from pathlib import Path
import pandas as pd,numpy as np,sys,hashlib
base=Path(sys.argv[1])
def src(k):return base/('christiania_xm01_'+k)
def dst(k):return base/('christiania_wm01_'+k)
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
# Only CFTC position history and the sealed XM01 calendar. No ETF returns or option exits.
tables=[]
for y in range(2010,2026):
    df=pd.read_csv(dst(str(y)+'.zip'),dtype=str,encoding='latin-1')
    cols=['CFTC_Contract_Market_Code',df.columns[2],'Open_Interest_All','Lev_Money_Positions_Long_All','Lev_Money_Positions_Short_All']
    assert df.columns[2].startswith('Report_Date')
    tables.append(df[cols].set_axis(['code','date','oi','long','short'],axis=1))
df=pd.concat(tables,ignore_index=True)
df.code=df.code.str.strip()
market={'SPY':'13874A','QQQ':'209742','IWM':'239742'}
blocks=[('2013-10-01','2013-11-15'),('2018-12-22','2019-03-15'),('2023-01-31','2023-03-24'),('2025-09-30','2025-12-31')]
series={}
for c in [*market.values(),'23977A']:
    q=df[df.code==c].copy()
    q.index=pd.to_datetime(q.pop('date'))
    q=q.sort_index()
    assert q.index.is_unique and q.index.min()>=pd.Timestamp('2010-07-20')
    for k in ['oi','long','short']:q[k]=pd.to_numeric(q[k],errors='raise')
    assert (q.oi>0).all() and (q[['long','short']]>=0).all().all()
    q['change']=(q.long-q.short).diff().abs()/q.oi.shift(1)
    q.loc[~q.index.to_series().diff().dt.days.between(5,9),'change']=np.nan
    q['q75']=q.change.shift(1).rolling(104,min_periods=52).quantile(.75)
    q['n']=q.change.shift(1).rolling(104,min_periods=1).count()
    print(c,len(q),q.index.min(),q.index.max(),'valid',q.q75.count())
    series[c]=q
def signal(b,day):
    d=pd.Timestamp(day)
    c='23977A' if b=='IWM' and day<'2018-01-01' else market[b]
    def skip(status):return [c,'',status,-1]
    if any(a<=day<=z for a,z in blocks):return skip('delay')
    q=series[c]
    i=q.index.searchsorted(d-pd.Timedelta(days=7),side='right')-1
    if i<0:return skip('no_report')
    t=q.index[i]
    if (d-t).days>13:return skip('stale')
    r=q.iloc[i]
    if pd.isna(r.q75) or pd.isna(r.change):return skip('warmup')
    assert 52<=r.n<=104 and 7<=(d-t).days<=13
    return [c,t.strftime('%Y-%m-%d'),'covered',int(r.change>=r.q75)]
assert sha(src('sealed.csv'))=='98ef18d3cd6cae47bbd9c78a88517be9f720da7a0dec9289cf2f6123bf43d6ac'
a=pd.read_csv(src('sealed.csv'),dtype=str)[['fund','month','signal']]
w=pd.DataFrame([(b,'',d.strftime('%Y-%m-%d')) for b in market for d in pd.date_range('2010-01-01','2025-12-31',freq='W-WED')],columns=a.columns)
for n,g in [('monthly',a),('weekly',w)]:
    g[['code','report','coverage','hot']]=[signal(r.fund,r.signal) for r in g.itertuples()]
    assert not g.duplicated(['fund','signal']).any()
    g.to_csv(dst(n+'.csv'),index=False,lineterminator='\n')
    print(n,len(g),g.coverage.value_counts().to_dict(),sha(dst(n+'.csv')))
