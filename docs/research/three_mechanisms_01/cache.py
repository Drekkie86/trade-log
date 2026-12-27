"""Read-only EOD diagnostics. Pass the data directory, calendar CSV and starting cash."""
import sys,json,datetime as dt,collections as co,math,hashlib,statistics as st
from pathlib import Path
from functools import lru_cache
base=Path(sys.argv[1])
start=float(sys.argv[3])
events=co.defaultdict(list)
for s in Path(sys.argv[2]).read_text(encoding='utf-8-sig').splitlines():
    if not s.strip(): continue
    t,d,k,e,r,m=s.split(',')
    events[t].append((d,int(k),float(e),float(r),float(m) if m else None))
hashes={}
def read(f):
    if not f.exists():return []
    data=f.read_bytes()
    hashes[str(f.relative_to(base)).replace(chr(92),'/')]=hashlib.sha256(data).hexdigest()
    return json.loads(data)
def stocks(t):
    for end in ('08','07'):
        arr=read(base/'stock_eod'/f'{t}_2023-05-13_2026-11-{end}.json')
        if arr:return {row[0]:row[1] for row in arr if row[3] and row[1]>0}
    raise ValueError(t)
spy=stocks('SPY')
dates=sorted(spy)
index={d:i for i,d in enumerate(dates)}
def days(d,e):
    return (dt.date.fromisoformat(d)-dt.date.fromisoformat(e)).days
def change(ss,i):
    a,b=ss.get(dates[i]),ss.get(dates[i-1])
    return a/b-1 if a and b else None
@lru_cache(maxsize=12)
def chain(t,i):
    d=dates[i]
    rows=read(base/'option_eod'/t/(d+'.json'))
    out={}
    for x in rows:
        key=(x['expiration'],x['right'],x['strike'])
        out[key]=x if key not in out else None
    return out
def quote(t,i,key):
    s=stock.get(dates[i])
    x=chain(t,i).get(key)
    if not x or not s or x['symbol']!=t:return
    if not str(x.get('last_trade')).startswith(dates[i]) or not str(x.get('created')).startswith(dates[i]):return
    if min(x.get(k) or 0 for k in ('ask_size','bid_size','volume'))<=0:return
    b,a=x['bid'],x['ask']
    if not (a and b and 0<b<a and 2*(a-b)<=.25*(a+b)):return
    intrinsic=max(0,(s-key[2])*(1 if key[1]=='CALL' else -1))
    if a+max(.1,.003*s)<intrinsic:return
    return b,a
def debit(t,i,legs):
    quotes=[quote(t,i,k) for k in legs]
    if not all(quotes):return None
    return round(sum(q[1]*100+2 for q in quotes),2)
counts=co.defaultdict(co.Counter)
results=[]
def run(t,fam,g,i,exitidx,past=0):
    ct=counts[fam,g]
    ct['events']+=1
    s=stock.get(dates[i])
    if not s or exitidx>=len(dates) or i<0:ct['coverage']+=1;return
    keys=chain(t,i)
    exp=min((e for e,r,k in keys if 0<days(e,dates[exitidx])<=14),default=None)
    if not exp:ct['expiry']+=1;return
    calls=sorted(k for e,r,k in keys if e==exp and r=='CALL' and k>0)
    puts=sorted(k for e,r,k in keys if e==exp and r=='PUT' and k>0)
    legs=None
    if fam=='ATM':
        common=set(calls)&set(puts)
        if common:
            k=min(common,key=lambda x:(abs(x-s),x))
            legs=[(exp,'CALL',k),(exp,'PUT',k)]
    elif fam=='TAIL':
        up=[k for k in calls if k>s]
        dn=[k for k in puts if k<s]
        if up and dn:
            for n in range(5,26):
                pair=[(exp,'CALL',min(up,key=lambda k:abs(k-s*(1+n/100)))),
                      (exp,'PUT',min(dn,key=lambda k:abs(k-s*(1-n/100))))]
                price=debit(t,i,pair)
                if price and price<=150:legs=pair;break
    else:
        choices=[]
        for k in calls:
            if s<=k<=s*1.25:
                price=debit(t,i,[(exp,'CALL',k)])
                if price and 50<=price<=150:choices.append((abs(price-100),k))
        if choices: legs=[(exp,'CALL',min(choices)[1])]
    sel=debit(t,i,legs) if legs else None
    if not sel:ct['selection']+=1;return
    ct['selected']+=1
    cost=debit(t,i+1,legs)
    if not cost:ct['entryQuote']+=1;return
    if fam!='ATM' and cost>150:ct['entryCap']+=1;return
    bids=[quote(t,exitidx,k) for k in legs]
    paid=sum(max(0,q[0]*100-2) for q in bids if q)
    stress=sum(max(0,q[0]*100-4) for q in bids if q)
    ct['filled']+=1
    ct['complete']+=int(all(bids))
    results.append(dict(fam=fam,g=g,t=t,i=i+1,end=exitidx,cost=cost,paid=paid,
        pnl=paid-cost,stress=stress-cost-2*len(legs),good=all(bids),cheap=past>sel/(100*s),sel=sel))
for t,evs in sorted(events.items()):
    stock=stocks(t)
    move={i:change(stock,i) for i in range(1,len(dates))}
    ex={i:r-change(spy,i) for i,r in move.items() if r is not None and abs(r)<=.4}
    cal={index[d]+pm for d,pm,*_ in evs if d in index}
    hist=[]
    for d,pm,est,surp,pub in evs:
        j=index[d]+pm if d in index else None
        if j is not None and j>=2 and j<len(dates):
            if len(hist)>=8 and days(d,hist[-8][0])<=900:
                p=st.mean(a for _,a in hist[-8:])
                for f in ('ATM','TAIL'):run(t,f,int(p>=.05),j-2,j,p)
            if ex.get(j,0)>0 and est>=.1 and 0<=surp<=100:
                run(t,'A',int(surp>=10),j,j+21)
        x=pub if pub is not None else move.get(j)
        if x is not None and math.isfinite(x) and (pub is not None or abs(x)<=.4):hist.append((d,abs(x)))
    shocks=[i for i in ex if ex[i]<=-.04 and dates[i]<'2026-01-01']
    for n,i in enumerate(shocks):
        if n and i-shocks[n-1]<=5:continue
        if i in cal:run(t,'C',0,i,i+6)
        elif not {i-1,i-2}&cal and any(0<days(dates[i],dates[j])<=130 for j in cal if j<i):run(t,'C',1,i,i+6)
    chain.cache_clear()
print('data digest',len(hashes),hashlib.sha256(json.dumps(hashes,sort_keys=True).encode()).hexdigest())
def money(a):return round(a,2)
def stats(rows):
    if not rows:return 'empty'
    pn=sum(r['pnl'] for r in rows)
    return [len(rows),len(set(r['t'] for r in rows)),sum(r['pnl']>0 for r in rows),money(pn),money(sum(r['stress'] for r in rows)),money(pn-max(r['pnl'] for r in rows)),money(sum(r['pnl'] for r in rows if r['t'] not in ['AMD','TSLA'])),money(st.median(r['cost'] for r in rows)),money(100*pn/sum(r['cost'] for r in rows))]
def wallet(rows):
    cash=peak=start
    dd=0
    busy=-1
    used=[]
    for r in sorted(rows,key=lambda a:(a['i'],a['t'])):
        if r['i']<=busy or r['cost']>150 or r['sel']>150:continue
        cost=r['cost']*1.0025/1.1
        if cost>cash:continue
        cash+=r['paid']*.9975/1.1-cost
        peak=max(cash,peak)
        dd=max(dd,1-cash/peak)
        busy=r['end']
        used.append(r)
    return [len(used),money(cash),money(dd*100),sum(r['good'] for r in used),sum(r['pnl']>0 for r in used)]
for f,g in sorted(counts):
    a=[r for r in results if r['fam']==f and r['g']==g]
    print(f,g,dict(counts[f,g]),stats(a),'complete',stats([r for r in a if r['good']]))
    print('cash',wallet(a),'ex',wallet([r for r in a if r['t'] not in ('AMD','TSLA')]))
for g in (False,True):
    a=[r for r in results if r['fam']=='ATM' and r['cheap']==g]
    print('ATM cheap',g,stats(a),'complete',stats([r for r in a if r['good']]))
