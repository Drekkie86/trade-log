"""Audit only. Arguments: EOD cache, A1 events.csv, private initial cash.
No Git/project code imported. No writes or broker calls.
"""
from pathlib import Path
from datetime import date
from collections import defaultdict, Counter
from statistics import mean, median
from functools import lru_cache
import csv, json, itertools, sys
root=Path(sys.argv[1])
cash=float(sys.argv[3])
core={'BAC','JPM','GS','MS'}
def prices(t):
    for suffix in ['08','07']:
        f=root/'stock_eod'/f'{t}_2023-05-13_2026-11-{suffix}.json'
        if f.exists():
            return {a:b for a,b,_,ok in json.loads(f.read_bytes()) if ok and b>0}
    raise KeyError(t)
with open(sys.argv[2],encoding='utf-8-sig') as f: ev=list(csv.reader(f))
p={t:prices(t) for t in {l[0] for l in ev}|{'SPY','XLF'}}
dates=sorted(p['SPY'])
def spot(t,i):return p[t].get(dates[i])
def ret(t,i,j):return spot(t,j)/spot(t,i)-1
@lru_cache(maxsize=10)
def chain(t,i):
    f=root/'option_eod'/t/(dates[i]+'.json')
    tab={}
    if f.exists():
        for q in json.loads(f.read_bytes()):
            key=q['expiration'],q['right'],q['strike']
            tab[key]=None if key in tab else q
    return tab
def reject(q,t,i):
    if not q or q['symbol']!=t:return 'missing'
    if any(str(q[k])[:10]!=dates[i] for k in ('last_trade','created')):return 'date'
    if any(not q[k] or q[k]<=0 for k in ('volume','bid_size','ask_size')):return 'size'
    a,b=q['ask'],q['bid']
    if not (a>b>0 and 2*(a-b)<=.25*(a+b)):return 'quote'
    s=spot(t,i)
    if not s:return 'spot'
    val=(s-q['strike'])*(1 if q['right']=='CALL' else -1)
    if a+max(.1,.003*s)<val:return 'intrinsic'
    return ''
def atm(t,i,e):
    tab=chain(t,i)
    ks={k for expiry,r,k in tab if expiry==e and r=='CALL' and (e,'PUT',k) in tab}
    if not ks:return None
    s=spot(t,i)
    k=min(ks,key=lambda k:(abs(s-k),k))
    pair=[tab[e,r,k] for r in ['CALL','PUT']]
    if any(reject(q,t,i) for q in pair):return None
    return sum((q['ask']+q['bid'])/2 for q in pair)/s
def credit(q):return max(0,100*q['bid']-2)
def select(t,i):
    # i: reaction close, j: next close, h: 20 sessions from j
    j,h=i+1,i+21
    book=chain(t,i)
    s=spot(t,i)
    if not s:return
    exp=min((e for e,r,k in book if 1<=(date.fromisoformat(e)-date.fromisoformat(dates[h])).days<=14),default=None)
    if not exp:return
    pool=[]
    for (e,r,k),q in book.items():
        if e==exp and r=='CALL' and s<=k<=1.25*s and not reject(q,t,i):
            debit=round(q['ask']*100+2,2)
            if 50<=debit<=150:pool.append((abs(debit-100),k))
    if not pool:return
    k=min(pool)[1]
    key=exp,'CALL',k
    entry=chain(t,j).get(key)
    if reject(entry,t,j):return
    cost=round(entry['ask']*100+2,2)
    if cost>150:return
    endq=chain(t,h).get(key)
    why=reject(endq,t,h)
    paid=0 if why else credit(endq)
    nxt=None
    if why and dates[h+1]<exp:
        nxt=chain(t,h+1).get(key)
        if reject(nxt,t,h+1):nxt=None
    delayed=credit(nxt) if nxt else paid
    quotes=[book[key],entry,endq]
    activity=not why and all(q['last_trade'][11:16]>='15:45' for q in quotes)
    return dict(t=t,i=i,j=j,h=h,k=k,exp=exp,paid=paid,cost=cost,delayed=delayed,
                later=nxt is not None,good=not why,why=why,activity=activity,
                p0=spot(t,j),p1=spot(t,h),quotes=quotes,
                pnl=(paid*.9975-cost*1.0025)/1.1,
                be=(k+(cost+2)/100)/spot(t,j)-1,r=ret(t,j,h))
arms=defaultdict(list)
signals=Counter()
for t,d,pm,estimate,surprise,_ in ev:
    if d not in dates:continue
    i=dates.index(d)+int(pm)
    if i==1 and float(estimate)>=.10 and 0<=float(surprise)<=100 and ret(t,i-1,i)>ret('SPY',i-1,i):print('prior exclusion',t,d,surprise)
    if i<2 or i+21>=len(dates) or not spot(t,i) or not spot(t,i-1):continue
    if not (float(estimate)>=.10 and 0<=float(surprise)<=100):continue
    if abs(ret(t,i-1,i))>.4 or ret(t,i-1,i)<=ret('SPY',i-1,i):continue
    g=int(float(surprise)>=10)
    signals[g]+=1
    a=select(t,i)
    if not a:continue
    a['before']=atm(t,i-1,a['exp'])
    a['after']=atm(t,i+1,a['exp'])
    arms[g].append(a)
def replay(rows):
    used=[]
    bal=cash
    for a in sorted(rows,key=lambda a:(a['j'],a['t'])):
        if used and a['j']<=used[-1]['h']:continue
        if a['cost']*1.0025/1.1>bal:continue
        bal+=a['pnl']
        used.append(a)
    return used
def summary(tag,rows):
    both=[r for r in rows if r['before'] and r['after']]
    print(tag,'total,paired,last trade coverage,BE hits,med BE%',len(rows),len(both),sum(r['activity'] for r in rows),sum(r['r']>=r['be'] for r in rows),round(100*median(r['be'] for r in rows),2))
    if both:
        print('ATM median pre,post,change pp,falls,above post',*[round(100*median(r[k] for r in both),3) for k in ['before','after']],round(100*median(r['after']-r['before'] for r in both),3),sum(r['after']<r['before'] for r in both),sum(abs(r['r'])>r['after'] for r in both))
use=replay(arms[1])
print('signals',signals)
for g in (0,1):summary('arm'+str(g),arms[g])
summary('path',use)
print('path balances',round(cash+sum(r['pnl'] for r in use),2),round(cash+sum((r['delayed']*.9975-r['cost']*1.0025)/1.1 for r in use),2))
print('delay overlap',sum(a['h']+a['later']>=b['j'] for a,b in zip(use,use[1:])))
alts=[]
for a in use:
    t,i,j,h,k=[a[f] for f in ('t','i','j','h','k')]
    bench=[ret(t,j,h),ret('SPY',j,h),ret('XLF',j,h)]
    if t in core:
        peers=sorted(core-{t})
        bench.append(mean(ret(b,j,h) for b in peers))
        choices=[select(b,i) for b in peers]
        alts.append((a,[x for x in choices if x]))
    if a['later']:print('next valid',t,dates[h+1],a['delayed'])
    print(t,dates[j],dates[h],'returns% stock,mkt,sector,peers',*[round(100*y,2) for y in bench],a['why'] or 'qualified','retry',a['later'],'BE%',round(100*a['be'],2))
    if a['pnl']>0:
        assert all(q['symbol']==t and q['expiration']==a['exp'] and q['strike']==k and q['right']=='CALL' for q in a['quotes'])
        assert all(abs(ret(t,ix-1,ix))<.4 for ix in range(j,h+1))
        assert a['cost']==round(a['quotes'][1]['ask']*100+2,2)
        assert abs(a['paid']-(a['quotes'][2]['bid']*100-2))<1e-8
        best=max(range(j+1,h+1),key=lambda u:ret(t,u-1,u))
        top=ret(t,best-1,best)
        print('winner',t,'best',dates[best],round(100*top,2),'actual, ex best intrinsic',round(max(a['p1']-k,0),2),round(max(a['p1']/(1+top)-k,0),2))
        for idx,q in enumerate(a['quotes'][1:]):
            px=q['bid'] if idx else q['ask']
            print(('exit' if idx else 'entry'),q['last_trade'][11:16],'relative range','below' if px<q['low'] else 'above' if px>q['high'] else 'within','bid intrinsic difference',round(q['bid']-max((a['p1'] if idx else a['p0'])-k,0),2),'vol',q['volume'])
for key,rows in [('all',use),('bank',[r for r in use if r['t'] in core]),('GS winners',[r for r in use if r['t']=='GS' and r['pnl']>0])]:
    print(key,'mean % stock,SPY,XLF',*[round(mean(ret(r['t'] if t is None else t,r['j'],r['h']) for r in rows)*100,3) for t in (None,'SPY','XLF')])
print('peers mean',round(100*mean(mean(ret(b,r['j'],r['h']) for b in core-{r['t']}) for r,l in alts),3))
print('alternatives on bank dates', [len(l) for r,l in alts])
paired=[(r,l) for r,l in alts if l]
original=sum(r['pnl'] for r,l in paired)
print('complete alternatives',sum(b['good'] for r,l in paired for b in l))
paths=[sum(b['pnl'] for b in perm) for perm in itertools.product(*(l for r,l in paired))]
print('matched profit, other median, >= count,total',round(original,2),round(median(paths),2),sum(z>=original-1e-8 for z in paths),len(paths))
for r,l in alts:
    print('bank',r['t'],dates[r['j']],round(r['pnl']),[(a['t'],round(a['pnl']),a['good']) for a in l])

for offset in [-21,21]:
    pairs=[]
    for a in use:
        t=a['t']
        i=a['i']+offset
        if i<0 or i+22>=len(dates):continue
        if any(not spot(t,u) for u in range(i,i+22)):continue
        if any(abs(ret(t,u-1,u))>.40 for u in range(i+1,i+22)):
            print('jump',t,dates[i])
            continue
        alt=select(t,i)
        if alt:pairs.append((a,alt))
    for label,group in [('all',pairs),('bank',[(r,b) for r,b in pairs if r['t'] in core])]:
        if not group:continue
        print('shift',offset,label,len(group),'valid exits, aggregate matched contribution, overlap')
        for rows in zip(*group):
            print(sum(a['good'] for a in rows),round(sum(a['pnl'] for a in rows),2),sum(a['h']>=b['j'] for a,b in zip(rows,rows[1:])))
    print('matched',[(a['t'],dates[a['j']],round(b['pnl'])) for a,b in pairs])
