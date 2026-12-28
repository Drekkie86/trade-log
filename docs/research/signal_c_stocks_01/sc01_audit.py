"""Extra audit after results. Second implementation of quote inclusion, ranking, costs and statuses, no SC imports."""
from pathlib import Path
import pandas as pd,numpy as np,sys,json
from collections import defaultdict, Counter
from bisect import bisect_right
from zipfile import ZipFile
from math import isclose
d=Path(sys.argv[1])
root=Path("data/backtest_cache")
def load(n):return pd.read_csv(d/("christiania_sc01_"+n+".csv"),float_precision="round_trip")
sig,z=load('signals'),load('outcomes')
def ok(q,p,x=0):
 if q is None:return False
 a,b=q["ask"],q["bid"]
 lower=q['strike']-p if q["right"]=='PUT' else p-q["strike"]
 upper=q["strike"] if q["right"]=='PUT' else p
 return (0<b<=a and min(q['bid_size'],q['ask_size'])>=1 and
  (b>=.75*a-1e-10 or a-b<=x+1e-10) and a>=lower-.0001 and b<=upper+.0001)
def read(r,when):
 p=root/"option_eod"/r.name/(when+".json")
 data=json.loads(p.read_bytes()) if p.is_file() else []
 return {(v["right"],v["strike"]):v for v in data if v["expiration"]==r.expiry}
def alt(r):
 q=read(r,r.signal)
 def eligible(v):return v and v['volume']>0 and ok(v,r.spot)
 if r.reason in ('action','no_chain','spot','calendar','band'):return False
 cs=[v for (k,v) in q if k=='CALL']
 ps=[v for (k,v) in q if k=='PUT']
 if not set(cs)&set(ps):return False
 k=min(set(cs)&set(ps),key=lambda x:(abs(x-r.spot),x))
 if abs(k/r.spot-1)>.02:return False
 atm=[q[c,k] for c in ('CALL','PUT')]
 if not all(map(eligible,atm)):return False
 m=sum((v['bid']+v['ask'])/2 for v in atm)*1.5
 wings=[]
 for c,v,t in zip(['CALL','PUT'],[cs,ps],[1,-1]):
  otm=[x for x in v if (x-r.spot)*t>0]
  if not otm:return False
  j=min(otm,key=lambda x:(abs(x-(r.spot+t*m)),x))
  if abs(abs(j-r.spot)-m)>.25*m:return False
  w=q[c,j]
  if not eligible(w) or w['bid']>q[c,k]['ask']:return False
  wings.append(w)
 cost=sum(w['ask'] for w in wings)
 assert isclose(cost*100,r.ask) and r.cap==(cost<=1.500000001)
 assert isclose(r.spread,sum(v['ask']-v['bid'] for v in wings)/cost,abs_tol=1e-9)
 return True
values=defaultdict(list)
for r in sig.itertuples():
 assert alt(r)==(r.reason=='valid'),(r.name,r.signal,r.reason)
 if np.isfinite(r.size):
  h=values[r.name,r.monthly][-52:]
  if len(h)>=12:
   assert r.large==int(np.mean(np.sign(r.size-np.array(h)))>=.5)
  values[r.name,r.monthly].append(r.size)
print('quote flags pass',len(sig))
invalid=0
for r in z.itertuples():
 q=read(r,r.entry)
 k=[('PUT',r.kp),('CALL',r.kc)]
 allowed=(r.cap==1 and r.kp<r.sx<r.kc and all(ok(q.get(x),r.sx) for x in k) and sum(q[x]['ask'] for x in k)<=1.500000001)
 assert allowed==(r.status=='ready')
 if not allowed:continue
 a=read(r,r.exit)
 v=sum(max(0,a[x]['bid']*100-2) for x in k if ok(a.get(x),r.sy,.10))
 assert abs(v*.9975/r.ye-r.proceeds)<1e-6
 invalid+=sum(1 for x in k if not ok(a.get(x),r.sy,.10) and (not a.get(x) or a[x]['bid']!=0 or a[x]['ask']<=0))
assert invalid==z.bad.sum()
print('all entry and exit decisions pass',len(z),invalid)