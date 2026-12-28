from pathlib import Path
import pandas as pd,numpy as np,sys
from itertools import product
p=pd.read_csv('ov01_pub_linked.csv').query("arm=='analog' and ok==1").reset_index(drop=True)
b=pd.read_csv('broad.csv')
cal=pd.read_csv('calendar.csv').query('status=="ok"').reset_index(drop=True)
assert len(p)==116 and len(cal)==152 and cal.entry.tolist()==b.f.tolist()
assert all(p.f==cal.entry.iloc[:len(p)]) and all(b.strike.iloc[:len(p)]==p.strike) and all(b.expiry.iloc[:len(p)]==p.expiry)
signals=set(p.loc[p['rank']<=np.ceil(p.n/5),'f'])
print('quotes net within cent',sum(abs(cal.net-p.net)<.01),'ceiling disagreements',sum((p.state=='ready')!=(cal.capped.iloc[:len(p)]==1)))
start=float(sys.argv[1])
outputs=[]
def bound(relax,drop):
 bank=start;held='';n=w=0
 for r in cal.iloc[:116].itertuples():
  if r.entry not in signals or (drop and r.entry=='2025-03-28') or (not relax and not r.capped):continue
  if held>=r.entry or bank<r.cost:continue
  bank+=r.net;held=r.exit;n+=1;w+=r.net>0
 h=cal.iloc[116:].copy()
 if not relax:h=h[h.capped==1]
 h=h[h.entry>held]
 floor=bank+h.net.clip(upper=0).sum()
 # Even an unconstrained sequence of all losses can still fund any future debit.
 # Otherwise the outer limits may be loose. Validate the paths directly.
 def solve(sign):
  states={held:(bank,())}
  for r in h.itertuples():
   prior=max([v for d,v in states.items() if d<r.entry],key=lambda v:sign*v[0])
   states[r.exit]=(prior[0]+r.net,prior[1]+(r.Index,))
  result,path=max(states.values(),key=lambda v:sign*v[0])
  funds=bank;last=held
  for i in path:
   row=h.loc[i]
   assert last<row.entry
   if funds<row.cost:return result,False
   funds+=row.net;last=row.exit
  assert abs(funds-result)<1e-6
  return result,True
 lo,okl=solve(-1);hi,okh=solve(1)
 if floor<h.cost.max():
  # Exact balance paths. At each step keep every affordable new debit,
  # plus every no-alert continuation. Batch the tree to cap peak RAM.
  rr=list(h.itertuples())
  assert all(x.exit<y.entry for x,y in zip(rr,rr[2:]))
  def enumerate_cash(j,cash,locked):
   if j==len(rr):
    return min(cash.min(initial=np.inf),locked.min(initial=np.inf)),max(cash.max(initial=-np.inf),locked.max(initial=-np.inf))
   if len(cash)+len(locked)>80000:
    parts=[enumerate_cash(j,c,l) for c,l in zip(np.array_split(cash,2),np.array_split(locked,2))]
    return min(t[0] for t in parts),max(t[1] for t in parts)
   r=rr[j]
   if j>0 and rr[j-1].exit<r.entry:cash,locked=np.concatenate((cash,locked)),np.empty(0)
   return enumerate_cash(j+1,np.concatenate((cash,locked)),cash[cash>=r.cost]+r.net)
  x,y=enumerate_cash(0,np.array([bank]),np.empty(0))
  assert x>=lo-1e-6 and y<=hi+1e-6
  if okl:assert abs(x-lo)<1e-5
  if okh:assert abs(y-hi)<1e-5
  lo,hi,okl,okh=x,y,True,True
 return dict(lifted=relax,drop_anchor=drop,known_buys=n,known_wins=w,known_end=bank,remaining=len(h),loss_floor=floor,max_debit=h.cost.max(),low=max(0,lo),high=hi,attained=okl and okh)
for relax,drop in product([False,True],repeat=2):outputs.append(bound(relax,drop))
res=pd.DataFrame(outputs)
res.to_csv('bounds.csv',index=False)
print(res.round(2).to_string(index=False))