from sources import *
for t in list(names)+['XLP','XLY']:
 try:
  r=get(t+'.json','https://query1.finance.yahoo.com/v8/finance/chart/'+t+'?range=10y&interval=1d')['chart']['result'][0]
  print(t,len(r['timestamp']),dt.date.fromtimestamp(r['timestamp'][0]),len(r['indicators']['adjclose'][0]['adjclose']))
 except Exception as e:print(t,e)
