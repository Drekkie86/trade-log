"""Read the annual cache snapshots again with no dependency on the signal, link or account modules."""
from pathlib import Path
import pandas as pd,numpy as np,sys,json,hashlib
from zipfile import ZipFile
from decimal import Decimal as Dec
from collections import defaultdict
from bisect import bisect_left,bisect_right
b=Path(sys.argv[1])
def f(k):return b/('christiania_sc01_'+k)
def tab(k):return pd.read_csv(f(k+'.csv'),float_precision='round_trip')
sig,z,book,summary=map(tab,['signals','outcomes','ledger','accounts'])
root=Path('data/backtest_cache')
calendar=sorted(p.stem for p in (root/'option_eod/SPY').glob('*.json') if '2023-06-12'<=p.stem<='2026-11-06')
snap={}
for k in ['sources','linkinputs']:snap.update(json.loads(f(k+'.json').read_bytes()))
def read(p):
 buf=(root/p).read_bytes()
 assert hashlib.sha256(buf).hexdigest()==snap[p]
 return json.loads(buf)
def chain(t,d,e):
 p='option_eod/'+t+'/'+d+'.json'
 return {(r['right'][0],r['strike']):r for r in read(p) if r['expiration']==e}
with ZipFile(b/'christiania_xm01_fx.zip') as fx:
 a=pd.read_csv(fx.open('eurofxref-hist.csv'),dtype=str)
 rates=dict(zip(a.Date,a.USD))
 days=sorted(rates)
def rate(d):return Dec(rates[days[bisect_right(days,d)-1]])
cnt=0
for t,g in sig.groupby('name'):
 h=defaultdict(list)
 spots=defaultdict(set)
 for p in snap:
  if p.startswith('stock_eod/'+t+'_'):
   for d,v,*_ in read(p):spots[d].add(v)
 for r in g.itertuples():
  if pd.isna(r.volP):continue
  assert spots[r.signal]=={r.spot}
  q=chain(t,r.signal,r.expiry)
  assert calendar[bisect_right(calendar,str(pd.Timestamp(r.friday).date()-pd.Timedelta(days=16)))-1]==r.signal
  ranks=[]
  for w,v in [('P',r.volP),('C',r.volC)]:
   vol=sum(x['volume'] for (side,k),x in q.items() if w==side and .9*r.spot<=k<=1.1*r.spot and x['volume']>=0)
   assert vol==v
   pool=h[(r.monthly,w)]
   u=sorted(pool[-52:])
   if len(u)>=12:ranks.append((bisect_left(u,v)+bisect_right(u,v))/(2*len(u)))
   pool.append(v)
  assert r.C==int(len(ranks)==2 and min(ranks)>=.75)
  if r.valid:
   cnt+=1
   ks={p[1] for p in q if ('C',p[1]) in q and ('P',p[1]) in q}
   atm=min(ks,key=lambda k:(abs(r.spot-k),k))
   m=sum((q[w,atm]['bid']+q[w,atm]['ask'])/2 for w in 'PC')
   assert abs(m-r.distance)<1e-8
   for w,k0,sg in [('P',r.kp,-1),('C',r.kc,1)]:
    ks=[k for side,k in q if w==side and sg*(k-r.spot)>0]
    assert k0==min(ks,key=lambda k:(abs(k-(r.spot+sg*1.5*m)),k))
 for r in z[(z.name==t)&(z.status=='ready')].itertuples():
  i=calendar.index(r.signal)
  assert calendar[i+1]==r.entry and calendar[bisect_right(calendar,r.expiry)-2]==r.exit
  assert spots[r.entry]=={r.sx} and spots[r.exit]=={r.sy}
  q0=chain(t,r.entry,r.expiry)
  q1=chain(t,r.exit,r.expiry)
  buy=Dec(4)
  sold=Dec(0)
  for w,k in [('P',r.kp),('C',r.kc)]:
   v=q0[w,k]
   assert v['ask']>=v['bid']>0 and v['ask_size']>0
   buy+=Dec(str(v['ask']))*100
   u=q1.get((w,k))
   if getattr(r,w+'state')=='ok':
    assert u['ask']>=u['bid']>0 and u['bid_size']>0
    sold+=max(Dec(0),100*Dec(str(u['bid']))-2)
  assert buy<=154
  debit=buy*Dec('1.0025')/rate(r.entry)
  receipt=sold*Dec('0.9975')/rate(r.exit)
  assert abs(float(debit)-r.debit)<1e-7 and abs(float(receipt-debit)-r.net)<1e-7
print('verified ranks, wings, kept asks, credited bids, FX',cnt,(z.status=='ready').sum())
print('hash',hashlib.sha256(f('ledger.csv').read_bytes()).hexdigest())