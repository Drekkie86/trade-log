"""Research replication, all paths relative to private input folder. No broker code."""
import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
from pathlib import Path
import hashlib,sys
# columns ordered P(995), P(997), P(1000), C(1000), C(1003), C(1005)
K=np.array([995,997,1000,1000,1003,1005])/1000
cp=np.array([-1,-1,-1,1,1,1])
trio=['put_ratio_spread','risk_reversal','strangle']
units={'put_ratio_spread':[-2,0,1,0,0,0], 'risk_reversal':[-1,0,0,0,0,1],
       'strangle':[1,0,0,0,0,1], 'iron_condor':[1,-1,0,0,-1,1],
       'call_ratio_spread':[0,0,0,1,0,-2], 'bull_call_spread':[0,0,0,1,0,-1],
       'bear_put_spread':[-1,0,1,0,0,0]}
def snap(name):
    x=pd.read_parquet(name+'.parquet').rename(columns={'date':'quote_date','time':'quote_time'})
    x=x[x.quote_time.astype(str)=='10:00:00'].copy()
    x['quote_date']=pd.to_datetime(x.quote_date)
    return x.set_index('quote_date').sort_index()
def states():
    v=snap('vix')
    v=v[(v.root=='SPXW') & (v.dte==0)].groupby(level=0)[['vix','vixup','vixdn']].mean()
    z=pd.DataFrame({'iv':v.vix*1e5,'isk':(v.vixup-v.vixdn)*1e5})
    z=z.join(snap('slopes').groupby(level=0)[['slope_up','slope_dn']].mean(),how='inner')
    r=snap('future_moments_SPX')[['SPX_lret','SPX_lrv','SPX_lrv_skew']]
    assert r.index.is_unique
    return z.join(r.shift(),how='inner')
def intrinsic(r):
    return np.maximum(0,(np.asarray(r)[...,None]-K)*cp)
def panel(extended=False):
    x=snap('data_opt')
    assert x.groupby(level=0).active_underlying_price.nunique().max()==1
    core=x.groupby(level=0)[['active_underlying_price','sret']].first()
    core.columns=['spot','r']
    legs=[x[(x.option_type==('C' if sign==1 else 'P')) & (x.mnes==round(k*100000))] for k,sign in zip(K,cp)]
    prices=pd.concat([l.mid for l in legs],axis=1).reindex(core.index).to_numpy()
    widths=pd.concat([l.bas for l in legs],axis=1).reindex(core.index).to_numpy()
    z=snap('data_structures')
    out={}
    for name,q in units.items():
        q=np.array(q)
        idx=q!=0
        combo='/'.join('%g'%k for k in K[idx])
        sample=z[(z.option_type==name)&(z.mnes==combo)]
        a=core.copy()
        p=prices[:,idx]; w=widths[:,idx]; weights=q[idx]
        a['mid_frac']=p@weights
        a['cost']=50*(w@abs(weights))
        a['valid']=((w>=0)&(p>=w/2)&np.isfinite(w)&np.isfinite(p)).all(axis=1)
        a['terminal']=intrinsic(a.r)@q
        a['gross']=100*(a.terminal-a.mid_frac)
        if extended:
            ref=pd.read_csv("ALL_eod.csv",parse_dates=['Date']).query('root=="SPX"').set_index('Date').Close
            ok=((widths>=0)&(prices>=widths/2)&np.isfinite(prices)&np.isfinite(widths)).all(axis=1)
            ok &= (a.spot>0) & ((a.r*a.spot-ref.reindex(a.index)).abs()<.01)
            out[name]=a[ok].copy()
            continue
        a=a.join(sample[['reth_und','mid','payoff']],how='inner')
        print(name,len(a),'max gaps',*[abs(a[i]-a[j]).max() for i,j in [('gross','reth_und'),('terminal','payoff'),('mid_frac','mid')]],'invalid',sum(~a.valid))
        out[name]=a
    return out
def fit(name,a,mkt,scale):
    f=a.dropna(subset=['cost']).join(mkt,how='inner').sort_index()
    f['tc']=f.cost*scale+.005
    target=f.gross-f.tc
    lag=target.shift()
    features=f[mkt.columns].assign(last=lag,avg=lag.rolling(5).mean(),sd=lag.rolling(5).std()).dropna()
    f=f.loc[features.index].copy()
    X=features.to_numpy()
    y=(target.loc[f.index].to_numpy()>0).astype(int)
    chunks=[]
    for rule in ['rolling','expanding']:
        prob=[]
        for i in range(252,len(y)):
            start=0 if rule=='expanding' else i-252
            train=X[start:i]
            sd=train.std(axis=0)
            mu=train.mean(axis=0)
            sd[sd==0]=1
            est=LogisticRegression(C=1.,max_iter=2000,solver='lbfgs')
            est.fit((train-mu)/sd,y[start:i])
            prob.append(est.predict_proba((X[i:i+1]-mu)/sd)[0,1])
        g=f.iloc[252:].copy()
        g['p']=prob
        g['sign']=np.where(g.p>=.5,1,-1)
        g['hit']=(g.sign>0)==(y[252:]==1)
        g['pnl']=g.gross*g.sign-g.tc
        g['protocol']=rule
        g['option_type']=name
        chunks.append(g.reset_index())
    return pd.concat(chunks)
if __name__=='__main__':
    wider='extended' in sys.argv
    data=panel(wider)
    if 'inspect' in sys.argv:sys.exit()
    mkt=states()
    for scale in ([1] if wider else [1,.01]):
        result=pd.concat([fit(n,a,mkt,scale) for n,a in data.items()],ignore_index=True)
        result.to_parquet('replica_'+('extended' if wider else str(scale))+'.parquet')
        print(scale,len(result),result.quote_date.min(),result.quote_date.max())
