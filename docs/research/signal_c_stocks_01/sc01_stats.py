from pathlib import Path
import numpy as np,pandas as pd,sys,hashlib
from functools import lru_cache
root=Path(sys.argv[1])
pub='public' in sys.argv
def get(k):return root/('christiania_sc01_'+k)
if pub:
 z=pd.read_csv(get('outcomes.csv'))
 first,last='2016-01-22','2023-03-31'
else:
 z=pd.read_csv(get('analysis.csv'))
 first,last='2023-06-30','2026-11-06'
 ev={r.split()[0]:r.split()[1].split(',') for r in (root/'events.txt').read_text().splitlines() if len(r.split())==2}
 z['report']=[int(any(t.signal<=d<=t.endfile for d in ev[t.name])) if t.name in ev else np.nan for t in z.itertuples()]
 z['distpct']=z.dist*100
 z['absret']=z.ret.abs()*100
 z['ratio']=z.ret.abs()/z.dist
z['win']=z.net.gt(0)
weeks=pd.date_range(first,last,freq='W-FRI').strftime('%Y-%m-%d')
assert set(z.friday)<=set(weeks)
o=z[z.status=='ready']
@lru_cache(None)
def weights(L):
 n=len(weeks)
 starts=np.random.default_rng(185).integers(n,size=(10000,(n+L-1)//L))
 x=(starts[:,:,None]+np.arange(L))%n
 a=x.reshape(10000,-1)[:,:n]
 w=np.zeros((10000,n))
 np.add.at(w,(np.arange(10000)[:,None],a),1)
 return w
def test(df,y='net',key='C',paired=False,L=8,alpha=.05):
 g=df.dropna(subset=[y,key])
 cols=[]
 for k in [1,0]:
  p=g[g[key]==k].groupby('friday')[y].agg(['sum','size']).reindex(weeks,fill_value=0)
  cols.append(p.values)
 a=np.column_stack(cols).astype(float)
 if paired:
  ok=(a[:,1]>0)&(a[:,3]>0)
  a[~ok]=0
  a[ok,0]/=a[ok,1]
  a[ok,2]/=a[ok,3]
  a[ok,1]=a[ok,3]=1
 n,m,u,v=a.sum(axis=0)
 b=weights(L)@a
 b=b[(b[:,1]>0)&(b[:,3]>0)]
 if not len(b):return
 ci=lambda x:np.quantile(x,[alpha/2,1-alpha/2])
 x=b[:,0]/b[:,1]
 print(y,key,'pair' if paired else 'all',L,'n/mean/control_n/mean/diff/meanCI/diffCI/unusable',*np.round([m,n/m,v,u/v,n/m-u/v,*ci(x),*ci(x-b[:,2]/b[:,3]),10000-len(b)],5))
def show(g,by,c):
 print(g.groupby(by,dropna=False)[c].mean().round(4).assign(n=g.groupby(by,dropna=False).size()).to_string())
def episodes(g):
 end=''
 arr=[]
 for r in g.sort_values('entry').itertuples():
  if r.entry>end:arr.append(0)
  arr[-1]=max(arr[-1],r.extreme)
  end=max(end,r.exit)
 print('names, dates, merged, with extreme',g.name.nunique(),g.entry.nunique(),len(arr),sum(arr))
if __name__=='__main__':
 for y in ['extreme','big']:
  test(z,y)
  test(z,y,paired=True)
 for L in [4,8,13]:test(o,L=L)
 test(o,'extreme')
 test(o,paired=True)
 v=o[o.C==1]
 if not pub:
  for k in ['large','cheap']:
   test(v,'net',k,alpha=.025)
   test(v,'extreme',k,alpha=.025)
  test(o[o.cheap==1])
  test(o[~o.name.isin(['AMD','TSLA'])])
  for by in [['C'],['report','C'],['shock','C'],['C','large']]:
   show(z,by,['big','absret','distpct','extreme'])
  for by in [['C','large'],['C','cheap'],['C','report'],['C','shock'],[o.year>=2025,'C'],['year','C']]:
   show(o,by,['win','big','extreme','net','marked'])
  print('no 1',v.drop(v.net.idxmax()).net.mean(),'no Intel',v[v.name!='INTC'].net.mean())
  print('eligible',z.groupby(['C','status']).size().unstack())
  episodes(z[z.C==1])
 show(o,'C',['win','net','intrinsic','premiumEUR','midpoint','stress','marked','debit','proceeds','big','extreme'])
 print(o.groupby('C')[['win','zero','unc','bad','extreme','big']].sum())
 print(o.groupby(['name','C']).net.agg(['size','mean']).unstack().round(2).to_string())
 print(z.groupby('C').extreme.agg(['sum','size','count']))
 episodes(v)