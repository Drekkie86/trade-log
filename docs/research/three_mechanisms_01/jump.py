"""Additional tests of the earnings jump forecast. No simulated option fills."""
import pandas as pd
import numpy as np
from sklearn.linear_model import LogisticRegression
from pathlib import Path
import sys
root=Path(sys.argv[1])
x=pd.read_csv(root/'ew.csv',parse_dates=['report_date']).rename(columns={'report_date':'d','symbol':'t','implied_move_pct':'iv','close_move_pct':'r'})
x=x[~x.duplicated(['t','d'],keep=False)&np.isfinite(x.r)&(x.iv>0)&np.isfinite(x.iv)].sort_values(['t','d'])
x['ab']=x.r.abs()
x['gap']=x.ab-x.iv
x['hit']=(x.ab>=8).astype(int)
x['beat']=x.gap>0
by=x.groupby('t')
x['past']=by.ab.transform(lambda z:z.shift().rolling(8).mean())
x['age']=(x.d-by.d.shift(8)).dt.days
x['q']=x.d.dt.to_period('Q')
x['yr']=x.d.dt.year
v=x[x.age.le(900)].copy()
v['hi']=v.past>=5
v['cheap']=v.past>v.iv
late=v[v.yr>=2024].copy()
print('EW',len(x),x.t.nunique(),x.d.min(),x.d.max(),len(v),'early',len(v)-len(late),'largest',x.nlargest(2,'ab')[['t','d','r','iv']].to_string(index=False))
def ci(z,field='gap',key='q'):
    blocks=z.groupby(key)[field].agg(['sum','count']).to_numpy()
    a=blocks[np.random.default_rng(196).integers(len(blocks),size=(10000,len(blocks)))].sum(axis=1)
    return np.quantile(a[:,0]/a[:,1],[.0125,.9875]).round(5)
cols=['past','ab','iv','gap','hit','beat']
for title,z in [('early',v[v.yr<2024]),('late',late),('later',late[late.d>'2024-08-29'])]:
    print(title,z.groupby('hi')[cols].mean().round(4).to_string(),z.hi.value_counts().to_dict())
for key in ['hi','cheap']:
    z=late[late[key]]
    print(key,len(z),z.t.nunique(),z.q.nunique(),z[cols].mean().round(4).to_dict(),'quarter',ci(z),'issuer',ci(z,key='t'),'without',z[~z.t.isin(['AMD','TSLA'])].gap.mean(),'drop top five',z.nsmallest(len(z)-5,'gap').gap.mean())
    print(z.groupby('yr').gap.agg(['size','mean']))
print('both',late[late.hi&late.cheap].gap.agg(['size','mean']))
mix=late.groupby([np.floor(late.iv),'hi']).hit.agg(['size','mean']).unstack().dropna()
print('within implied bucket hit difference weighted by smaller arm',np.average(mix['mean'][True]-mix['mean'][False],weights=mix['size'].min(axis=1)))
for year in sorted(late.yr.unique()):
    tr=v[v.d<pd.Timestamp(year,1,1)-pd.Timedelta(days=5)]
    te=late[late.yr==year]
    if tr.hit.nunique()<2: continue
    for i,features in enumerate([['iv'],['iv','past']]):
        m=LogisticRegression().fit(tr[features],tr.hit)
        late.loc[te.index,'loss'+str(i)]=(te.hit-m.predict_proba(te[features])[:,1])**2
    print(year,len(tr),len(te))
z=late.dropna(subset=['loss0','loss1']).copy()
z['gain']=z.loss0-z.loss1
print('brier',z.groupby('yr')[['loss0','loss1','gain']].mean(),z[['loss0','loss1','gain']].mean(),ci(z,'gain'))
e=pd.read_csv(root/'et.csv')
print('ET date',e.announce_date.min(),e.announce_date.max())
e=e[(e.implied_move>0)&(e.spot_pre>0)&e.realized_move.notna()].copy()
e['cost']=e.spot_pre*e.implied_move*100
print('extreme',e.nlargest(5,'implied_move')[['ticker','announce_date','implied_move','realized_move']])
for z in [e,e[e.implied_move<1],e[e.implied_move<=.30]]:
    print('ET',len(z),z.ticker.nunique(),'realized/implied %',100*z.realized_move.abs().mean(),100*z.implied_move.mean(),'median debit',z.cost.median(),'<=100,150,300',[(z.cost<=p).sum() for p in (100,150,300)])
