import numpy as np,pandas as pd,math,sys
from pathlib import Path
from hashlib import sha256
for l in Path('SEALED.sha256').read_text().splitlines():
    h,f=l.split()
    if f in ['analysis.csv','ifprices.csv','sealed.csv']:assert sha256(Path(f).read_bytes()).hexdigest()==h
bank=float(sys.argv[1])
a=pd.read_csv('sealed.csv')
z=pd.read_csv('analysis.csv')
cols=['name','friday']
p=a.merge(z,on=list(a.columns.intersection(z.columns)),validate='1:1').merge(pd.read_csv('ifprices.csv'),on=cols,how='left',validate='1:1')
assert len(p)==len(z) and (p.status.eq('ready')==p.premium.notna()).all()
p['prechange']=100*(p.ask/p.before-1)
p['delay']=100*(p.premium/p.ask-1)
p['intr_net']=p.intrinsic-p.premiumEUR
p['friction']=p.midpoint-p.net
assert np.allclose(p[p.status=='ready'].stress_debit,p.loc[p.status=='ready','debit']*2-1.0025*p.loc[p.status=='ready','premiumEUR'])
def cash(x,arm,proxy,mode='net',omit=None):
    cash=peak=bank
    dd=streak=longest=0
    last=''
    rows=[]
    assert x.friday.is_unique
    for v in x.sort_values('entry').to_dict('records'):
        code=v['status']
        if v['friday']==omit:code='skip_best'
        elif v['entry']<=last:code='overlap'
        elif code=='ready':
            cost=v['stress_debit'] if mode=='stress' else v['debit']
            if cost>cash:code='funds'
            elif mode=='active' and v['active_entry']!=1:code='inactive'
            else:
                last=v['exit']
                cash+=v[mode]
                assert cash>=-1e-6
                peak=max(cash,peak)
                dd=max(dd,1-cash/peak)
                streak=streak+1 if v[mode]<0 else 0
                longest=max(longest,streak)
        rows.append(dict(proxy=proxy,rule=arm,date=v['entry'],stock=v['name'],expiry_week=v['friday'],outcome=code,exit=v['exit'] if code=='ready' else '',debit=v['debit'] if code=='ready' else None,pnl=v[mode] if code=='ready' else None,balance_after_last_exit=cash if code=='ready' else None))
    return rows,cash,dd,longest
def block(x,k,col,cohort=False):
    idx='cohort' if cohort else 'friday'
    if cohort:labels=sorted(x.cohort.unique())
    else:labels=pd.date_range(x.friday.min(),x.friday.max(),freq='W-FRI').strftime('%Y-%m-%d')
    h=1 if cohort else 8
    n=len(labels)
    draws=np.random.default_rng(185).integers(n,size=(10000,math.ceil(n/h)))
    boost=((draws[:,:,None]+np.arange(h))%n).reshape(10000,-1)[:,:n]
    v=[]
    for arm in [1,0]:
        g=x[x[k]==arm].groupby(idx)[col].agg(['sum','count']).reindex(labels,fill_value=0).values
        res=g[boost].sum(axis=1)
        with np.errstate(divide='ignore',invalid='ignore'):
            v.append(res[:,0]/res[:,1])
    return [[int(np.isfinite(u).sum()),*np.nanpercentile(u,[1.25,98.75]).round(4)] for u in [v[0],v[0]-v[1]]]
ledger=[];rows=[];comp=[];details=[];diff=[]
for k in ['H','F','Hwide']:
    x=p[p[k].notna()].copy()
    print(k,x.signal.min(),x.signal.max(),x.friday.nunique(),x.cohort.nunique())
    C=x.C==1
    yes=x[k]==1
    top=x.top==1
    for arm,r in [('all',top),('C',top&C),('only',top&yes),('both',top&yes&C),('Cscan',x['first']==1),('bothscan',x[k+'pick']==1)]:
        tab=x[r]
        t,end,dd,worst=cash(tab,arm,k)
        ledger.extend(t)
        sel=[i for i in t if i['outcome']=='ready']
        best=max(sel,key=lambda i:i['pnl'],default=None)
        omit=best['expiry_week'] if best and best['pnl']>0 else None
        stats=dict(proxy=k,rule=arm,candidates=len(t),buys=len(sel),wins=sum(u['pnl']>0 for u in sel),end=end,dd=dd*100,streak=worst,
            stress=cash(tab,arm,k,'stress')[1],ex_best=cash(tab,arm,k,omit=omit)[1],active=cash(tab,arm,k,'active')[1])
        rows.append(stats)
    for label,q in [('proxy',yes),('noProxy',~yes),('C',C),('both',C&yes),('rest',C&~yes),('neither',~C&~yes),('proxyWithoutC',~C&yes)]:
        w=x[q]; f=w[w.status=='ready']
        details.append(dict(proxy=k,group=label,n=len(w),extreme=w.extreme.sum(),big=w.big.sum(),feasible=len(f),ext=f.extreme.sum(),big5=f.big.sum(),wins=(f.net>0).sum(),mean=f.net.mean(),median=f.net.median(),mid=f.midpoint.mean(),debit=f.debit.mean(),sale=f.proceeds.mean(),intrinsic=f.intrinsic.mean(),premium=f.premiumEUR.mean(),bad=f.bad.sum(),unc=f.unc.sum(),prem_n=f.before.count(),prior=f.prechange.median(),delay=f[f.before.notna()].delay.median()))
        if label in ['both','rest']:
            for per,b in [('all',f),('pre25',f[f.year<2025]),('25+',f[f.year>=2025]),('26',f[f.year==2026]),('noBest',f.drop(f.net.idxmax()) if len(f) and f.net.max()>0 else f),('noAMDTSLA',f[~f.name.isin(['AMD','TSLA'])])]:
                comp.append(dict(proxy=k,arm=label,period=per,n=len(b),m=b.net.mean(),weeks=b.friday.nunique(),names=b.name.nunique(),wins=sum(b.net>0),largest=b.net.max(),frequent=b.name.value_counts().head(3).to_dict()))
    for stage,y in [('forecast',x[C]),('ready',x[C & (x.status=='ready')])]:
        for col in (['extreme','big'] if stage=='forecast' else ['net','extreme']):
            g=y.groupby(['friday',k])[col].mean().unstack().dropna()
            u=y.groupby(k)[col].mean()
            b1,b2=block(y,k,col)
            b3,b4=block(y,k,col,True)
            diff.append(dict(proxy=k,stage=stage,var=col,delta=u[1]-u[0],common=len(g),paired=(g[1]-g[0]).mean(),level=b1,difference=b2,cohort=b3,cohort_diff=b4))
for f,t in [('portfolio',rows),('decisions',ledger),('details',details),('period',comp),('contrasts',diff)]:
    pd.DataFrame(t).to_csv(f+'.csv',index=False,float_format='%.8f')
p.to_csv('merged.csv',index=False)
print(pd.DataFrame(rows).round(2).to_string(index=False))
print(pd.DataFrame(details).query("group in ['both','rest']").round(2).to_string(index=False))