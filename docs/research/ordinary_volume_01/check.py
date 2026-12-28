"""Independent arithmetic implementation, same researcher. Public SPY and local controls."""
from decimal import Decimal as D
from pathlib import Path
import pandas as pd,numpy as np,sys,json
from zipfile import ZipFile
from datetime import datetime
import pyarrow.parquet as pq
bank=D(sys.argv[1])
v=pd.read_csv('venue.csv').query("status=='ok'")
daily=pd.read_csv('c1.csv')
vv=daily.Volume.tolist()
dts=[s.replace('/','-') for s in daily['Trade Date']]
for r in v.itertuples():
 i=dts.index(r.prior)
 assert dts[i+1]==r.entry and dts[i+6]==r.exit
 sample=sorted(vv[i-20:i])
 assert bool(r.flag)==(vv[i]*5>4*sample[15]+sample[16])
assert int(v.flag.sum())==42
with ZipFile('fx.zip') as ar:
 rates=pd.read_csv(ar.open('eurofxref-hist.csv'),dtype=str).set_index('Date').USD.dropna().to_dict()
def rate(t):return D(rates[max(x for x in rates if x<=t)])
x=pd.read_csv('ov01_pub_linked.csv').query("ok==1")
legs=set()
for v in x.itertuples():
 legs.add((v.entry,v.expiry,v.strike))
 legs.add((v.end,v.expiry,v.strike))
quotes={}
for y in (2023,2024,2025):
 t=pq.read_table(f'options_{y}.parquet',columns=['date','expiration','strike','ask','bid','volume'],filters=[('type','=','put'),('date','in',sorted(set(k[0] for k in legs if k[0][:4]==str(y)))),('expiration','in',sorted(set(k[1] for k in legs)))]).to_pandas()
 for row in t.itertuples():
  k=row.date,row.expiration,row.strike
  if k in legs:
   assert k not in quotes
   quotes[k]=row
for r in x.itertuples():
 a=quotes[r.entry,r.expiry,r.strike]
 b=quotes[r.end,r.expiry,r.strike]
 assert (a.ask<=1.50)==(r.state=='ready') and r.unresolved==0
 cost=(D(str(a.ask))*100+2)*D('1.0025')/rate(r.entry)
 sale=max(0,D(str(b.bid))*100-2)*D('.9975')/rate(r.end)
 assert abs(float(sale-cost)-r.net)<1e-5 and abs(float(cost)-r.cost)<1e-5
 if r.arm=='top':
  assert r.f<r.entry and a.volume>0 and b.volume>0
print('Price checks',len(x))
z=pd.read_csv('ledger.csv')
s=pd.read_csv('summary.csv')
for (k,lim),a in z.groupby(['rule','ceiling']):
 cash=peak=bank;last='';dd=D(0)
 for r in a.itertuples():
  if r.reason=='buy':
   assert r.flag and last<r.entry<r.end<r.expiry
   assert cash>=D(str(r.debit))-D('.00001')
   cash=cash-D(str(r.debit))+D(str(r.sale))
   last=r.end
   peak=max(cash,peak);dd=max(dd,1-cash/peak)
  else:assert r.net==r.debit==r.sale==0
  assert abs(float(cash)-r.balance)<1e-5
 rec=s[(s.rule==k)&(s.relaxed==(lim=='lifted'))].iloc[0]
 assert abs(rec.end-float(cash))<.00001 and abs(float(dd*100)-rec.dd)<.00001
print('Reconciled',len(s),'separate accounts and',len(z),'weekly rows')
b=pd.read_csv('bounds.csv')
assert b.attained.all() and b.loc[~b.lifted,'high'].max()<float(bank)
print('All checks passed')