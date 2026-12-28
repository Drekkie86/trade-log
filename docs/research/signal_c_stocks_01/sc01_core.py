from pathlib import Path
import math,sys,hashlib,json,csv,statistics as st
from collections import defaultdict, Counter
from datetime import date,timedelta
from bisect import bisect_right,bisect_left
from zipfile import ZipFile
from functools import lru_cache
import numpy as np,pandas as pd
BASE=Path(sys.argv[1])
PUBLIC='public' in sys.argv
def out(s):return BASE/('christiania_sc01_'+s)
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
ROOT=Path("data/backtest_cache")
N="AAPL MSFT NVDA AMZN META GOOGL TSLA AMD AVGO NFLX ORCL CRM JPM BAC GS MS V MA XOM CVX UNH LLY PLTR INTC COST WMT HD CAT BA GE MU COIN".split() if not PUBLIC else ['AAPL','NVDA','TSLA']
SPL={'WMT':{'2024-02-26':3},'NVDA':{'2024-06-10':10,'2021-07-20':4},'AVGO':{'2024-07-15':10},'NFLX':{'2025-11-17':10},'GE':{'2024-04-02':0},'TSLA':{'2020-08-31':5,'2022-08-25':3},'AAPL':{'2020-08-31':4}}
H={}
def data(p):
 buf=p.read_bytes()
 H[p.relative_to(ROOT).as_posix()]=hashlib.sha256(buf).hexdigest()
 return json.loads(buf)
if not PUBLIC:
 D=sorted(p.stem for p in (ROOT/'option_eod/SPY').glob('*.json') if '2023-06-12'<=p.stem<='2026-11-06')
 assert len(D)==856
else:D=out('sessions.txt').read_text().split()
idx={d:i for i,d in enumerate(D)}
def day(d,k):return str(date.fromisoformat(d)+timedelta(days=k))
@lru_cache(None)
def closes(t):
 if PUBLIC:return json.loads(out(t+'.json').read_bytes())
 a=defaultdict(set)
 for p in (ROOT/'stock_eod').glob(t+'_*.json'):
  for d,v,*_ in data(p):
   if 0<v<math.inf:a[d].add(v)
 return {k:next(iter(v)) for k,v in a.items() if len(v)==1}
def hist(t,i,n):
 if i<n:return []
 x=[]
 for j in range(i-n+1,i+1):
  a,b=D[j-1:j+1]
  scale=SPL.get(t,{}).get(b,1)
  if not scale or a not in closes(t) or b not in closes(t) or (date.fromisoformat(b)-date.fromisoformat(a)).days>5:return []
  x.append(math.log(closes(t)[b]/closes(t)[a]*scale))
 return x
def chain(t,d,e):
 if PUBLIC:
  p=out('quotes')/(t+d+e+'.json')
  a=json.loads(p.read_bytes()) if p.is_file() else []
 else:
  p=ROOT/'option_eod'/t/(d+'.json')
  a=data(p) if p.is_file() else []
 q={}
 for v in a:
  if v['expiration']!=e:continue
  k=v['right'][0],float(v['strike'])
  if k in q or v['symbol']!=t or v['created'][:10]!=d:return None
  q[k]=v
 return q
def market(v,spot,mode):
 if not v:return 'missing'
 a,b=v['ask'],v['bid']
 if b==0 and a>0 and mode=='exit':return 'zero'
 if not (a>=b>0 and v['bid_size']>0 and v['ask_size']>0):return 'market'
 if mode=='signal' and not v['volume']>0:return 'volume'
 if a-b>max(.25*a,.1 if mode=='exit' else 0)+1e-10:return 'spread'
 c=v['right'][0]=='C'
 k=v['strike']
 if a+.0001<max(0,spot-k if c else k-spot) or b>(spot if c else k)+.0001:return 'bounds'
 return 'ok'
def write(a,s):
 f=out(s+'.csv')
 a.to_csv(f,index=False,lineterminator='\n')
 print(s,len(a),sha(f),flush=True)
def targets():
 for t in pd.date_range(D[0],D[-1],freq='W-FRI'):
  f=str(t.date())
  i=bisect_right(D,day(f,-16))-1
  if i>=0 and day(D[i],4)>=day(f,-16):yield f,i
def rates():
 f=BASE/('fx.zip' if PUBLIC else 'christiania_xm01_fx.zip')
 assert sha(f)=='94a5631a48939beac1bd4478b7982057fa4142902cd9ad2fbfe20ee5abca37bd'
 with ZipFile(f) as z:
  a=pd.read_csv(z.open('eurofxref-hist.csv')).set_index('Date').USD.dropna().sort_index()
 return a.reindex(D,method='ffill').to_dict()