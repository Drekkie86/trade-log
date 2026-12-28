from pathlib import Path
import pandas as pd,numpy as np,sys,hashlib
root=Path(sys.argv[1])
f=root/'christiania_of01_outcomes.csv'
assert hashlib.sha256(f.read_bytes()).hexdigest()=="7c11b9d87e97e273b1fa703f4b3cdcbaec4eb565b6176efc85b15d1e63233104"
z=pd.read_csv(f)
ok=z[(z.cap==1)&(z.status=='ready')]
def pairs(g,key,y):
    df=g.groupby(['entry',key])[y].mean().unstack().dropna()
    diff=df[1]-df[0]
    bin=diff.groupby(diff.index.str[:4]).agg(['sum','size']).values
    sample=bin[np.random.default_rng(185).integers(len(bin),size=(10000,len(bin)))].sum(axis=1)
    limits=np.percentile(sample[:,0]/sample[:,1],[2.5,97.5])
    print(key,y,'pairs',len(df),'years',len(bin),np.round([df[1].mean(),df[0].mean(),diff.mean(),*limits],6))
def count(g,key):
    end=''
    episodes=[]
    for r in g[g[key]==1].sort_values('entry').itertuples():
        if r.entry>end:episodes.append(0)
        end=max(r.exit,end)
        episodes[-1]=max(episodes[-1],r.extreme)
    print(key,'dates, merged periods, merged extremes',g[g[key]==1].entry.nunique(),len(episodes),sum(episodes))
for code in ['C','J']:
    pairs(z,code,'extreme')
    pairs(ok,code,'net')
    pairs(ok[ok.entry!='2020-02-13'],code,'net')
    for g in [ok,ok[ok.year!=2020]]:
        print(code,len(g),g.groupby(code).extreme.agg(['size','sum','mean']).to_string())
    count(z,code)
    count(ok,code)
