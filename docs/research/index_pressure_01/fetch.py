import csv,json,sys,urllib.request as u,time,datetime as dt
from pathlib import Path
p=Path(__file__).parent
rows=list(csv.DictReader((p/'events.csv').open(encoding='utf-8-sig')))
alias={'HANS':'MNST','RIMM':'BB','CTRP':'TCOM','VIP':'VEON','WLTW':'WTW','NLOK':'GEN','CDAY':'DAY','MYL':'VTRS','VIAB':'PARA','DISCA':'WBD'}
def get(t):
 f=p/(t+'.json')
 if f.exists():return
 url='https://query1.finance.yahoo.com/v8/finance/chart/'+t+'?period1=1262304000&period2=1796083200&interval=1d&events=div%2Csplits'
 try:
  time.sleep(.19)
  b=u.urlopen(u.Request(url,headers={'User-Agent':'Mozilla/5.0 Christiania research'}),timeout=10).read()
  r=json.loads(b)['chart']['result'][0]
  assert 'timestamp' in r and r['meta']['symbol']==t
  f.write_bytes(b)
 except Exception as e:print(t,e,flush=True)
if __name__=='__main__':
 for t in ['QQQ','SPY','EURUSD=X']+sorted(set(alias.get(z['symbol'],z['symbol']) for z in rows)):get(t)
