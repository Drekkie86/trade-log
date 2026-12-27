from fetch import *
import math,random,statistics as st,collections,hashlib
from functools import lru_cache
def day(ts):return dt.datetime.fromtimestamp(ts,dt.timezone.utc).date().isoformat()
@lru_cache(None)
def series(t):
 r=json.loads((p/(t+'.json')).read_bytes())['chart']['result'][0]
 v=r['indicators']['quote'][0];a=r['indicators']['adjclose'][0]['adjclose']
 assert r['meta']['currency']=='USD'
 sp={day(x['date']):x['numerator']/x['denominator'] for x in r.get('events',{}).get('splits',{}).values()}
 return {day(ts):(o,c,z,n) for ts,o,c,z,n in zip(r['timestamp'],v['open'],v['close'],a,v['volume']) if o and c and z},sp
days=sorted(series('SPY')[0])
def calc(t,i):
 s,sp=series(t);d=days[i];end=days[i+4]
 prev=s[days[i-1]][1];o,c,adj,_=s[d]
 assert c>0 and o>0 and prev>0
 factor=math.prod(x for k,x in sp.items() if k>d)
 price=o*factor
 return dict(ret=s[end][2]/adj*c/o-1,one=c/o-1,prev=prev*factor,price=price,
     placebo=s[days[i-16]][2]/s[days[i-20]][2]*s[days[i-20]][1]/s[days[i-20]][0]-1,
     volume=s[days[i-1]][3]/st.median(s[k][3] for k in days[i-21:i-1]))
def save(name,a):
 with (p/name).open('w',newline='') as f:
  w=csv.DictWriter(f,fieldnames=list(a[0]));w.writeheader();w.writerows(a)
def mean(a):return sum(a)/len(a) if a else None
def fmt(x):return None if x is None else round(x*100,3)
groups=collections.defaultdict(list);missing=[];data=[]
for r in rows:
 ix,d,side,t=r['index'],r['effective'],r['side'],r['symbol']
 i=days.index(d);b=calc(ix,i)
 ticker=alias.get(t,t)
 groups[ix,d,side].append(r)
 try:
  if t in ['GOLD','BBBY','MYL','VIAB','DISCA','DISCK','LMCA','NIHD','ENDP','APOL','SGEN'] or (t=='FOX' and d<'2019'):raise ValueError('identity or corporate action')
  s,sp=series(ticker)
  if any(days[i-1]<k<=days[i+4] for k in sp):raise ValueError('split')
  z=calc(ticker,i)
  if not all(s[k][3]>0 for k in days[i-1:i+5]):raise ValueError('volume')
 except (FileNotFoundError,KeyError,ValueError,ZeroDivisionError) as e:
  missing.append(dict(index=ix,date=d,side=side,symbol=t,reason=type(e).__name__ if not isinstance(e,ValueError) else str(e)))
  continue
 r.update(z)
 r.update(excess=z['ret']-b['ret'],ex1=z['one']-b['one'],normal=z['placebo']-b['placebo'])
 data.append(r)
print('coverage',collections.Counter((r['index'],r['side']) for r in data),len(rows))
print('missing',[(x['symbol'],x['side']) for x in missing])
save('missing.csv',missing);save('private_panel.csv',data)
summ=[]
for (ix,d,side),a in sorted(groups.items()):
 v=[r for r in a if 'price' in r]
 if not v:continue
 med=st.median(r['volume'] for r in v)
 stats={k:mean([r[k] for r in v]) for k in ['ret','excess','ex1','normal','volume']}
 hi=mean([r['excess'] for r in v if r['volume']>med]);lo=mean([r['excess'] for r in v if r['volume']<=med])
 summ.append(dict(index=ix,date=d,side=side,n=len(v),gradient=None if hi is None else hi-lo,**stats))
save('baskets.csv',summ)
def collapse(a,f):
 by=collections.defaultdict(list)
 for r in a:
  if r[f]!=None:by[r['date']].append(r[f])
 return {d:mean(v) for d,v in by.items()}
def report(label,a):
 print(label,len(collapse(a,'ret')),*[fmt(mean(list(collapse(a,k).values()))) for k in ['ret','excess','ex1','normal','gradient']])
out=[r for r in summ if r['side']=='out']
report('overall',out);report('add',[r for r in summ if r['side']=='in'])
for ix in ('SPY','QQQ'):report(ix,[r for r in out if r['index']==ix])
for late in (False,True):report(str(late),[r for r in out if (r['date']>='2020')==late])
for cut in (10,4):
 b=collections.defaultdict(list)
 for d,x in collapse(out,'excess').items():b[d[:cut]].append(x-.009)
 a=list(b.values());rng=random.Random(271226)
 sims=sorted(mean([x for chunk in rng.choices(a,k=len(a)) for x in chunk]) for _ in range(10000))
 print('net bounds',cut,fmt(sims[250]),fmt(sims[9750]))
x=list(collapse(out,'excess').values())
print('mean net',fmt(mean(x)-.009),'gross positive',sum(v>0 for v in x),'net positive',sum(v>.009 for v in x),'sd',fmt(st.stdev(x)),'volume',st.median(z['volume'] for z in data if z['side']=='out'))
def account(eur,mode):
 fx=1.10
 cash=eur*fx*(.9975 if mode in ('base','daily') else 1)
 peak=cash;dd=0;log=[];ledger=[];skips=0
 for d in sorted(set(r['effective'] for r in rows)):
  a=[r for r in rows if r['effective']==d and r['side']=='out']
  assert len(a)==len(set(r['symbol'] for r in a))
  slot=cash/len(a);net=spent=0;count=0
  fees=0 if mode=='free' else 1
  rate={'base':.0045,'daily':.0045,'stress':.007,'free':0}[mode]
  for r in a:
   if 'price' not in r:continue
   ceiling=r['prev']*1.05
   n=max(0,math.floor((slot-fees)/(ceiling*(1+rate))))
   if n==0 or r['price']>ceiling:
    skips+=1;continue
   cost=n*r['price']*(1+rate)+fees
   proceeds=n*r['price']*(1+r['ret'])*(1-rate)-fees
   assert cost<=slot+1e-6
   net+=proceeds-cost;spent+=cost;count+=1
   ledger.append(dict(entry=d,exit=days[days.index(d)+4],symbol=r['symbol'],qty=n,cost=cost,proceeds=proceeds))
  assert spent<=cash+1e-6
  cash+=net;peak=max(peak,cash);dd=max(dd,1-cash/peak)
  log.append(dict(date=d,orders=count,spent=spent,pnl=net,cash=cash))
 if mode=='base':
  save('private_cash.csv',log);save('private_trades.csv',ledger)
  print('best/worst',[(r['date'],round(r['pnl'],2)) for r in [max(log,key=lambda r:r['pnl']),min(log,key=lambda r:r['pnl'])]])
  print('wins',sum(r['pnl']>0 for r in log),'active',sum(r['orders']>0 for r in log))
  if (p/'EURUSD=X.json').exists():
   spot=series('EURUSD=X')[0]
   first=next(k for k in sorted(spot) if k>=log[0]['date'])
   last=max(k for k in spot if k<=ledger[-1]['exit'])
   print('skips',skips);print('FX dates',first,last,spot[first][0],spot[last][1])
   return spot[first][0],spot[last][1]
 return [cash,dd,len(ledger),skips]
def simulate(eur):
 for m in ['base','free','stress','daily']:
  if m=='base':
   rates=account(eur,m)
   a=list(csv.DictReader((p/'private_cash.csv').open()))
   cash=float(a[-1]['cash']);peak=eur*1.1*.9975;dd=0
   for z in a:peak=max(peak,float(z['cash']));dd=max(dd,1-float(z['cash'])/peak)
   print(m,round(cash*.9975/1.1,2),fmt(dd),sum(int(z['orders']) for z in a))
  elif m=='daily':
   if rates:print('spot endpoints',round(account(eur*rates[0]/1.1,m)[0]*.9975/rates[1],2))
  else:
   v=account(eur,m);print(m,round(v[0]/1.1,2),v[2:])
simulate(float(sys.argv[1]))
