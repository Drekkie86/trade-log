from pathlib import Path
import pandas as pd,numpy as np,sys,json,hashlib
base=Path(sys.argv[1])
def src(k):return base/('christiania_xm01_'+k)
def dst(k):return base/('christiania_of01_'+k)
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
funds=['SPY','QQQ','IWM']
import pyarrow.parquet as pq,pyarrow.compute as pc,pyarrow as pa
assert sha(dst("inventory.csv"))=="2e06b661fbde549de668a4e41a3378b1124420c31f2379feb4d232ebb056cfa4"
for r in pd.read_csv(dst('inventory.csv')).itertuples():
    f=dst(f"{r.fund}{r.year}.parquet")
    assert sha(f)==r.sha256
    cols=['date','type','strike','expiration','bid','ask','bid_size','ask_size','volume','symbol','contract_id','open_interest','implied_volatility']
    t=pq.read_table(f,columns=cols)
    d=pd.to_datetime(t['date'].to_pandas(),cache=True)
    e=pd.to_datetime(t['expiration'].to_pandas(),cache=True)
    diff=(e-d).dt.days
    g=t.filter(pa.array((diff.between(0,24)&e.dt.weekday.isin([3,4,5])).values)).to_pandas()
    for k in ('date','expiration'):g[k]=pd.to_datetime(g[k])
    assert (g.symbol==r.fund).all()
    g.to_parquet(dst('near'+f.name.split('_')[-1]),index=False)
    print(r.year,r.fund,len(g))
