from pathlib import Path
import pandas as pd,numpy as np,sys,hashlib
base=Path(sys.argv[1])
def src(k):return base/('christiania_xm01_'+k)
def dst(k):return base/('christiania_wm01_'+k)
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
import json
seed=185
def fixed(f,h):
    assert sha(f)==h
    return pd.read_csv(f)
m=fixed(dst('monthly.csv'),'fb7538e00f67d942312edb4b9d848c56db9bfd1112d262c9d5209c9d89275b78')
w=fixed(dst('weekly.csv'),'3ebeea78bd02f66a34e91d8c35049c16bf15f3b136eb442a72321797c6b7c862')
a=fixed(src('opportunities.csv'),'7b3670073c44a987d98fe2347de48ee6da2d4c1eb0073b413fd6c482453e9a7e')
o=a.merge(m,on=['fund','month','signal'],how='left',validate='one_to_one')
assert len(o)==543 and o.hot.notna().all()
prices={}
for b,h in zip(['SPY','QQQ','IWM'],['f82ecd41fefae34a37fac093ef88c75436e36951ac2f8cb6b018a239c484bab2','7461455c6c39c4bd0b2680af2ccccb165dd71a647578b2c1cc6821276a1bcfdb','82fc9466db854abf18d1648dd9cc4332c56f83e7fb24c51bee4cb86c7f3e11bb']):
    f=src(b+'.chart')
    assert sha(f)==h
    data=json.loads(f.read_bytes())['chart']['result'][0]
    p=pd.Series(data['indicators']['quote'][0]['close'],index=pd.to_datetime(data['timestamp'],unit='s').normalize()).loc[:'2025']
    assert p.index.is_unique and p.notna().all()
    prices[b]=p
    if b!='SPY':assert prices['SPY'].loc['2010':].index.equals(p.loc['2010':].index)
trials=[]
for r in w[w.hot>=0].itertuples():
    p=prices[r.fund]
    if pd.Timestamp(r.signal) not in p.index:continue
    i=p.index.get_loc(pd.Timestamp(r.signal))
    if i+11>=len(p):continue
    ret=p.iloc[i+11]/p.iloc[i+1]-1
    hurdle=2*np.sqrt(10*np.mean((np.diff(p.iloc[i-20:i+1])/p.iloc[i-20:i].to_numpy())**2))
    trials.append(dict(fund=r.fund,signal=r.signal,entry=p.index[i+1].strftime('%Y-%m-%d'),exit=p.index[i+11].strftime('%Y-%m-%d'),year=p.index[i+1].year,hot=r.hot,extreme=int(abs(ret)>=hurdle),ret=ret,hurdle=hurdle))
wk=pd.DataFrame(trials)
wk.to_csv(dst('weekly_audit.csv'),index=False,lineterminator='\n')
def bounds(arr):
    v=arr[np.isfinite(arr)]
    if not len(v):return 'NA'
    return [*np.round(np.percentile(v,[2.5,97.5]),5).tolist(),len(arr)-len(v)]
def resample(t):
    return t[np.random.default_rng(seed).integers(len(t),size=(10000,len(t)))].sum(axis=1)
def contrast(key,t,y):
    if t.empty:return
    stats=[]
    for yr,g in t.groupby('year'):
        p=g[g.hot==1][y]
        n=g[g.hot==0][y]
        stats.append([len(p),p.sum(),len(n),n.sum()])
    st=np.array(stats)
    def means(t):
        with np.errstate(divide='ignore',invalid='ignore'):
            return t[...,1]/t[...,0],t[...,3]/t[...,2]
    h,c=means(st.sum(axis=0))
    u,v=means(resample(st))
    print(key,y,'hot N,sum cold N,sum',np.round(st.sum(axis=0),3),'avg /avg diff',np.round([h,c,h-c],5),'CI diff',bounds(u-v),'hotCI',bounds(u))
    if y=='net':
        inc=np.where(t.hot.eq(1),0,-t.net)
        paired=t.assign(inc=inc).groupby('year').inc.agg(['sum','count']).to_numpy()
        d=resample(paired)
        print(' paired overall +/trade',round(inc.mean(),4),bounds(d[:,0]/d[:,1]),'random tail',rnd(t))
def rnd(t):
    vals=t.sort_values(['entry','fund']).net.to_numpy()
    amt=int(t.hot.sum())
    if not amt:return None
    r=np.random.default_rng(seed)
    sums=np.array([r.choice(vals,size=amt,replace=False).sum() for _ in range(10000)])
    return np.mean(sums>=t.loc[t.hot==1,'net'].sum()-1e-6)
mkt=o[o.hot>=0].copy()
print('coverage all',o.coverage.value_counts().to_dict(), 'months',mkt.month.nunique())
print('weekly',len(wk),wk.signal.nunique(),'hot dates',wk[wk.hot==1].signal.nunique(),'months hot',mkt[mkt.hot==1].month.nunique())
for key,t in [('week',wk),('priced',mkt),('flagged',mkt[mkt.flag==1]),('same dates',mkt[mkt.groupby('month').hot.transform('nunique')==2])]:
    contrast(key,t,'extreme')
    for b,g in t.groupby('fund'):
        print(b,'extreme counts',g.groupby('hot').extreme.agg(['sum','size']).values.flatten().tolist())
    for z in [t[t.year<2019],t[t.year>=2019]]:
        print('split',z.groupby('hot').extreme.agg(['sum','size']).values.flatten().tolist())
print('equal weighted within-date differences')
mixed=mkt.groupby(['month','hot']).extreme.mean().unstack().dropna()
print(len(mixed),mixed.mean().to_dict(),(mixed[1]-mixed[0]).mean())
ok=mkt[(mkt.cap==1)&(mkt.status=='ready')].copy()
for key,t in [('pairs',ok),('flaggedpairs',ok[ok.flag==1]),('monthly',ok[ok.top==1]),('primary',ok[(ok.top==1)&(ok.flag==1)]),('IWM',ok[(ok.fund=='IWM')&(ok.flag==1)])]:
    contrast(key,t,'net')
    print('wins bad baditm by hot',t.groupby('hot')[['win','bad','bad_itm']].sum().values.flatten().tolist())
    if key=='pairs':
        print(t.groupby(['fund','hot']).net.agg(['size','mean','sum']).round(2).to_string())
print('audit',sha(dst('weekly_audit.csv')))