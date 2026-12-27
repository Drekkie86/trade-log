"""Private outputs only. Run after four_parallel.py."""
from cash import prepare,replay
from collections import Counter,defaultdict
from pathlib import Path
import sys,statistics as st,random,json,hashlib
from spy_screen_01 import writecsv

p=Path(sys.argv[1])
q=p/'four2'
def read(f):return json.loads(f.read_bytes())
params=read(p/'parameters.json')
fx=params['usd_per_eur']
start=params['cash_usd']
assert round(params['eur']*fx,2)==start
cap=(round(start*100)//8)/100
raw=(p/'run1/events.json').read_bytes()
assert hashlib.sha256(raw).hexdigest()=='29399bb1c7d75fc71750661bbbc91045d5234040312986ad858702eb90efa474'
h=read(q/'hashes.json')
assert all(h[k]==v for k,v in read(p/'run1/hashes.json').items() if k in h)
rows=read(q/'events.json')
from four_parallel import NAMES
assert len(set(NAMES))==48
print('no RV',set(NAMES)-set(z['symbol'] for z in rows))
old=json.loads(raw)
for z in old+rows:
    if z.get('cost',0)>cap:z['status']='cap'
def euro(x):return round(x/fx,2)
def run(s,mul=1,f='pnl'):
    b,tr,d,c=replay(s,round(start*mul,2),f,trace=True)
    bal=round(start*mul*100)
    end=''
    n=0
    for t,a,z in s:
        if t>end and z['status']=='fill' and round(z['cost']*100)<=bal:
            assert tr[n]['entry']==t and tr[n]['symbol']==z['symbol']
            end=z['exit']
            bal+=round(z[f]*100)
            assert round(tr[n]['balance']*100)==bal
            n+=1
    assert n==len(tr) and bal==round(b*100)
    return b,tr,d
def month(t):return 12*(int(t[:4])-2024)+int(t[5:7])-1
def hits(a):return [sum(z['pnl']>=(k-1)*z['cost'] for z in a) for k in (5,10,20)]
for ex in [(),('AMD',),('TSLA',),('AMD','TSLA')]:
    label='_'.join(ex) or 'all'
    b=run(prepare([z for z in old if z['symbol'] not in ex]))[0]
    print('exclude',label,'bridge',euro(b))
    assert round(b/start,3)==[10.569,3.419,10.078,2.928][[(),('AMD',),('TSLA',),('AMD','TSLA')].index(ex)]
    for j,g in enumerate('ABCD'):
        s=prepare([z for z in rows if z['symbol'] not in ex and z['level']>=j])
        b,tr,d=run(s)
        if tr:writecsv(q/(label+g+'.csv'),tr)
        w=[run([x for x in s if m<=month(x[0])<m+12])[0] for m in range(22)]
        print(g,euro(b),len(tr),sum(z['pnl']>0 for z in tr),hits(tr),euro(d),'wide',euro(run(s,f='wide')[0]),'roll',*[sum(x>=k*start for x in w) for k in (2,5,10)],sum(x<50 for x in w),euro(st.median(w)))
        if g=='D':
            print('stress',[(euro(x),len(a),euro(dd)) for x,a,dd in (run(s,k) for k in (1,2,3,4))])
            if not ex:print('D ledger',[(z['entry'],z['symbol'],z['pnl'],z['flag']) for z in tr])

fills=[z for z in rows if z['status']=='fill']
for j in range(4):
    a=[z for z in fills if z['level']>=j]
    print('pool',j,len(a),len(set(z['symbol'] for z in a)),hits(a),round(st.mean(z['pnl'] for z in a),2))
def match(j,ex):
    scales=dict(dte=7,money=.05,vol=.15,cost=10,liq=.10)
    by=defaultdict(list)
    for z in fills:
        if z['level']==j:by[z['symbol']].append(z)
    pairs=[]
    for z in fills:
        if z['level']!=3 or z['symbol'] in ex:continue
        cand=[]
        for r in by[z['symbol']]:
            if abs(r['ix']-z['ix'])>126 or not (r['exit']<z['entry'] or z['exit']<r['entry']):continue
            ds=[abs(r[k]-z[k])/v for k,v in scales.items()]
            if max(ds)<=1:cand.append((sum(ds),r['entry'],r))
        if cand:pairs.append((z,min(cand)[2]))
    if not pairs:
        print(j,'no matches');return
    quarters=defaultdict(list)
    for z,r in pairs:quarters[month(z['entry'])//3].append(z['pnl']-r['pnl'])
    blocks=[(sum(a),len(a)) for a in quarters.values()]
    rng=random.Random(271226)
    sims=[]
    for _ in range(10000):
        a=rng.choices(blocks,k=len(blocks))
        sims.append(sum(v for v,n in a)/sum(n for v,n in a))
    sims.sort()
    ret=[z['ret']-r['ret'] for z,r in pairs if None not in (z['ret'],r['ret'])]
    print('match',j,len(ex),len(pairs),len(set((r['symbol'],r['entry']) for z,r in pairs)),len(blocks),
          *[round(v,2) for v in (st.mean(z['pnl'] for z,r in pairs),st.mean(r['pnl'] for z,r in pairs),st.mean(z['pnl']-r['pnl'] for z,r in pairs),sims[250],sims[9750],100*st.mean(ret) if ret else float('nan'))],len(ret))
for ex in [(),('AMD','TSLA')]:
    for j in range(3):match(j,ex)
