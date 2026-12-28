from pathlib import Path
import pandas as pd,numpy as np,sys,hashlib
from zipfile import ZipFile
from collections import Counter
bank=float(sys.argv[1])
def check(f,h):
 assert hashlib.sha256(Path(f).read_bytes()).hexdigest()==h,f
check('calendar.csv','526108525e10694042d4bb293c874ad69695fbb7145703f223664b029fb59750')
check('venue.csv','cc64b94e3ecdf1e92dbe67193e071d4c210abe60834bd0350a7671d202d5c3d3')
check('fx.zip','94a5631a48939beac1bd4478b7982057fa4142902cd9ad2fbfe20ee5abca37bd')
check('ov01_pub_linked.csv','f8799603b59fede0f76eafca57306b917388bd8518bb041fcb6a144e5fbe600f')
venue=pd.read_csv('venue.csv')
a=venue.merge(pd.read_csv('calendar.csv'),on=['entry','exit','status'],validate='1:1').query("status=='ok'").copy()
assert len(a)==152 and a.unverified.sum()==a.unc.sum()==0
dates=a.entry.tolist()
with ZipFile('fx.zip') as ar:
 rates=pd.read_csv(ar.open('eurofxref-hist.csv')).set_index('Date').USD.dropna().sort_index()
def fx(d):return rates.iloc[rates.index.searchsorted(d,side='right')-1]
a=a.rename(columns={'exit':'end'})
a['f']=a.entry
a['state']=np.where(a.capped==1,'ready','cap')
a['extra']=2*1.0025/a.entry.map(fx)
a['stress_sale']=(a.cost+a.net-2*.9975/a.end.map(fx)).clip(lower=0)
a['gross']=np.nan
a['unc']=a['unresolved']=0
a['active']=np.nan
a['name']='SPY'
a['cp']='P'
a['expiry']=(pd.to_datetime(a.f)+pd.to_timedelta(a.dte,unit='D')).dt.strftime('%Y-%m-%d')
a['strike']=np.nan
def simulate(q,flag=True,relax=False,exclude=None,stress=False,active=False,noshock=False):
 cash=peak=bank
 maxdd=run=streak=0
 last='';rows=[]
 for x in q.itertuples():
  s=x.state
  if not x.flag:s='no_signal'
  elif x.f==exclude or (noshock and x.f<='2025-04-10' and x.end>='2025-03-28'):s='excluded'
  elif s in ('cap','ready') and (relax or s=='ready'):
   if active and x.active!=1:s='inactive'
   elif x.entry<=last:s='overlap'
   elif cash+1e-8<x.cost+(x.extra if stress else 0):s='cash'
   else:s='buy'
  before=cash;net=debit=sale=0.
  if s=='buy':
   assert x.entry<x.end<x.expiry and x.cost>0
   debit=x.cost+(x.extra if stress else 0)
   sale=x.stress_sale if stress else x.cost+x.net
   net=sale-debit
   cash+=net
   last=x.end
   assert cash>=-1e-6 and sale>=-1e-6
   peak=max(peak,cash);maxdd=max(maxdd,1-cash/peak)
   run=run+1 if net<0 else 0
   streak=max(run,streak)
  rows.append(dict(f=x.f,prior=x.prior,entry=x.entry,end=x.end,flag=x.flag,ticker=x.name,right=x.cp,strike=x.strike,expiry=x.expiry,reason=s,before=before,debit=debit,sale=sale,net=net,balance=cash,drawdown_pct=100*(1-cash/peak),opportunity=x.net if x.flag and (x.state=='ready' or (relax and x.state=='cap')) else np.nan))
 r=pd.DataFrame(rows)
 assert abs(bank+r.net.sum()-cash)<.00001
 return r,dict(end=cash,dd=100*maxdd,streak=streak)
summ=[];ledger=[];stat=[]
def analyze(key,x,mask=None):
 p=x.copy().sort_values('f')
 p['flag']=True if mask is None else mask
 assert p.f.is_unique and p.flag.notna().all()
 for relax in (False,True):
  r,stats=simulate(p,relax=relax)
  r['rule']=key;r['ceiling']='lifted' if relax else 'original'
  ledger.append(r)
  b=r[r.reason=='buy']
  j=r.loc[r.net.idxmax(),'f'] if r.net.max()>0 else ''
  def test(**kwargs):return simulate(p,relax=relax,**kwargs)[1]['end']
  take=p[p.flag & (p.state.isin(['ready','cap']) if relax else (p.state=='ready'))]
  summ.append(dict(rule=key,relaxed=relax,weeks=len(p),signals=int(p.flag.sum()),feasible=len(take),trades=len(b),wins=sum(b.net>0),losses=sum(b.net<0),cash=sum(r.reason=='cash'),cap=sum(r.reason=='cap'),overlap=sum(r.reason=='overlap'),**stats,best=b.net.max(),worst=b.net.min(),bestweek=j,no_best=test(exclude=j),no_shock=test(noshock=True),stress=test(stress=True),active=test(active=True) if p.active.notna().any() else np.nan,net1=b.loc[b.f<'2025','net'].sum(),net2=b.loc[b.f>='2025','net'].sum(),mean=take.net.mean(),median=take.net.median(),gain_count=sum(take.net>0),unresolved=take.unresolved.sum(),unc=take.unc.sum(),gross=take.gross.sum(min_count=1),totalnet=take.net.sum(),cashmin=r.balance.min()))
def paired(key,x):
 r=x.query("arm=='top'").set_index('f')
 c=x.query("arm=='control'").set_index('f')
 for relax in [False,True]:
  eligible=['ready','cap'] if relax else ['ready']
  keep=r.state.isin(eligible)&c.state.isin(eligible)
  i=r[keep];j=c[keep]
  diff=(i.net-j.net).reindex(dates).to_numpy()
  rng=np.random.default_rng(280126)
  k=((rng.integers(0,152,(10000,38,1))+np.arange(4))%152).reshape(10000,152)
  m=np.nanmean(diff[k],axis=1)
  lo,hi=np.nanpercentile(m,[2.5,97.5])
  stat.append(dict(sample=key,relax=relax,n=len(i),wins=sum(i.net>0),cwins=sum(j.net>0),raw=i.gross.mean(),craw=j.gross.mean(),leader=i.net.mean(),other=j.net.mean(),delta=np.nanmean(diff),lo=lo,hi=hi,leader_beats_peer=sum(i.net>j.net),underlying=i.move.mean(),same_underlying=float((i.move-j.move).abs().max()),bad=int(i.unresolved.sum()+j.unresolved.sum()),positive_underlying=sum(i.move>0),ge5=sum(i.move>=.05)))
check('broad.csv','96cca8ad7cc22fefe130b8f13855404e881cb41b52092cd17bf989800669e266')
broad=pd.read_csv('broad.csv')
assert list(broad.f)==dates and broad.high.isna().sum()==1 and pd.isna(broad.high.iloc[-1])
a['strike']=broad.strike.to_numpy()
assert abs(abs(705/769.36-520/567.08)-a.err.iloc[-1])<5.0001e-9
a.loc[a.f=='2026-10-30','strike']=705
analyze('Broad',a,broad.high.fillna(0).to_numpy()==1)
analyze('Broad_last_yes',a,broad.high.fillna(1).to_numpy()==1)
analyze('C1',a,a.flag)
analyze('C1_other',a,~a.flag)
analyze('All',a)
for source in ['pub','cache']:
 path=Path(f'ov01_{source}_linked.csv')
 if not path.exists():continue
 full=pd.read_csv(path)
 p=full[full.ok==1].copy()
 paired(source,p)
 for k,q in p.groupby('arm'):
  if k=='analog':
   high=q['rank']<=np.ceil(q.n/5)
   analyze(source+'_fifth',q,high)
   analyze(source+'_others',q,~high)
  else:analyze(source+'_'+k,q)
 analyze(source+'_allFridays',full[full.arm=='top'])
 if source=='cache':
  u=pd.read_csv('ov01_cache_puts.csv').set_index('d').puts
  v=u.shift(1).rolling(20).quantile(.8)
  valid=a.prior.map(v).notna() & a.prior.map(u).notna()
  analyze('Put_total',a[valid],a.loc[valid,'prior'].map(u)>a.loc[valid,'prior'].map(v))
  print('SPY put coverage',sum(valid))
out=pd.DataFrame(summ)
out.to_csv('summary.csv',index=False)
pd.concat(ledger).to_csv('ledger.csv',index=False,float_format='%.8f')
pd.DataFrame(stat).to_csv('paired.csv',index=False)
print(out[['rule','relaxed','signals','feasible','trades','wins','cash','end','dd','streak','no_best','no_shock','stress','mean']].round(2).to_string(index=False))
print(pd.DataFrame(stat).round(3).to_string(index=False))