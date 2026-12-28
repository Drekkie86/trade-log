from pathlib import Path
import numpy as np,pandas as pd,pyarrow.parquet as pq,hashlib
file='spy_chains.parquet'
assert hashlib.sha256(Path(file).read_bytes()).hexdigest()=='62398ed2f2471a574b25c8876bd90e8d988bfabe5732ab36e3a2af0c264b5bb9'
v=pd.read_csv('venue.csv').query("status=='ok'").merge(pd.read_csv('calendar.csv',usecols=['entry','dte','err']),on='entry')
q=pq.read_table(file,columns=['date','type','expiration','strike','volume'],filters=[('date','in',v.prior.tolist()),('type','=','put'),('volume','>',0),('date','<=','2026-10-26')]).to_pandas()
assert not q.duplicated(['date','expiration','strike']).any()
price=pd.read_parquet('underlying_prices.parquet',columns=['date','close']).set_index('date').close.to_dict()
import json,datetime
stock={d['t']:d['c'] for d in json.load(open("stk.json"))['data']}
a=json.load(open("y2.json"))['chart']['result'][0]
yahoo={str(datetime.datetime.fromtimestamp(d,datetime.timezone.utc).date()):round(z,2) for d,z in zip(a['timestamp'],a['indicators']['quote'][0]['close']) if z}
assert all(stock[d]==yahoo[d]==price.get(d,stock[d]) for d in v.prior)
price.update(stock)
picks=pd.read_csv('ov01_pub_picks.csv').query('arm=="analog" and ok==1').set_index('f')
data=[]
for r in v.itertuples():
 e=str((pd.Timestamp(r.entry)+pd.Timedelta(days=r.dte)).date())
 pool=q[(q.date==r.prior)&(q.expiration==e)]
 possible=[]
 for k in pool.strike:
  for sign in (-1,1):
   s=round(k/(520/567.08+sign*r.err),2)
   if .90*s<=k<s and abs(abs(k/s-520/567.08)-r.err)<=5.0001e-9:possible.append((k,s))
 possible=sorted(set(possible))
 if r.prior in price:possible=[(k,s) for k,s in possible if abs(price[r.prior]-s)<1e-5]
 row={'f':r.entry,'prior':r.prior,'expiry':e,'matches':len(possible),'available':len(pool)}
 if len(possible)==1:
  k,s=possible[0]
  live=pool[(pool.strike>=.9*s)&(pool.strike<s)]
  target=live[live.strike==k].volume.item()
  if r.entry in picks.index:
   pick=picks.loc[r.entry]
   assert k==pick.strike and e==pick.expiry and target==pick.v0
  rank=int(1+(live.volume>target).sum())
  row.update(strike=k,spot=s,rank=rank,n=len(live),high=int(rank<=np.ceil(len(live)/5)))
 data.append(row)
b=pd.DataFrame(data)
print('identified',b.matches.value_counts())
print('unknown',b[b.matches!=1].head(15))
print('first part',len(picks),'dated checks',len(set(b[b.matches==1].f)&set(picks.index)))
print(b.groupby([b.prior>'2025-12-12','high']).size())
b.to_csv('broad.csv',index=False,lineterminator='\n')
print(hashlib.sha256(Path('broad.csv').read_bytes()).hexdigest())