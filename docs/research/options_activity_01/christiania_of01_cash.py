from pathlib import Path
import pandas as pd,numpy as np,sys,json,hashlib
base=Path(sys.argv[1])
def src(k):return base/('christiania_xm01_'+k)
def dst(k):return base/('christiania_of01_'+k)
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
funds=['SPY','QQQ','IWM']
assert sha(dst("outcomes.csv"))=="7c11b9d87e97e273b1fa703f4b3cdcbaec4eb565b6176efc85b15d1e63233104"
z=pd.read_csv(dst('outcomes.csv'))
start=float(sys.argv[2])
def account(frame,key='net',omit=None):
    cash=peak=start
    dd=0
    last=''
    rows=[]
    for r in frame.sort_values('entry').to_dict('records'):
        t=dict(r,pnl=0.)
        if r['friday']==omit:t['status']='omit'
        elif r['status']=='ready':
            cost=r['stress_debit'] if key=='stressed' else r['debit']
            if r['entry']<=last:t['status']='overlap'
            elif cost>cash:t['status']='capital'
            else:
                last=r['exit']
                cash+=r[key]
                assert cash>=-1e-8
                peak=max(cash,peak)
                dd=max(dd,1-cash/peak)
                t['pnl']=r[key]
        t['balance']=cash
        rows.append(t)
    return pd.DataFrame(rows),cash,dd
logs=[]
stats=[]
for top in ['top','xm']:
    slab=z[z[top]==1]
    pool=slab[slab.status=='ready']
    assert slab.friday.is_unique and (slab.cap==1).all()
    for code in '0ABCDJS':
        arm=top+code
        sub=slab if code=='0' else slab[slab[code]==1]
        h,v,dd=account(sub)
        h['arm']=arm
        logs.append(h)
        tr=h[h.status=='ready']
        best=tr.loc[tr.pnl.idxmax(),'friday'] if len(tr) and tr.pnl.max()>0 else ''
        mark=account(sub,'marked')[1]
        stress=account(sub,'stressed')[1]
        ex=account(sub,omit=best)[1]
        stats.append(dict(arm=arm,n=len(sub),trades=len(tr),wins=int(tr.win.sum()),balance=v,dd=dd,stress=stress,marked=mark,ex=ex,bad=int(tr.bad.sum()),itm=int(tr.bad_itm.sum()),best=best,years=tr.year.nunique()))
        print(arm,'planned,buys,wins,years,bad,itm',len(h),len(tr),int(tr.win.sum()),tr.year.nunique(),int(tr.bad.sum()),int(tr.bad_itm.sum()),'balance, DD%, stress,mark,omit early late',np.round([v,dd*100,stress,mark,ex,tr[tr.year<2017].net.sum(),tr[tr.year>=2017].net.sum()],2),best)
        if top=='top' and code in 'CJ':
            print(h.status.value_counts().to_dict(),'paid returned',tr.debit.sum(),tr.receipt.sum())
            print(tr.nlargest(4,'net')[['fund','entry','exit','debit','net','balance','bad']].round(2).to_string(index=False))
            print('missed pos',pool[(pool.win==1)&(~pool.friday.isin(tr.friday))].shape[0],'of',int(pool.win.sum()))
            print('impaired',tr[tr.bad>0][['fund','entry','bad_itm','net','marked']].round(2).to_string(index=False))
        if code=='J' and top=='top':
            p=pool[pool.J==1]
            rng=np.random.default_rng(185)
            vals=pool.net.to_numpy()
            sim=np.array([rng.choice(vals,len(p),replace=False).sum() for _ in range(10000)])
            print('joint random',len(pool),len(p),p.net.sum(),(sim>=p.net.sum()-1e-8).mean())
a=pd.concat(logs,ignore_index=True)
assert np.allclose(a.groupby('arm').pnl.cumsum()+start,a.balance)
for t,k in [(a,'ledger'),(pd.DataFrame(stats),'summary'),(a[a.status=='ready'][['arm','fund','entry','exit','debit','receipt','pnl','balance','bad','bad_itm']],'trades')]:
    t.to_csv(dst(k+'.csv'),index=False,float_format='%.6f',lineterminator='\n')
    print(k,len(t),dst(k+'.csv').stat().st_size,sha(dst(k+'.csv')))
