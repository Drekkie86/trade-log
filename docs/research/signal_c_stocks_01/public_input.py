from pathlib import Path
import zipfile,hashlib,collections,json,pandas as pd,numpy as np,sys
b=Path(sys.argv[1])
def out(s):return b/('christiania_sc01_'+s)
f=out('quotes')
f.mkdir(exist_ok=True)
dates=set()
for t,h in [('AAPL','2772ca9a1c0d6852d56d0499624ccb421a1eda21e201c4e09fc8aa8b4c58380b'),('NVDA','3a7d1d72781680f748b4baec778b02fa69859215fb16a6bdead8135186ed7dd0'),('TSLA','24990b4924a55e6d9a009a95ce2f081fe078025fdff9de697d7dc0a4628955fa')]:
 path=b/(t+'.zip')
 assert hashlib.sha256(path.read_bytes()).hexdigest()==h
 a=[]
 prices=collections.defaultdict(set)
 with zipfile.ZipFile(path) as z:
  for name in z.namelist():
   for p in pd.read_csv(z.open(name),skipinitialspace=True,chunksize=85000,na_values=[' '],usecols=[2,4,5,7,14,16,17,18,19,20,21,22,30],low_memory=False):
    p.columns=[s.strip().strip('[]') for s in p.columns]
    p=p[p['QUOTE_DATE'].between('2016-01-01','2023-03-31')]
    for d,v in p[['QUOTE_DATE','UNDERLYING_LAST']].drop_duplicates().values:
     if v>0:prices[d].add(v)
    p=p[p.DTE.between(0,20)]
    
    a.append(p)
 p=pd.concat(a)
 sd={d:next(iter(v)) for d,v in prices.items() if len(v)==1 and pd.Timestamp(d).weekday()<5}
 dates.update(sd)
 out(t+'.json').write_text(json.dumps(sd))
 print(t,len(sd),min(sd),max(sd),len(prices)-len(sd),len(p),p.duplicated(['QUOTE_DATE','EXPIRE_DATE','STRIKE']).sum(),flush=True)
 for (d,e),g in p.groupby(['QUOTE_DATE','EXPIRE_DATE']):
  if d not in sd or pd.Timestamp(e).weekday() not in (3,4,5):continue
  if not (0<=(pd.Timestamp(e)-pd.Timestamp(d)).days<=3 or 13<=(pd.Timestamp(e)-pd.Timestamp(d)).days<=20):continue
  rows=[]
  for r in g.itertuples():
   for k in ['C','P']:
    bs,az=map(int,str(getattr(r,k+'_SIZE')).split('x')) if 'x' in str(getattr(r,k+'_SIZE')) else (0,0)
    def val(c):
     x=getattr(r,k+'_'+c)
     return float(x) if pd.notna(x) else 0
    rows.append(dict(symbol=t,created=d,expiration=e,right=k,strike=r.STRIKE,volume=val('VOLUME'),bid_size=bs,ask_size=az,bid=val('BID'),ask=val('ASK'),count=0))
  (f/(t+d+e+'.json')).write_text(json.dumps(rows,allow_nan=False))
out('sessions.txt').write_text('\n'.join(sorted(dates)))
print('dates',len(dates))