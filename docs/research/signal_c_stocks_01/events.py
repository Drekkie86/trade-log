from pathlib import Path
import json,time,sys,urllib.request as ur,hashlib
d=Path(sys.argv[1])
N="AAPL MSFT NVDA AMZN META GOOGL TSLA AMD AVGO NFLX ORCL CRM JPM BAC GS MS V MA XOM CVX UNH LLY PLTR INTC COST WMT HD CAT BA GE MU COIN".split()
def get(u,p):
 if not p.exists():
  time.sleep(.25)
  req=ur.Request(u,headers={'User-Agent':'Christiania public research archive (research project github.com/Drekkie86/trade-log)'})
  v=ur.urlopen(req,timeout=22).read()
  json.loads(v)
  p.write_bytes(v)
 return json.loads(p.read_bytes())
lookup={v['ticker']:str(v['cik_str']).zfill(10) for v in get('https://www.sec.gov/files/company_tickers.json',d/'sec.json').values()}
for t in N:
 try:
  pref=lookup[t]
  a=get('https://data.sec.gov/submissions/CIK'+pref+'.json',d/(t+'.json'))
  def events(r):
   return set(x for x,f,i in zip(r['filingDate'],r['form'],r['items']) if '2023-06-01'<=x<='2026-11-10' and f=='8-K' and '2.02' in i)
  ev=events(a['filings']['recent'])
  for g in a['filings']['files']:
   if g['filingTo']>='2023-06-01':ev.update(events(get('https://data.sec.gov/submissions/'+g['name'],d/g['name'])))
  print(t,','.join(sorted(ev)),flush=True)
 except Exception as e:print(t,str(e),file=sys.stderr)