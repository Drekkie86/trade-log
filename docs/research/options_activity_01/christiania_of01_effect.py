from pathlib import Path
import pandas as pd,numpy as np,sys,json,hashlib
base=Path(sys.argv[1])
def src(k):return base/('christiania_xm01_'+k)
def dst(k):return base/('christiania_of01_'+k)
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
funds=['SPY','QQQ','IWM']
assert sha(dst("outcomes.csv"))=="7c11b9d87e97e273b1fa703f4b3cdcbaec4eb565b6176efc85b15d1e63233104"
z=pd.read_csv(dst('outcomes.csv'))
ok=z[(z.cap==1)&(z.status=='ready')]
def metrics(g,key,y):
    bins=[]
    for year,t in g.groupby('year'):
        p=t[t[key]==1][y]
        n=t[t[key]==0][y]
        bins.append([len(p),p.sum(),len(n),n.sum()])
    t=np.array(bins)
    b=t[np.random.default_rng(185).integers(len(t),size=(10000,len(t)))].sum(axis=1)
    n,h,m,c=t.sum(axis=0)
    b=b[(b[:,0]>0)&(b[:,2]>0)]
    avg=b[:,1]/b[:,0]
    diff=avg-b[:,3]/b[:,2]
    band=[2.5,97.5] if key in ['J','S'] else [.625,99.375]
    return np.array([n,h,m,c,h/n,c/m,h/n-c/m,*np.percentile(diff,band),*np.percentile(avg,band),10000-len(b)])
print('eligible,unique dates,years',len(ok),ok.friday.nunique(),ok.year.nunique())
print('missing exits',ok[(ok.put_exit=='missing')|(ok.call_exit=='missing')].friday.value_counts().to_dict())
print('metrics alert n,sum ordinary n,sum rates,diff,limits for diff and alert,undefined')
for key in 'ABCDJS':
    for g,y in [(z,'big'),(z,'extreme'),(ok,'net')]:
        print(key,y,*np.round(metrics(g,key,y),5))
    p=ok[ok[key]==1]
    print('wins imprecise itm dates markedMean',int(p.win.sum()),int(p.bad.sum()),int(p.bad_itm.sum()),p.friday.nunique(),p.marked.mean().round(2))
    print('means by fund',p.groupby('fund').net.mean().round(2).to_dict(),'split',p.groupby(p.year>=2017).net.mean().round(2).tolist())
print('overall',z.extreme.sum(),ok.net.mean(),ok.marked.mean())
print('J outcomes',ok.groupby('J')[['bad','bad_itm','net','marked','extreme','big','win']].sum().round(2))
print('same-date paired mean priced rate',z.groupby(['friday','J']).extreme.mean().unstack().dropna().agg(['size','mean']))
print('J ETF',ok.groupby(['fund','J']).net.agg(['size','mean','sum']).round(2))
print('J split',ok.groupby([ok.year>=2017,'J']).net.agg(['size','mean','sum']).round(2))
print('priced by ETF',z.groupby(['fund','J']).extreme.agg(['size','sum']).to_string())
print('prior',z[z.xm==1][['fund','month','status','A','B','C','D','J','S','net']].round(2).to_string(index=False))
