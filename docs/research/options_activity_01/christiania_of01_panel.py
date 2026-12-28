from pathlib import Path
import pandas as pd,numpy as np,sys,json,hashlib
base=Path(sys.argv[1])
def src(k):return base/('christiania_xm01_'+k)
def dst(k):return base/('christiania_of01_'+k)
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
funds=['SPY','QQQ','IWM']
from zipfile import ZipFile
def file(k):return src(k)
for line in """f74a08b941d262fdbd589c5c5fa7d38cfa56ddc70be39d1229c2dba739891633  christiania_xm01_SPY.json
f82ecd41fefae34a37fac093ef88c75436e36951ac2f8cb6b018a239c484bab2  christiania_xm01_SPY.chart
25c4dff5106d6af81dad03c3cd8af567f6f0392c96b31a4af5a97f76d9653a77  christiania_xm01_QQQ.json
7461455c6c39c4bd0b2680af2ccccb165dd71a647578b2c1cc6821276a1bcfdb  christiania_xm01_QQQ.chart
2ca180be020723772a4f4d9c4ee5c896a774aba7b38b775e755f8cfba2d17a8c  christiania_xm01_IWM.json
82fc9466db854abf18d1648dd9cc4332c56f83e7fb24c51bee4cb86c7f3e11bb  christiania_xm01_IWM.chart
94a5631a48939beac1bd4478b7982057fa4142902cd9ad2fbfe20ee5abca37bd  christiania_xm01_fx.zip""".splitlines():
    h,f=line.split()
    assert sha(base/f)==h
def prices(b):
    a=json.loads(file(b+'.chart').read_bytes())['chart']['result'][0]
    idx=pd.to_datetime(a['timestamp'],unit='s').normalize()
    p=pd.Series(a['indicators']['quote'][0]['close'],index=idx,dtype=float)
    assert p.index.is_unique and p.index.is_monotonic_increasing
    assert (p.loc['2002':'2025']>0).all()
    assert p.loc['2002':'2025'].pct_change().abs().max()<.30
    return p
P={b:prices(b) for b in funds}
D=P['SPY'].index
def market(t,side,spot,mode):
    if t is None:return 'missing'
    if t.ask>0 and t.bid==0 and mode=='exit':return 'no_bid'
    if not (t.ask>=t.bid>0 and t.bid_size>0 and t.ask_size>0):return 'market'
    if mode=='signal' and not t.volume>0:return 'volume'
    if t.ask-t.bid>max(.25*t.ask,.10 if mode=='exit' else 0)+1e-10:return 'spread'
    intrinsic=max(0,(spot-t.strike) if side=='call' else (t.strike-spot))
    if t.ask+.0001<intrinsic or t.bid>(spot if side=='call' else t.strike)+.0001:return 'bounds'
    return 'ok'
def quote(t,side,k):
    b=t[(t.type==side)&(t.strike==k)]
    if len(b)!=1:return None
    r=b.iloc[0]
    # Require ordinary OSI identifiers, without a numeric adjusted-contract root.
    if r.contract_id[:-15].strip()!=r.symbol:return None
    return r
def nearest(arr,target):
    return min(arr,key=lambda k:(abs(k-target),k))
def day(t):return t.strftime('%Y-%m-%d')
def terms(b,y):
    # All dates needed for this target year. Keep December observations for January contracts.
    prev=dst(f'near{b}{y-1}.parquet')
    a=[pd.read_parquet(dst(f'near{b}{y}.parquet'))]
    if prev.is_file():a.append(pd.read_parquet(prev,filters=[('date','>=',pd.Timestamp(y-1,12,1))]))
    t=pd.concat(a,ignore_index=True)
    t=t[t.contract_id.str[:-15].str.strip().eq(b)]
    return {k:g for k,g in t.groupby(['date','expiration'],sort=False)}
def write(t,k):
    t.to_csv(dst(k),index=False,lineterminator='\n')
    print(k,len(t),sha(dst(k)))
