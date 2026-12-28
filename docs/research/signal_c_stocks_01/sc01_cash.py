from sc01_core import *
assert sha(out('outcomes.csv'))==sys.argv[2]
start=float(sys.argv[3])
z=pd.read_csv(out('outcomes.csv'),float_precision='round_trip')
def play(v,key='net',omit=None):
 last=''
 cash=peak=start
 dd=losing=worst=0
 rows=[]
 for t in v:
  assert t['cap']==1
  status=t['status']
  if t['friday']==omit:status='omit'
  elif t['entry']<=last:status='overlap'
  elif status=='ready':
   pay=t['stress_debit'] if key=='stress' else t['debit']
   if key=='active' and t['active_entry']!=1:status='inactive'
   elif cash<pay:status='funds'
   else:
    pnl=t[key]
    if t['entry']=='':raise ValueError()
    last=t['exit']
    cash+=pnl
    assert cash>=-1e-8
    losing=losing+1 if pnl<0 else 0
    worst=max(losing,worst)
    peak=max(peak,cash)
    dd=max(dd,1-cash/peak)
  rows.append(dict(t,decision=status,balance=cash if status=='ready' else np.nan))
 return rows,cash,dd,worst
plans={'base':z.top==1,'transfer':(z.top==1)&(z.C==1),'scan':z['first']==1,
 'transferCheap':(z.top==1)&z.both,'scanCheap':z.costfirst==1}
book=[]
stats=[]
for code,cond in plans.items():
 tab=z[cond].sort_values('entry')
 assert tab.friday.is_unique
 v=tab.to_dict('records')
 a,end,dd,streak=play(v)
 book.extend([dict(r,arm=code) for r in a])
 buys=[r for r in a if r['decision']=='ready']
 best=max(buys,key=lambda r:r['net']) if buys else None
 omit=best['friday'] if best and best['net']>0 else None
 s=dict(arm=code,selected=len(v),buys=len(buys),wins=sum(r['net']>0 for r in buys),end=end,drawdown=100*dd,streak=streak,minimum=min([start]+[r['balance'] for r in buys]),best=omit,
        no_best=play(v,omit=omit)[1],stress=play(v,'stress')[1],active=play(v,'active')[1],marked=play(v,'marked')[1],
        no_TSLA_AMD=play([r for r in v if r['name'] not in ['TSLA','AMD']])[1],
        bad=sum(r['bad'] for r in buys),unc=sum(r['unc'] for r in buys))
 stats.append(s)
 print(code,dict(Counter(r['decision'] for r in a)),[(r['name'],r['entry'],round(r['net'],2)) for r in sorted(buys,key=lambda r:-r['net'])[:3]])
s=pd.DataFrame(stats)
print(s.round(2).to_string(index=False))
write(s,'accounts')
a=pd.DataFrame(book)
keep=['arm','name','signal','entry','exit','expiry','kp','kc','C','large','cheap','decision','debit','proceeds','net','balance','bad','unc','extreme']
a.loc[a.decision!='ready',['debit','proceeds','net','balance','bad','unc']]=np.nan
write(a[keep].round(6),'ledger')