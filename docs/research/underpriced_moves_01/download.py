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
def grab(b):
    def cached(k,url):
        p=file(b+'.'+k)
        if not p.exists():p.write_bytes(get(url))
        return json.loads(p.read_bytes())
    listing=cached('json',f'https://api.github.com/repos/anahatsingh-ui/options-dataset-hist/contents/{b.lower()}?ref={pin}')
    annual=[v for v in listing if v['name'].startswith('options_') and v['name'].endswith('.parquet')]
    print(b,len(annual),sum(v['size'] for v in annual),[v['name'] for v in annual[:2]],annual[-1]['name'])
    a=cached('chart',f'https://query1.finance.yahoo.com/v8/finance/chart/{b}?period1=725846400&period2=1798329600&interval=1d')['chart']['result'][0]
    print(b,len(a['timestamp']),pd.to_datetime(a['timestamp'],unit='s')[[0,-1]],a.get('events',{}).get('splits',{}))
with ThreadPoolExecutor(3) as pool:list(pool.map(grab,funds))
if not file('fx.zip').exists():
    old=root/'christiania_u01_sources.fx'
    file('fx.zip').write_bytes(old.read_bytes() if old.exists() else get("https://www.ecb.europa.eu/stats/eurofxref/eurofxref-hist.zip"))
import pyarrow.parquet as pq
def reduce_chains(v):
    b,v=v
    year=int(v['name'][-12:-8])
    dest=file(f"{b}{year}.parquet")
    # December observations for January contracts use the prior quote year.
    jan=pd.Timestamp(year+1,1,1)
    carry=year<2025 and (jan+pd.Timedelta(days=(4-jan.weekday())%7+14-16))<=jan
    extra=file(f'{b}{year}_dec.parquet')
    if dest.exists() and (not carry or extra.exists()):return
    data=get(v['download_url'])
    assert len(data)==v['size']
    assert hashlib.sha1(b'blob '+str(len(data)).encode()+b'\0'+data).hexdigest()==v['sha']
    # Preserve monthly expirations and the quote days required, for both legs.
    exp=set()
    for month in range(1,13):
        first=pd.Timestamp(year,month,1)
        friday=first+pd.Timedelta(days=(4-first.weekday())%7+14)
        exp.update((friday+pd.Timedelta(days=j)).date() for j in [-1,0,1])
    cols=['date','type','strike','expiration','bid','ask','bid_size','ask_size','volume','symbol','contract_id']
    t=pq.read_table(io.BytesIO(data),columns=cols)
    import pyarrow.compute as pc,pyarrow as pa
    if carry:
        fr=jan+pd.Timedelta(days=(4-jan.weekday())%7+14)
        ids=pc.is_in(t['expiration'].cast(pa.string()),value_set=pa.array([str((fr+pd.Timedelta(days=i)).date()) for i in [-1,0,1]]))
        sub=t.filter(ids).to_pandas()
        for c in ['date','expiration']:sub[c]=pd.to_datetime(sub[c])
        sub=sub[(sub.expiration-sub.date).dt.days.between(0,21)]
        sub.to_parquet(extra,index=False)
        print('carry',b,year,len(sub),flush=True)
    if dest.exists():return
    ids=pc.is_in(t['expiration'].cast(pa.string()),value_set=pa.array([str(e) for e in exp]))
    a=t.filter(ids).to_pandas()
    for c in ['date','expiration']:a[c]=pd.to_datetime(a[c])
    a=a[(a.expiration-a.date).dt.days.between(0,21)]
    assert set(a.type)=={'call','put'} and a.symbol.nunique()==1
    a.to_parquet(dest,index=False)
    print(b,year,len(a),a.date.nunique(),a.symbol.iloc[0],flush=True)
jobs=[(b,v) for b in funds for v in json.loads(file(b+'.json').read_bytes()) if v['name'].startswith('options_') and v['name'].endswith('.parquet')]
assert len(jobs)==51
with ThreadPoolExecutor(2) as pool:list(pool.map(reduce_chains,jobs))
files=[file(b+'.'+k) for b in funds for k in ['json','chart']]+[file('fx.zip')]+[file(b+v['name'][-12:]) for b,v in jobs]
files+=sorted(root.glob('christiania_xm01_*_dec.parquet'))
file('inputs.sha256').write_text(''.join(f'{sha(p)}  {p.name}\n' for p in files))
