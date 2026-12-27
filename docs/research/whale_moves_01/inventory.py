from pathlib import Path
import pandas as pd,numpy as np,sys,hashlib
base=Path(sys.argv[1])
def src(k):return base/('christiania_xm01_'+k)
def dst(k):return base/('christiania_wm01_'+k)
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
import requests,time,io,zipfile,concurrent.futures as cf
def annual(y):
    f=dst(str(y)+'.zip')
    if not f.exists():
        for i in range(3):
            try:
                res=requests.get(f'https://www.cftc.gov/files/dea/history/fut_fin_txt_{y}.zip',timeout=35)
                res.raise_for_status()
                assert zipfile.is_zipfile(io.BytesIO(res.content))
                f.write_bytes(res.content)
                break
            except Exception:
                if i==2:raise
                time.sleep(2**i)
    tab=pd.read_csv(f,dtype=str,encoding='latin-1')
    if y==2010:print(tab.columns[:26].tolist())
    print(y,tab.shape)
    return tab
with cf.ThreadPoolExecutor(4) as pool:a=list(pool.map(annual,range(2010,2026)))
q=pd.concat([t.iloc[:,:4].set_axis(['name','id','date','code'],axis=1) for t in a])
print(q[q.name.str.contains('RUSS|S&P 500|NASDAQ|VIX |NASD|S&P  500',case=False)].groupby(['code','name']).date.agg(['min','max','count']).to_string())
print('columns consistent',all(t.columns[:26].equals(a[0].columns[:26]) for t in a))
dst('data.sha256').write_text(''.join(f'{sha(dst(str(y)+".zip"))}  {dst(str(y)+".zip").name}\n' for y in range(2010,2026)),encoding='utf-8')
