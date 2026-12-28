from pathlib import Path
import subprocess
import pandas as pd, io, urllib.request as ur, datetime as dt, concurrent.futures as cf, time,hashlib,sys
D=pd.to_datetime(Path('days.txt').read_text().split(),format='%Y%m%d')
targets=pd.date_range(D[0],D[-1],freq='W-FRI')
dates=[D[i-1].strftime('%Y%m%d') for f in targets if (i:=D.searchsorted(f-pd.Timedelta(16,'D'),side='right')-1)>0]
def fetch(day):
    path=Path('occ'+day+'.csv')
    if path.exists():return
    url='https://marketdata.theocc.com/volume-query?reportDate='+day+'&format=csv&volumeQueryType=O&symbolType=ALL&symbol=&reportType=D&accountType=ALL&productKind=OSTK&porc=BOTH&contractDt='
    for i in range(3):
        try:
            time.sleep(1+5*i)
            b=subprocess.check_output(['curl','--fail','--silent','--show-error','--max-time','90',url])
            if not b.startswith(b'quantity,underlying'):raise ValueError((len(b),b[:60]))
            a=pd.read_csv(io.BytesIO(b),index_col=False,usecols=['quantity','underlying','symbol','actype','porc','actdate'],dtype={'symbol':str,'underlying':str},keep_default_na=False)
            assert len(a)>10000 and set(a.actdate)=={dt.datetime.strptime(day,'%Y%m%d').strftime('%m/%d/%Y')}
            g=a[a.symbol==a.underlying].groupby(['symbol','actype','porc']).quantity.sum().unstack([1,2],fill_value=0)
            g.columns=[''.join(x) for x in g.columns]
            g.to_csv(path,lineterminator='\n')
            print(day,len(a),len(g),hashlib.sha256(b).hexdigest(),flush=True)
            return
        except Exception as e:print(day,'error',i,repr(e)[:120],flush=True)
if __name__=='__main__':
    with cf.ThreadPoolExecutor(4) as pool:list(pool.map(fetch,sorted([d for d in dates if d>='20250101'],reverse=True)))