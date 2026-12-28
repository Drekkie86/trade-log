"""Post-result diagnostics, intentionally excluded from protocol evidence."""
import pandas as pd,numpy as np,glob,sys,itertools
from collections import defaultdict
from pathlib import Path
from holders import N
from scipy.stats import norm
bank=float(sys.argv[1])
x=pd.read_csv("merged.csv")
raw=[]
for path in sorted(glob.glob('occ2*.csv')):
    b=pd.read_csv(path,keep_default_na=False)
    b['date']=path[3:11]
    raw.append(b)
g=pd.concat(raw,ignore_index=True)
g=g[(g.CC+g.MC+g.FC>0)&(g.CP+g.MP+g.FP>0)].copy()
g['firmCall']=g.FC/(g.CC+g.MC+g.FC)
g['firmPut']=g.FP/(g.CP+g.MP+g.FP)
for key in ['firmCall','firmPut']:
    # Rank volume share using a separate vectorized 53-point rolling rank.
    a=g.groupby('symbol',sort=False)[key].rolling(53,min_periods=13)
    g[key+'Rank']=((a.rank(method='average')-1)/(a.count()-1)).droplevel(0)
t=g.dropna(subset=['firmPutRank','firmCallRank']).copy()
t['flag']=(t.firmCallRank>=.75)&(t.firmPutRank>=.75)
for sample in [t[t.symbol.isin(N)],t]:
    print('eligible / symbols / flagged / symbols flagged / dates',len(sample),sample.symbol.nunique(),int(sample.flag.sum()),sample[sample.flag].symbol.nunique(),sample.date.nunique())
print(t[t.symbol=='NFLX'].groupby(t.date<'20251117').agg({'flag':['sum','size'],'firmCall':'median','firmPut':'median'}))
j=x[x.F.notna()].copy()
j['date']=j.previous.astype('int64').astype(str)
j=j.merge(t[['symbol','date','flag']],left_on=['name','date'],right_on=['symbol','date'],validate='1:1')
assert len(j)==1541 and (j.F==j.flag).all()
s=j[(j.C==1)&(j.cap==1)]
s=s[s.name.isin(['BAC','NFLX'])].sort_values(['entry','spread','priority']).reset_index(drop=True)
def paths(flags):
    m=len(flags)
    last=np.repeat('',m).astype('U10')
    prior=last.copy()
    bal=np.full(m,bank)
    n=np.zeros(m,int)
    for i,r in s.iterrows():
        picks=flags[:,i] & (r.entry!=prior)
        prior[picks]=r.entry
        if r.status!='ready':continue
        go=picks & (r.entry>last) & (r.debit<=bal)
        n[go]+=1
        bal[go]+=r.net
        last[go]=r.exit
    return n,bal
initial=s.F.values.astype(bool)
n,b=paths(initial[None,:])
assert n[0]==8 and abs(b[0]-bank-129.22)<.01
groups=[s.index[s.name==q].to_numpy() for q in ['NFLX','BAC']]
rng=np.random.default_rng(185)
for style in ['rotation','random']:
    if style=='rotation':
        ix=list(itertools.product(*[range(len(g)) for g in groups]))
        flags=np.full((len(ix),len(s)),False)
        for i,k in enumerate(ix):
            for m,u in enumerate(groups):flags[i,u]=np.roll(initial[u],k[m])
    else:
        flags=np.full((100000,len(s)),False)
        for u in groups:flags[:,u]=np.argsort(rng.random((len(flags),len(u))),axis=1)<sum(initial[u])
    assert (flags.sum(axis=1)==initial.sum()).all()
    counts,ends=paths(flags)
    for a in [ends,ends[counts==n[0]]]:
        print(style,len(a),np.percentile(a,[5,50,95]),(a>=b[0]-1e-6).sum(),np.mean(a>=b[0]-1e-6))
for v in ['F','H','Hwide']:
    w=x[(x.C==1)&(x[v]==1)&(x.status=='ready')]
    print(v,'total/marked mean/ITM issues',w.net.sum(),w.marked.mean(),w.unc.sum())
c=j[(j.C==1)&(j.F==1)&(j.status=='ready')]
print('NFLX only',c[c.name=='NFLX'].net.mean(),c[c.name=='NFLX'].net.sum())
print('held aside',c.net.sum()-(b[0]-bank))
for p0,p1 in [(.05,.10),(.05,.07),(.10,.12),(.09,.11)]:
    p=(p0+p1)/2
    for alpha in [.05,.025]:
        size=np.ceil(((norm.ppf(1-alpha/2)*(2*p*(1-p))**.5+norm.ppf(.8)*(p0*(1-p0)+p1*(1-p1))**.5)/(p1-p0))**2)
        print(p0,p1,alpha,size)
assert sorted(x.loc[x.top==1,'friday'])==sorted(x[x.cap==1].friday.unique())
for t,k in [('top',None),('first','C'),('Fpick','F'),('Hpick','H'),('Hwidepick','Hwide')]:
    a=x[x.cap==1]
    if k:a=a[(a.C==1)&(a[k]==1)]
    first=a.sort_values(['friday','spread','priority']).drop_duplicates('friday')
    assert set(first.index)==set(x[x[t]==1].index)
for h in ['holders','wide']:
    d=pd.read_csv(h+'.csv').drop_duplicates('cohort')
    print(h,d.valid_broad.sum(),d.valid_universe.sum(),d.valid_broad.min(),d.valid_broad.max())