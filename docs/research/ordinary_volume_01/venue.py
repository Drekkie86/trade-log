from pathlib import Path
import pandas as pd,numpy as np,hashlib
def check(f,h):
 assert hashlib.sha256(Path(f).read_bytes()).hexdigest()==h,f
check('days.txt','f661aed7c602869482ea40590e1deadba5892b12184cc3bf5bbfab52b8eaa518')
check('calendar.csv','526108525e10694042d4bb293c874ad69695fbb7145703f223664b029fb59750')
check('c1.csv','551a9c1012da5691d018aef034e97b065691808c2426ee48f7e1600c911f732d')
for line in Path('SEALED.sha256').read_text().splitlines():
 h,f=line.split()
 if f in ['1m.csv','priors.csv']:check(f,h)
p=pd.read_csv('1m.csv',low_memory=False)
for s in ('buy','sell'):
 cols=[k for k in p.columns if k.endswith('_'+s+'_vol')]
 assert len(cols)==17 and p[cols].notna().all().all()
 p[s]=p[cols].sum(axis=1)
assert (p.buy==p.sell).all()
q=p[(p.option_symbol==p.underlying)&(p.series_type=='S')&p.security_type.isin([1,2])].copy()
q['expiry']=pd.to_datetime(q.expiration_date,format='%Y%m%d').dt.strftime('%Y-%m-%d')
q=q.rename(columns={'call_or_put':'cp','underlying':'name','strike_price':'strike'})
m=pd.read_csv('priors.csv').merge(q,how='left',on=['name','cp','expiry','strike'],validate='1:1')
v=m[m.buy>0].sort_values(['buy','spread','name','expiry','cp','strike'],ascending=[False,True,True,True,True,True]).reset_index(drop=True)
print('Rows with activity',len(v),'matched',m.buy.count())
w=v.query('name=="SPY" and strike==520 and cp=="P" and expiry=="2025-04-17"')
print('rank',w.index[0]+1,'volume',w.buy.item())
print(v[['name','expiry','cp','strike','buy']].head(3).to_string(index=False))
cal=pd.read_csv('calendar.csv',usecols=['entry','exit','status'])
D=pd.to_datetime(Path('days.txt').read_text().split(),format='%Y%m%d').strftime('%Y-%m-%d').tolist()
a=pd.read_csv('c1.csv')
assert set(a.Exchange)=={'CBOE'} and set(a['Options Class'])=={'SPY'}
a.index=pd.to_datetime(a['Trade Date']).dt.strftime('%Y-%m-%d')
assert a.index.is_unique and a.index.is_monotonic_increasing and set(a.index[a.index>=D[0]])==set(D)
a['threshold']=a.Volume.shift(1).rolling(20).quantile(.8)
cal['prior']=[D[D.index(d)-1] for d in cal.entry]
for k in ['Volume','threshold']:cal[k]=cal.prior.map(a[k])
assert not cal.threshold.isna().any()
cal['flag']=cal.Volume>cal.threshold
assert len(cal)==171 and sum(cal.status=='ok')==152
cal.to_csv('venue.csv',index=False,lineterminator='\n')
print('frozen venue',hashlib.sha256(Path('venue.csv').read_bytes()).hexdigest())
print(cal.groupby(['status','flag']).size())
print(cal[cal.entry=='2025-03-28'])