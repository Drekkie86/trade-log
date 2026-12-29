from dt01 import *
knots=np.unique(np.r_[0.,K])
pay=intrinsic(knots)
fx=pd.read_csv('fx.zip',parse_dates=['Date'],usecols=['Date','USD']).set_index('Date').USD.sort_index()
fx=pd.to_numeric(fx,errors='coerce').dropna()
ref=pd.read_csv('ALL_eod.csv',parse_dates=['Date']).query('root=="SPX"').set_index('Date').Close
def eur(v):
    return v*np.where(v>0,.9975,1.0025)
def replay(x,names,budget,cap=1,stress=1):
    x=x[x.option_type.isin(names)].copy()
    x['qty']=x.sign
    x['prem']=x.mid_frac*x.sign
    x['mark']=x.pnl*.01
    x['gross_frac']=x.gross*x.sign*.01
    s=x.pivot(index='quote_date',columns='option_type',values='qty').reindex(columns=names)
    x=x.groupby('quote_date').agg(spot=('spot','first'),spotN=('spot','nunique'),r=('r','first'),valid=('valid','all'),prem=('prem','sum'),tc=('tc','sum'),gross=('gross_frac','sum'),net=('mark','sum'))
    assert x.spotN.eq(1).all()
    q=s.fillna(0).to_numpy()@np.array([units[n] for n in names])
    x['unbounded']=q[:,3:].sum(axis=1)<0
    x['complete']=s.notna().all(axis=1)
    x['fix']=fx.iloc[fx.index.searchsorted(x.index)-1].to_numpy()
    x['debit']=x.prem+stress*x.tc/100
    x['maxUSD']=(x.debit-(q@pay.T).min(axis=1)).clip(lower=0)*x.spot*100
    x.loc[x.unbounded,'maxUSD']=np.inf
    x['risk']=x.maxUSD*1.0025/x.fix
    x['proceeds']=(q*intrinsic(x.r)).sum(axis=1)
    x['pnlUSD']=(x.proceeds-x.debit)*100*x.spot
    x['pnlEUR']=eur(x.pnlUSD/x.fix)
    assert np.allclose(x.proceeds-x.prem,x.gross)
    assert np.allclose(x.prem+x.net+x.tc/100,x.proceeds)
    assert ((x.spot*x.r-ref.reindex(x.index)).abs()<.01).all()
    assert (x.risk+x.pnlEUR>=-1e-6).all()
    x['signs']=s.fillna(0).astype(int).astype(str).agg(' '.join,axis=1)
    now=budget
    actions=[];balances=[]
    for i in x.itertuples():
        if not i.complete: why='incomplete'
        elif not i.valid: why='invalid'
        elif i.unbounded: why='unbounded'
        elif not (0<i.risk<=cap*now):why='risk'
        else:
            why='funded'
            now+=i.pnlEUR
        assert now>=-1e-6
        actions.append(why);balances.append(now)
    x['reason']=actions
    x['equity']=balances
    return x
def stats(v):
    a=v.to_numpy()*100
    n=len(a)
    rng=np.random.default_rng(4641356)
    starts=rng.integers(0,n,(10000,(n+19)//20))
    blocks=(starts[:,:,None]+np.arange(20))%n
    means=a[blocks.reshape(10000,-1)[:,:n]].mean(axis=1)
    return np.round([n,a.mean(),a.mean()*np.sqrt(252)/a.std(ddof=1),(a>0).mean(),*np.percentile(means,[2.5,97.5])],4)
def run(key,budget):
    a=pd.read_parquet('replica_'+key+'.parquet')
    b=a[a.protocol=='rolling']
    print('sample',key,b.quote_date.min(),b.quote_date.max())
    for name,lst in [('trio',trio),('all',list(units))]+[(n,[n]) for n in units]:
        f=b[b.option_type.isin(lst)]
        m=f.groupby('quote_date').pnl.mean()
        common=f.pivot(index='quote_date',columns='option_type',values='pnl').dropna().mean(axis=1)
        print(name,stats(common),'label hit',round(f.hit.mean(),3))
        if name=='trio':
            print('paper available',stats(m),'gross', (f.gross*f.sign).groupby(f.quote_date).mean().mean()*100)
        if key=='0.01':continue
        for cap,stress in [(1,1),(.1,1),(1,2)]:
            x=replay(b,lst,budget,cap,stress)
            if (cap,stress)==(1,1) or name=='trio':
                t=x[x.reason=='funded']
                print('cash',cap,stress,len(t),sum(t.pnlEUR>0),round(x.equity.iloc[-1],2),round((x.equity/x.equity.cummax().clip(lower=budget)-1).min(),4))
            if cap==stress==1:
                x.to_csv(key+'_'+name+'.csv')
                if name=='trio':
                    v=x[x.valid&x.complete&~x.unbounded]
                    print(x.reason.value_counts(),v.nsmallest(2,'risk')[['fix','maxUSD','risk']],v.groupby('signs').risk.agg(['size','min']))
if __name__=='__main__':
    for key in ['1','0.01','extended']:run(key,float(sys.argv[1]))
