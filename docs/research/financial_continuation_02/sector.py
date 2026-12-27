"""Read the pinned files in the directory given on command line. No automated downloads."""
import sys
import pandas as pd
import numpy as np
from pathlib import Path
root=Path(sys.argv[1])
orig=(root/'names').read_text().split()[:150]
orig.remove('GOOG')
sector=pd.read_csv(root/'constituents.csv').set_index('Symbol')
sec=sector.loc[sector['GICS Sector']=='Financials','GICS Sub-Industry']
def read(t):
    return pd.read_csv(root/(t+'.csv'),index_col=0,parse_dates=[0])['Adj Close']
cal=read('AAPL').index
names=sorted(set(orig)|set(sec.index))
p=pd.DataFrame({t:read(t) for t in names if (root/(t+'.csv')).exists()},index=cal)
p=p.where(p>0)
ret=p.pct_change(fill_method=None)
market=ret[ret.columns.intersection(orig)].mean(axis=1).where(ret[ret.columns.intersection(orig)].count(axis=1)>=75)
r=ret[ret.columns.intersection(sec.index)]
total=r.sum(axis=1)
count=r.count(axis=1)-1
peers=r.rsub(total,axis=0).div(count.where(count>=25),axis=0)
assert market.count()==3689 and len(r.columns)>25
eps=pd.read_csv(root/'epsfin.csv')
eps=eps[eps.ticker.isin(r)].copy()
eps['date']=pd.to_datetime(eps.earnings_date)
eps=eps.sort_values(['ticker','date'])
eps['clock']=eps['Earnings Date'].str.slice(11,16)
eps['n']=cal.get_indexer(eps.date)
eps['i']=eps.n+(eps.clock>='16:00').astype(int)
near=eps.groupby('ticker').date.diff().dt.days.le(45)
eps['near']=near|near.groupby(eps.ticker).shift(-1,fill_value=False)
raw=eps[(eps.n>=0)&(eps.i<len(cal))].copy()
z=raw[~raw.near & ~raw.duplicated(['ticker','i'],keep=False)&
          ((raw.clock<'09:30')|(raw.clock>='16:00'))].copy()
print('sector',len(sec),'price',r.shape[1],'unavailable',sorted(set(sec.index)-set(r)),'no earnings',sorted(set(r)-set(z.ticker)))
print('issuers',z.ticker.nunique(),'additional',len(set(z.ticker)-set(orig)),'calendar',len(raw),'valid',len(z))
z['d']=cal[z.i]
z['q']=z.d.dt.to_period('Q')
z['y']=z.d.dt.year
def at(df):
    return df.to_numpy()[z.i,df.columns.get_indexer(z.ticker)]
z['rx']=at(r)-market.to_numpy()[z.i]
def fw(df):
    return at(df.add(1).rolling(20).apply(np.prod,raw=True).shift(-21))-1
z['raw']=fw(r)
z['net']=z.raw-fw(peers)
z['g']=(z['Surprise(%)']>=10).astype(int)
z['type']=z.ticker.map(sec)
z=z[(z.y>=2011)&(z['EPS Estimate']>=.1)&z['Reported EPS'].notna()&z['Surprise(%)'].between(0,100)&(z.rx>0)&z.net.notna()].copy()
for a in z.itertuples():
    f=p[a.ticker]
    assert abs(a.raw-(f.iloc[a.i+21]/f.iloc[a.i+1]-1))<1e-10
    other=r.drop(columns=a.ticker).iloc[a.i+2:a.i+22].mean(axis=1)
    assert abs(a.net-a.raw+np.prod(1+other)-1)<1e-10
print('unpaired counts',len(z),'positive reactions with qualifying surprise')
def diff(u,field='net'):
    m=u.groupby(['q','g'])[field].mean().unstack().reindex(columns=[0,1]).dropna()
    return m, m[1]-m[0]
def boot(x):
    rng=np.random.default_rng(198)
    return np.round(np.percentile(rng.choice(x,(10000,len(x))).mean(axis=1),[2.5,97.5])*100,3)
for label,frame in [('additional',z[~z.ticker.isin(orig)]),('all',z),('ex4',z[~z.ticker.isin(['JPM','GS','MS','BAC'])]),('core',z[z.ticker.isin(['JPM','GS','MS','BAC'])])]:
    for late,u in frame.groupby(frame.y>=2018):
        m,d=diff(u)
        if not len(m):continue
        j=u[u.q.isin(m.index)].copy()
        print(label,'late' if late else 'early','n control,target',j.groupby('g').size().tolist(),'issuers',j.groupby('g').ticker.nunique().tolist(),'q,pos',len(m),sum(d>0),'arms %',np.round(m.mean().to_numpy()*100,3),'delta pp',round(100*d.mean(),3),'CI',boot(d))
        if not late:continue
        print('year CI',boot(d.groupby(d.index.year).mean()),'ex best quarter',round(100*d.drop(d.idxmax()).mean(),3))
        loo={t:diff(j[j.ticker!=t])[1].mean()*100 for t in j.ticker.unique()}
        print('leave one out',min(loo,key=loo.get),round(min(loo.values()),3),max(loo,key=loo.get),round(max(loo.values()),3))
        for field in ['raw','net']:
            for cut in ([.10,.15,.20] if field=='raw' else [.10]):
                j['hit']=j[field].ge(cut)
                print(field,cut,'hits',j.groupby('g').hit.sum().tolist(),'q-weighted rates',np.round(diff(j,'hit')[0].mean().to_numpy()*100,2))
        if label=='all':
            for key,s in u.groupby('type'):
                mm,dd=diff(s)
                print(key,len(s),len(mm),round(dd.mean()*100,2))

# Post-result tail checks. Never used to define new strategy rules.
vol=r.rolling(60).std().shift()
z['sd']=at(vol)
z['up']=z.raw.ge(.15)
z['dn']=z.raw.le(-.15)
z['pay']=z.raw.sub(.15).clip(lower=0)
def ratios(tag,f):
    print(tag,[(len(d),int(d.up.sum()),int(d.dn.sum()),round(100*d.pay.mean(),3)) for g,d in f.groupby('g')])
added=sorted(set(r)-set(orig))
for old in (True,False):
    for late in (False,True):
        f=z[(z.y>=2018)==late]
        f=f[f.ticker.isin(orig)==old]
        f=f[f.q.isin(diff(f)[0].index)].copy()
        ratios(('orig' if old else 'added')+(' late' if late else ' early'),f)
        if old:continue
        for g,ar in f.groupby('g'):
            for side in ['up','dn']:
                tails=ar[ar[side]]
                print('arm,side,N,tickers,Q',g,side,len(tails),tails.ticker.nunique(),tails.q.nunique())
        if not late:continue
        ratios('ex2020',f[f.y!=2020])
        peak=f[f.up & f.g.eq(1)].q.value_counts()
        for q in sorted(peak[peak==peak.max()].index):ratios('ex '+str(q),f[f.q!=q])
        gaps=[100*(h[h.g==1].up.mean()-h[h.g==0].up.mean()) for t in f.ticker.unique() for h in [f[f.ticker!=t]]]
        print('single issuer removal range pp',round(min(gaps),3),round(max(gaps),3))
        print('positive tails',f[f.up][['d','ticker','g','raw','net','sd']].sort_values('d').round(4).to_string(index=False))
        pos=f[f.up&f.g.eq(1)]
        print('mean returns and peers on positive tails %',100*pos.raw.mean(),100*(pos.raw-pos.net).mean())
        paired=[]
        for a in f[f.g==1].itertuples():
            if not np.isfinite(a.sd) or a.sd<=0:continue
            i=a.i
            eligible=set(added)-{a.ticker}-set(raw.loc[raw.i==i,'ticker'])
            sigma=vol.iloc[i].reindex(sorted(eligible))
            sigma=sigma[(sigma>0)&r.iloc[i+2:i+22].notna().all().reindex(sigma.index)]
            if not len(sigma):continue
            peer=np.log(sigma/a.sd).abs().idxmin()
            paired.append((a.raw,p[peer].iloc[i+21]/p[peer].iloc[i+1]-1))
        m=np.array(paired)
        print('matched N',len(m),'missing',sum(f.g==1)-len(m),'up',sum(m>=.15),'down',sum(m<=-.15),'mean %, excess above 15%',100*m.mean(axis=0),100*np.maximum(m-.15,0).mean(axis=0))
        f['terc']=f.groupby('y').sd.transform(lambda v:pd.qcut(v,3,labels=False,duplicates='drop'))
        grid=f.groupby(['y','terc','g']).agg(n=('up','size'),up=('up','mean'),dn=('dn','mean'),pay=('pay','mean')).unstack().dropna()
        print('common cells',len(grid),'matched weights',grid.n.min(axis=1).sum())
        for field in ['up','dn','pay']:
            print(field,np.round(np.average(grid[field],axis=0,weights=grid.n.min(axis=1))*100,3))

# Timing placebo. 21 sessions either side of original entry (so prior includes reaction).
w=z.copy()
peernav=(1+peers).rolling(20).apply(np.prod,raw=True)-1
w['before']=at(peernav)
w['after']=at(peernav.shift(-42))
w['current']=w.raw-w.net
w['increment']=w.current-(w.before+w.after)/2
w=w.dropna(subset=['increment'])
for label,frame in [('extra',w[w.ticker.isin(added)]),('bank',w[w.ticker.isin(['JPM','GS','MS','BAC'])])]:
    for k,u in [('early',frame[frame.y<2018]),('late',frame[frame.y>=2018]),('late-ex20',frame[(frame.y>=2018)&(frame.y!=2020)])]:
        if label=='bank':
            j=u[u.g==1]
            d=j.groupby('q').increment.mean()
        else:
            m,d=diff(u,'increment')
            j=u[(u.g==1)&u.q.isin(m.index)]
            print('sector differential timing, pp',k,len(m),round(100*d.mean(),3),boot(d))
        print(label,k,'strong events, dates, quarters, prior, current, next, difference pp, interval',len(j),j.d.nunique(),len(d),np.round(100*j.groupby('q')[['before','current','after','increment']].mean().mean().to_numpy(),3),boot(j.groupby('q').increment.mean()))
