"""Python 3 with numpy and pandas. Supply input directory as argument, see PROTOCOL.md."""
import sys
from pathlib import Path
import numpy as np
import pandas as pd
root=Path(sys.argv[1])
names=(root/'names').read_text().split()[:150]
names.remove('GOOG')
def read(t):
    return pd.read_csv(root/(t+'.csv'),index_col=0,parse_dates=[0])['Adj Close']
cal=read('AAPL').index
assert cal.is_unique and cal.is_monotonic_increasing
price=pd.DataFrame({t:read(t) for t in names if (root/(t+'.csv')).exists()},index=cal)
price=price.where(price>0)
ret=price.pct_change(fill_method=None)
market=ret.mean(axis=1).where(ret.count(axis=1)>=75)
ex=ret.sub(market,axis=0)
print('panel',price.shape,cal.min(),cal.max(),'missing',sorted(set(names)-set(price)), 'usable days',market.count())
eps=pd.read_csv(root/'eps.csv',nrows=20000)
eps=eps[eps.ticker.isin(price)].copy()
eps['date']=pd.to_datetime(eps.earnings_date)
eps=eps.sort_values(['ticker','date'])
eps['clock']=eps['Earnings Date'].str.slice(11,16)
eps['n']=cal.get_indexer(eps.date)
eps['i']=eps.n+(eps.clock>='16:00').astype(int)
near=eps.groupby('ticker').date.diff().dt.days.le(45)
eps['near']=near|near.groupby(eps.ticker).shift(-1,fill_value=False)
raw=eps[(eps.n>=0)&(eps.i<len(cal))].copy()
valid=raw[~raw.near & ~raw.duplicated(['ticker','i'],keep=False)&
          ((raw.clock<'09:30')|(raw.clock>='16:00'))].copy()
print('release records on calendar',len(raw),'valid',len(valid),'close stamps',(valid.clock=='16:00').sum())
def horizon(offset,h):
    # Return from close i+offset to close i+offset+h. No bridging missing sessions.
    return (ret+1).rolling(h).apply(np.prod,raw=True).sub((market+1).rolling(h).apply(np.prod,raw=True),axis=0).shift(-offset-h)
def lookup(df,x):
    return df.to_numpy()[x.i,price.columns.get_indexer(x.ticker)]
valid['move']=lookup(ret,valid)
valid['rx']=lookup(ex,valid)
valid['abs']=valid.move.abs()
valid['pre']=lookup(horizon(-21,20),valid)
valid['instant']=lookup(horizon(0,20),valid)
valid['out']=lookup(horizon(1,20),valid)
valid['d']=cal[valid.i]
a=valid[(valid['EPS Estimate']>=.1)&valid['Reported EPS'].notna()&valid['Surprise(%)'].between(0,100)&(valid.rx>0)&valid.out.notna()].copy()
a['g']=(a['Surprise(%)']>=10).astype(int)
a['stratum']=np.searchsorted([.02,.04,.08],a.rx)
v=valid.dropna(subset=['move']).copy()
v['hit']=(v['abs']>=.08).astype(int)
v['right']=(v.move>=.08).astype(int)
v['left']=(v.move<=-.08).astype(int)
v['wing']=(v['abs']-.05).clip(lower=0)
v['call']=(v.move-.05).clip(lower=0)
v['put']=(-v.move-.05).clip(lower=0)
by=v.groupby('ticker')
v['past']=by['abs'].transform(lambda x:x.shift().rolling(8).mean())
v['hits']=by.hit.transform(lambda x:x.shift().rolling(8).sum())
v['age']=(v.d-by.d.shift(8)).dt.days
hist=v.groupby('d').hit.agg(['sum','count']).cumsum().shift()
v['base']=v.d.map(hist['sum']/hist['count'])
b=v[v.age.le(900)&v.past.notna()].copy()
b['g']=(b.past>=.05).astype(int)
b['out']=b.hit
b['pred']=(b.hits+4*b.base)/12
b['brier']=(b.pred-b.hit)**2
b['null']=(b.base-b.hit)**2
b['gain']=b.null-b.brier
shock=ex.le(-.04)
eligible=shock & ~shock.shift(1,fill_value=False).rolling(5,min_periods=1).max().astype(bool)
c=eligible.stack()
c=c[c].rename('ok').rename_axis(['d','ticker']).reset_index()
c['i']=cal.get_indexer(c.d)
c['rx']=lookup(ex,c)
c['out']=lookup(horizon(1,5),c)
c['instant']=lookup(horizon(0,5),c)
c['stratum']=np.searchsorted([.05,.06,.08,.12],-c.rx)
c['g']=np.nan
for t,r in c.groupby('ticker'):
    good=valid.loc[valid.ticker.eq(t),'i'].to_numpy()
    allidx=raw.loc[raw.ticker.eq(t),'i'].to_numpy()
    idx=r.i.to_numpy()
    if not len(good): continue
    gap=idx[:,None]-good
    other=((gap>0)&(gap<=130)).any(axis=1)&(np.abs(idx[:,None]-allidx)>2).all(axis=1)
    c.loc[r.index,'g']=np.where(np.isin(idx,good),0,np.where(other,1,np.nan))
print('shocks separated',len(c),'unclassified',c.g.isna().sum())
c=c.dropna(subset=['g','out']).copy()
c['g']=c.g.astype(int)

def boot(x):
    rng=np.random.default_rng(196)
    return np.round(100*np.quantile(rng.choice(x,(10000,len(x))).mean(axis=1),[.05/6,1-.05/6]),4)
def paired(x,field='out',keys=('q',)):
    m=x.groupby([*keys,'g'])[field].mean().unstack().dropna()
    return m, m[1]-m[0]
def report(tag,x):
    x=x[x.d.dt.year.between(2011,2024)].copy()
    x['year']=x.d.dt.year
    x['q']=x.d.dt.to_period('Q')
    for period,u in x.groupby(x.year>=2018):
        m,delta=paired(u)
        j=u[u.q.isin(m.index)].copy()
        print(tag, 'late' if period else 'early','eligible',len(u),'paired n (control,target)',j.groupby('g').size().tolist(),'issuers',j.ticker.nunique(),'Q',len(m),'positive',(delta>0).sum(),'means %, delta pp, CI',np.round(m.mean().to_numpy()*100,4),round(delta.mean()*100,4),boot(delta))
        if not period: continue
        yr=delta.groupby(delta.index.year).mean()
        print('annual pp',np.round(yr.to_numpy()*100,3),'yearCI',boot(yr),'ex AMD TSLA',round(100*paired(u[~u.ticker.isin(['AMD','TSLA'])])[1].mean(),4),'ex best Q',round(100*delta.drop(delta.idxmax()).mean(),4))
        top=j.loc[j.g==1,'out'].idxmax()
        print('drop one best',100*paired(j.drop(top))[1].mean(),'target positive or hit %',100*(j[j.g==1].out>0).mean())
        if tag=='B':
            print('by group means %',j.groupby('g')[['abs','right','left','wing','call','put','pred','base','brier','null']].mean().mul(100).round(4).to_string())
            print('Brier forecast, benchmark',j.brier.mean(),j.null.mean(),'gain pp CI',boot(j.groupby('q').gain.mean()))
            w=j[j.g==1]
            print('top 5 share wings',w.wing.nlargest(5).sum()/w.wing.sum(),'largest issuer share',w.groupby('ticker').wing.sum().max()/w.wing.sum(),'target issuers',w.ticker.nunique())
            print('mean wing per Q %',paired(u,'wing')[0].mean().to_numpy()*100)
        else:
            for field in (['pre'] if tag=='A' else [])+['rx','instant']:
                print(field,paired(u,field)[0].mean().to_numpy()*100)
            strat=paired(u,keys=('q','stratum'))[1]
            print('size adjusted pp',100*strat.groupby(level=0).mean().mean(),'paired cells',len(strat),'target net pp',100*m[1].mean()-np.array([.1,.5]),'target CI',boot(m[1]))
    return x
for tag,frame in zip('ABC',[a,b,c]):
    report(tag,frame)

# Diagnostics requested in B2 plus post-result data-quality audit.
from sklearn.linear_model import LogisticRegression
bb=b[b.d.dt.year>=2011].copy()
bb['vol']=lookup(ret.rolling(60).std().shift(2),bb)
bb['stale']=v.groupby('ticker').past.shift(1).reindex(bb.index)
bb['year']=bb.d.dt.year
bb['q']=bb.d.dt.to_period('Q')
bb=bb.dropna(subset=['vol','stale'])
late=bb[bb.year>=2018].copy()
same=paired(late,keys=('ticker',))[1]
print('same firm',len(same),same.mean(),(same>0).sum())
for y in sorted(late.year.unique()):
    tr=bb[bb.year<y]
    te=late[late.year==y]
    for k,fields in enumerate([['vol'],['vol','past'],['vol','stale']]):
        model=LogisticRegression().fit(100*tr[fields],tr.hit)
        late.loc[te.index,'L'+str(k)]=(model.predict_proba(te[fields]*100)[:,1]-te.hit)**2
print(late.groupby('year')[['L0','L1','L2']].mean(),late[['L0','L1','L2']].mean())
print('vol improvement pp CI',boot((late.L0-late.L1).groupby(late.q).mean()))
ew=pd.read_csv(root/'ew.csv',parse_dates=['report_date'])
overlap=valid.merge(ew,left_on=['ticker','date'],right_on=['symbol','report_date']).dropna(subset=['move'])
error=(overlap.move*100-overlap.close_move_pct).abs()
print('overlap',len(error),'within 0.25pp',sum(error<=.25),'over 2pp',sum(error>2))
et=pd.read_csv(root/'et.csv',parse_dates=['announce_date'])
joint=et.merge(ew,left_on=['ticker','announce_date'],right_on=['symbol','report_date']).dropna(subset=['implied_move'])
print('overlap ET',len(joint),'abs return within .25pp',((joint.realized_move*100-joint.close_move_pct.abs()).abs()<=.25).sum(),'median absolute implied diff',(joint.implied_move*100-joint.implied_move_pct).abs().median())
print('max abs event',v.loc[v.move.abs().idxmax(),['ticker','d','move']].to_dict())
print('A extremes',a.out.min(),a.out.max(),'C extremes',c.out.min(),c.out.max())
# Audits independent direct price ratios, clock / vintage and rolling histories.
for z,h in [(a,20),(c,5)]:
    for row in z.itertuples():
        t=row.i+1
        check=price[row.ticker].iloc[t+h]/price[row.ticker].iloc[t]-(1+market.iloc[t+1:t+h+1]).prod()
        assert abs(check-row.out)<1.e-10
for t,r in v.groupby('ticker'):
    assert r.d.is_monotonic_increasing and r.d.is_unique
    assert np.allclose(r['abs'].rolling(8).mean().shift(),r.past,equal_nan=True)
    for row in r.itertuples():
        assert (row.clock<'09:30' and row.d==row.date) or (row.clock>='16:00' and row.d>row.date)
print('direct horizon and alignment audits passed')

# Post hoc attribution, linear probability slopes / return contrasts. No causal inference.
def within(z,y,t='ticker'):
    z=z.dropna(subset=[y,'g']).copy()
    f=pd.get_dummies(z[[t,'q']].astype(str),dtype=float).to_numpy()
    a=z[['g',y]].to_numpy(dtype=float)
    u=a-f@np.linalg.lstsq(f,a,rcond=None)[0]
    slope=u[:,0]@u[:,1]/(u[:,0]@u[:,0])
    score=u[:,0]*(u[:,1]-slope*u[:,0])/(u[:,0]@u[:,0])
    def meat(keys):
        return (z.assign(score=score).groupby(keys).score.sum()**2).sum()
    se=np.sqrt(max(0,meat(t)+meat('q')-meat([t,'q'])))
    print('issuer+Q',y,len(z),round(100*slope,4),'two-way asymptotic SE pp',round(100*se,4))
for f in [a,b,c]:
    z=f[f.d.dt.year>=2018].copy()
    z['q']=z.d.dt.to_period('Q')
    within(z,'out')
ew=ew.sort_values(['symbol','report_date'])
ew['ab']=ew.close_move_pct.abs()
ew['q']=ew.report_date.dt.to_period('Q')
ew['g']=ew.groupby('symbol').ab.transform(lambda r:r.shift().rolling(8).mean())
ew=ew[(ew.report_date-ew.groupby('symbol').report_date.shift(8)).dt.days<=900].copy()
ew['g']=ew.g.ge(5).astype(int)
ew['hit']=ew.ab.ge(8).astype(int)
within(ew,'hit','symbol')
print('calendar coverage',len(cal),'gaps in prices',sum(price.apply(lambda s:s.loc[s.first_valid_index():s.last_valid_index()].isna().sum())))
print('EW earliest eligible',ew.report_date.min(),'peak rate for eligible high', (ew.loc[ew.g==1,'beat_implied']==1).mean())
