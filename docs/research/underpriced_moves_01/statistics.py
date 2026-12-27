from pathlib import Path
import numpy as np, pandas as pd
import requests,sys,io,hashlib,time,json
from zipfile import ZipFile
from concurrent.futures import ThreadPoolExecutor
root=Path(sys.argv[1])
root.mkdir(parents=True,exist_ok=True)
def file(n):return root/('christiania_xm01_'+n)
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
funds=['SPY','QQQ','IWM']
pin='37f6c456fe1a4775c875673fb8ef907d5cd2fd66'
def get(url):
    for i in range(3):
        try:
            r=requests.get(url,timeout=80,headers={'User-Agent':'Mozilla/5.0'})
            r.raise_for_status()
            return r.content
        except Exception:
            if i==2:raise
            time.sleep(i+2)
z=pd.read_csv(file('opportunities.csv'))
z['pcterr']=z.extreme-z.p_extreme
z['abs_err']=z.pcterr.abs()
z['pred_err']=z.expected-z.expiry_pay
valid=z[z.net.notna()]
top=z[(z.status=='ready')&(z.top==1)]
print('full panel',pd.crosstab(z.flag,z.status))
for name,c in [('all',z),('uncapped above budget',valid[(valid.cap==0)|(valid.premium>150+1e-8)]),('feasible',valid[(valid.cap==1)&(valid.status=='ready')]),('top',top),('IWM',valid[(valid.fund=='IWM')&(valid.cap==1)&(valid.status=='ready')])]:
    print(name)
    for k,g in c.groupby('flag'):
        print(int(k),'N,months,up/down,mean tail%,expected tail%,expected payout,actual expiry,net mean,wins,failed ITM',len(g),g.month.nunique(),int(sum((g.extreme==1)&(g.direction>0))),int(sum((g.extreme==1)&(g.direction<0))),*[round(x,3) for x in [g.extreme.mean(),g.p_extreme.mean(),g.expected.mean(),g.expiry_pay.mean(),g.net.mean(),g.win.sum(),g.bad_itm.sum()]])
def boot(c,y):
    # Draw calendar years, retaining within-year observations across funds.
    stats=[]
    for yr,g in c.groupby('year'):
        p=g[g.flag==1][y]
        n=g[g.flag==0][y]
        stats.append([len(p),p.sum(),len(n),n.sum()])
    v=np.array(stats)[np.random.default_rng(185).integers(len(stats),size=(10000,len(stats)))].sum(axis=1)
    v=v[(v[:,0]>0)&(v[:,2]>0)]
    m=v[:,1]/v[:,0]
    print(y,'N years,flag years,draws, flagged mean CI, diff CI',len(stats),c[c.flag==1].year.nunique(),len(m),np.percentile(m,[2.5,97.5]).round(4),np.percentile(m-v[:,3]/v[:,2],[2.5,97.5]).round(4))
boot(top,'net')
boot(top,'extreme')
boot(z,'extreme')
boot(valid[(valid.fund=='IWM')&(valid.cap==1)&(valid.status=='ready')],'net')
pool=top.sort_values('month')
p=pool[pool.flag==1]
rng=np.random.default_rng(185)
sim=np.array([rng.choice(pool.net.to_numpy(),len(p),replace=False).sum() for _ in range(10000)])
print('equal count unsigned net',p.net.sum(),(sim>=p.net.sum()-1e-8).mean(),np.percentile(sim,[2.5,50,97.5]))
print('wins',valid[(valid.win==1)&(valid.flag==1)][['fund','month','top','premium','net','ret','extreme']].round(4).to_string(index=False))
print('top extreme',top[(top.flag==1)&(top.extreme==1)][['fund','month','net','ret','move']].round(4).to_string(index=False))
print('best and worst dates',top.nlargest(6,'net')[['fund','month','flag','ratio','net','ret','extreme']].round(3).to_string(index=False))
print('first half',p[p.year<2017].shape[0],'end',p[p.year>=2017].shape[0])
