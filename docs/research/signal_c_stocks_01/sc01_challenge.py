from sc01_stats import *
from scipy.stats import beta
def fixed(g,y):
 w=pd.get_dummies(g[['name','friday']],dtype=float).values
 for k in [[],['distpct','shock','report']]:
  a=g[['C']+k].astype(float)
  x=np.column_stack([a.values,w])
  take=np.isfinite(x).all(axis=1)
  print('within',y,k,take.sum(),np.linalg.lstsq(x[take],g[y].values[take],rcond=None)[0][0])
if pub:raise SystemExit
fixed(z,'extreme')
fixed(o,'net')
v=o[o.C==1]
print('hurdle, losses, gross wins and payoff',v.net.median(),v[v.net<0].net.sum(),v[v.net>0].net.sum(),v.net.mean(),v[v.net<0].net.mean(),v[v.net>0].net.mean())
print('by group',o.groupby(['C','cheap','large']).net.agg(['size','sum','mean']).round(2).to_string())
print('no intel',o[o.name!='INTC'].groupby(['C','cheap','large']).net.agg(['size','sum','mean']).round(2).to_string())
print('no intel large',v[v.name!='INTC'].groupby('large').net.mean())
print('no intel 2026',v[(v.name!='INTC')&(v.year==2026)].net.mean())
print('zero group bound',beta.ppf(.9875,1,35))
print('report',len(ev),sum(map(len,ev.values())))
print('no C arm in shock',z.groupby(['C','shock']).extreme.agg(['sum','size']))
print('dates each',o.groupby(['C','year']).entry.nunique())
print('all extreme events in C',v[v.extreme==1][['name','signal','net','large','cheap']].round(2))
def replay(pairs,money):
 log=[];ex='';peak=money;dd=0
 for r in pairs:
  status=r.status
  if r.entry<=ex:status='overlap'
  elif status=='ready':
   if r.debit>money:status='funds'
   else:
    money=money-r.debit+r.proceeds
    ex=r.exit
    peak=max(peak,money)
    dd=max(dd,1-money/peak)
  log.append((r.friday,r.name,status,money))
 return log,money,dd
eligible=z[z.cap==1]
summary=pd.read_csv(root/'accounts.csv')
book=pd.read_csv(root/'ledger.csv')
for t in summary.itertuples():
 arm=t.arm
 filt=eligible
 if arm.startswith('scan'):filt=eligible[eligible.C==1]
 if arm=='scanCheap':filt=filt[filt.cheap==1]
 picks=filt.loc[filt.groupby('friday',sort=True).spread.idxmin()]
 # The analysis extract rounds spread to eight decimals. Preserve the protocol tie order.
 if arm.startswith('transfer'):picks=picks[picks.C==1]
 if arm=='transferCheap':picks=picks[picks.cheap==1]
 a,end,dd=replay(list(picks.itertuples()),float(sys.argv[2]))
 b=book[book.arm==arm]
 assert len(b)==len(a)
 for (_,n,s,m),r in zip(a,b.itertuples()):
  assert (n,s)==(r.name,r.decision),(r.entry,n,s,r.name,r.decision)
  if s=='ready':assert abs(m-r.balance)<1e-5
 assert abs(end-t.end)<1e-5 and abs(dd*100-t.drawdown)<1e-5
 print('audit',arm,len(a),end,dd)
rng=np.random.default_rng(185)
choices=[list(a.itertuples()) for f,a in eligible[eligible.C==1].groupby('friday')]
perm=[rng.integers(len(c),size=10000) for c in choices]
vals=np.array([replay([c[j] for c,j in zip(choices,v)],float(sys.argv[2]))[1] for v in zip(*perm)])
print('random C rank',len(choices),sum(len(c)>1 for c in choices),np.quantile(vals,[0,.05,.5,.95,1]),(vals>float(sys.argv[2])).mean())
print('missed',v.win.sum(), v[v['first']==1].win.sum(),v[v.top==1].win.sum())