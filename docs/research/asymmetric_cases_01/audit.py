from replay import *
assert len(d)==96 and d.t.is_unique and not set(dev)&set(hold)
h=d[d.y>2017]; assert h.ok.sum()==45 and h.miss.sum()==1 and h[h.ok].tag.sum()==11
assert (h[h.ok&h.tag].usd>=.5).sum()==2
print('SSD',prices('SSD')['2024-03'],prices('SSD')['2025-03'])
initial=float(sys.argv[1])
for k in ['signal','all','SPY']:
 for scale in [1,2]:
  f,dd=replay(initial,k,scale,1)
  total=initial
  for r in f.itertuples():
   names=r.tickers.split()
   if not names:continue
   start=f'{r.year}-03';end=f'{r.year+1}-03'
   def gross(t):
    p=prices(t)
    return (p[end][0]/p[start][0]*fx[start]/fx[end]) if end in p else 1
   total=(total-6*scale*len(names))*(1-.005*scale)/(1+.005*scale)*sum(gross(t) for t in names)/len(names)
   assert abs(total-r.end)<1e-7
  print(k,scale,total,dd)
print('takeover check')
paths['ESGR'][5:]=338/332.38*fx['2025-03']/fx['2026-03']
paths['NUAN'][-1]=56/43.639999*fx['2021-03']/fx['2022-03']
for z in [1,2]:
 f,_=replay(initial,'all',z);print(f.end.iloc[-1])
print('single SPY', (initial-6)*.995/1.005*prices('SPY')['2026-03'][0]/prices('SPY')['2019-03'][0]*fx['2019-03']/fx['2026-03'])
