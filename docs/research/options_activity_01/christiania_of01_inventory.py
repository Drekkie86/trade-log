from pathlib import Path
import pandas as pd,numpy as np,sys,json,hashlib
base=Path(sys.argv[1])
def src(k):return base/('christiania_xm01_'+k)
def dst(k):return base/('christiania_of01_'+k)
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
funds=['SPY','QQQ','IWM']
import requests,time,concurrent.futures as cf,pyarrow.parquet as pq
def fetch(item):
    b,v=item
    yr=int(v['name'][-12:-8])
    f=dst(b+str(yr)+'.parquet')
    def valid(data):
        return len(data)==v['size'] and hashlib.sha1(b'blob '+str(len(data)).encode()+b'\0'+data).hexdigest()==v['sha']
    if f.exists():assert valid(f.read_bytes())
    else:
        for i in range(4):
            try:
                u=v['download_url']
                assert u.startswith('https://raw.githubusercontent.com/anahatsingh-ui/options-dataset-hist/37f6c456fe1a4775c875673fb8ef907d5cd2fd66/')
                rep=requests.get(u,timeout=90)
                rep.raise_for_status()
                assert valid(rep.content)
                f.write_bytes(rep.content)
                break
            except Exception:
                if i==3:raise
                time.sleep(2**i)
    if yr==2008 and b=='SPY':print(pq.ParquetFile(f).schema.names)
    t=pd.read_parquet(f,columns=['date','volume','open_interest','implied_volatility'])
    return [b,yr,len(t),t.date.nunique(),int((t.volume>0).sum()),int((t.open_interest>0).sum()),int((t.implied_volatility>0).sum()),t.implied_volatility.median(),sha(f)]
jobs=[(b,v) for b in funds for v in json.loads(src(b+'.json').read_bytes()) if v['name'].startswith('options_') and v['name'].endswith('.parquet')]
assert len(jobs)==51
print(len(jobs),sum(v['size'] for _,v in jobs),jobs[0][1]['download_url'])
with cf.ThreadPoolExecutor(3) as pool:
    rows=[]
    for row in pool.map(fetch,jobs):
        rows.append(row)
        print(*row[:8],flush=True)
d=pd.DataFrame(rows,columns=['fund','year','records','days','positive_volume','positive_oi','positive_iv','median_iv','sha256'])
print(d.groupby('fund').sum(numeric_only=True).to_string())
d.drop(columns='median_iv').to_csv(dst('inventory.csv'),index=False,lineterminator='\n')
print(sha(dst('inventory.csv')))
