from model import *
import math,sys,hashlib
fx=pd.read_csv('inputs/fx.zip',usecols=['Date','USD']).sort_values('Date')
fx=fx.groupby(fx.Date.str[:7]).USD.last().to_dict()
bad=dict(P='Everpure ticker reuse',BBBY='different issuer',ACTV='ETF ticker reuse',LEAP='different issuer',AA='original entity split',SPLS='bond pitch',DF='bond pitch',CLCT='already taken private',RP='already taken private',MTLQU='trust units',JDA='already acquired',LGF='no mapped price history',FDC='no entry series at source',BIN='no matching history')
rec=[]; paths={}
for i in c[c.ticker.isin(dev+hold)].itertuples():
 t=i.ticker;y=int(i.yr);p=prices(t);m=pd.period_range(f'{y}-02',periods=26,freq='M').astype(str)
 reason=bad.get(t,'')
 if not reason and not all(j in p and min(p[j])>0 for j in m[:14]):reason='incomplete prehistory'
 ok=not reason
 miss=ok and not all(j in p and min(p[j])>0 for j in m[14:])
 if ok:
  paths[t]=np.array([p[j][0]/p[m[13]][0]*fx[m[13]]/fx[j] if j in p else np.nan for j in m[13:]])
  if miss:reason='unresolved exit'
 rec.append(dict(id=i.id,t=t,y=y,tag=bool(tag(i.thesis)),words=tag(i.thesis),ok=ok,miss=miss,reason=reason,usd=p[m[-1]][0]/p[m[13]][0]-1 if ok and not miss else np.nan,eur=paths[t][-1]-1 if ok and not miss else np.nan,link='https://lab.kudithipudi.org/value-investing/ideas/'+str(i.id)))
d=pd.DataFrame(rec)
print(d[d.reason!=''][['t','reason']].to_string(index=False))
for k,g in d[d.ok].groupby([d.y>2017,'tag']):
 print(k,len(g),g.usd.count(),g.usd.mean(),(g.usd>=.5).sum())
print(d[(d.y>2017)&d.tag&d.ok][['t','y','usd','eur']].round(3))
def replay(budget,kind,stress=1,missing=0,skip=''):
 bal=budget;hist=[bal];rows=[]
 for y in range(2018,2025):
  start=bal
  names=d[(d.y==y)&d.ok&((d.tag) if kind=='signal' else True)&(d.t!=skip)].t.tolist()
  m=pd.period_range(f'{y+1}-03',periods=13,freq='M').astype(str)
  if kind=='SPY':
   p=prices('SPY');names=['SPY'];paths['SPY']=np.array([p[j][0]/p[m[0]][0]*fx[m[0]]/fx[j] for j in m])
  if names:
   fee=3*stress;slip=.005*stress
   stake=(start/len(names)-2*fee)/(1+slip)
   assert stake>0
   v=sum(stake*np.nan_to_num(paths[t],nan=missing)*(1-slip) for t in names)
   hist.extend(v[1:]);bal=v[-1]
  else:hist.extend([bal]*12)
  rows.append([y+1,kind,stress,missing,' '.join(names),start,bal,bal/start-1])
 return pd.DataFrame(rows,columns='year kind stress missing tickers start end ret'.split()),min(np.array(hist)/np.maximum.accumulate(hist)-1)
if __name__=='__main__':
 budget=float(sys.argv[1]);out=[]
 for stress in [1,2]:
  for miss in [0,1]:
   z={}
   for k in ['signal','all','SPY']:
    f,dd=replay(budget,k,stress,miss);out.append(f);z[k]=f.ret
    if not miss and stress==1:print(f.round(3).to_string(index=False))
    print(k,stress,miss,round(f.end.iloc[-1],2),round(dd,3))
   diff=z['signal']-z['all'];n=(diff!=0).sum();wins=(diff>0).sum()
   print('delta',diff.mean(),wins,sum(math.comb(n,j) for j in range(wins,n+1))/2**n)
 d.to_csv('cases.csv',index=False);pd.concat(out).to_csv('annual.csv',index=False)
 for t in ['JWN','IDT','LMB']:print('omit',t,replay(budget,'signal',skip=t)[0].end.iloc[-1])
