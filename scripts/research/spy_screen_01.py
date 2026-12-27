"""SPY screen 01. Run with Python 3.11+ from repo root. No network or broker."""
from pathlib import Path
from datetime import date
import math as m, statistics as st, collections, json, csv, hashlib, random, sys

def mean(a):
    return st.mean(a) if a else None

def iv(F,K,T,price,call):
    def value(v):
        w=v*m.sqrt(T)
        d=m.log(F/K)/w+w/2
        sign=1 if call else -1
        return sign*(F*N(sign*d)-K*N(sign*(d-w)))
    N=st.NormalDist().cdf
    lo,hi=.001,5.
    if F<=0 or not value(lo)<=price<=value(hi):
        return None
    for _ in range(45):
        mid=(lo+hi)/2
        if value(mid)<price: lo=mid
        else: hi=mid
    return (lo+hi)/2

def current(r,t):
    return r and r['created'][:10]==t and r['last_trade'][:10]==t

def quality(r,t):
    return bool(current(r,t) and .05<=r['bid']<=r['ask'] and
        r['ask']-r['bid']<=.10*(r['ask']+r['bid'])+1e-10 and
        min(r['ask_size'],r['bid_size'])>=1 and r['volume']>=5)

def mid(r,t):
    if quality(r,t): return (r['ask']+r['bid'])/2

def exit_price(r,t):
    if not r: return 'missing',0,0
    b,a=r['bid'],r['ask']
    if b==0: return 'zero',0,0
    if not current(r,t) or not 0<b<=a or r['bid_size']<1: return 'invalid',0,0
    net=max(0,round(b*100-3,2))
    if a-b>.175*(a+b)+1e-10: return 'wide',0,net
    return 'valid',net,net

def rv(S,i,j):
    return st.stdev(m.log(S[k]/S[k-1]) for k in range(i+1,j+1))*m.sqrt(252)

def near(strikes,x):
    return min(strikes,key=lambda k:(abs(k-x),k))

def surface(q,strikes,t,S,e,days):
    k=near(strikes,S)
    a=mid(q.get((e,k,'CALL')),t)
    b=mid(q.get((e,k,'PUT')),t)
    if a is None or b is None or abs(S-k)>.01*S: return None,None
    F=k+a-b
    T=days/365
    atm=iv(F,k,T,a,True)
    wings=[]
    for mult,right in [(.95,'PUT'),(1.05,'CALL')]:
        x=mult*S
        w=near(strikes,x)
        v=mid(q.get((e,w,right)),t)
        if v is None or abs(x-w)>.01*S: return atm,None
        wings.append(iv(F,w,T,v,right=='CALL'))
    return atm,None if None in wings else wings[0]-wings[1]

def select(q,t,S,dte):
    choices=[]
    for (e,k,r),v in q.items():
        if r!='CALL' or not (21<=dte[e]<=42 and S<k<1.45*S and quality(v,t)): continue
        cost=round(v['ask']*100+2,2)
        if 50<=cost<=150: choices.append((abs(dte[e]-30),abs(cost-100),-v['volume'],k,e))
    if choices:
        _,_,_,k,e=min(choices)
        return e,k,'CALL'

def quarter(t):
    return t[:4]+'Q'+str((int(t[5:7])-1)//3+1)

def writecsv(p,rows):
    with p.open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(dict.fromkeys(k for r in rows for k in r)))
        w.writeheader()
        w.writerows(rows)

def replay(base,out):
    files=sorted((base/'option_eod/SPY').glob('*.json'))
    stock=base/'stock_eod/SPY_2021-06-03_2026-11-07.json'
    manifest={}
    def read(p):
        data=p.read_bytes()
        manifest[p.name]=hashlib.sha256(data).hexdigest()
        return json.loads(data)
    close={x[0]:x[1] for x in read(stock)}
    dates=[f.stem for f in files]
    assert len(files)==856 and dates==sorted(t for t in close if t>=dates[0])
    S=[close[t] for t in dates]
    idx={t:i for i,t in enumerate(dates)}
    rows=[]
    skew=[]
    bounds=None
    streak=0
    exits=collections.defaultdict(list)
    pending=None
    for i,(p,t,s) in enumerate(zip(files,dates,S)):
        data=read(p)
        assert all(r['symbol']=='SPY' and r['created'][:10]==t for r in data)
        q={(r['expiration'],r['strike'],r['right']):r for r in data}
        assert len(q)==len(data),t
        if pending:
            z,key=pending
            r=q.get(key)
            if not quality(r,t): z['status']='entry_quality'
            else:
                cost=round(r['ask']*100+3,2)
                if not 50<=cost<=150: z['status']='entry_budget'
                else:
                    z.update(status='filled',entry=t,cost=cost,quarter=quarter(t),entryspot=s)
                    exits[idx[key[0]]-1].append((z,key))
            pending=None
        for z,key in exits.pop(i,[]):
            flag,proceeds,wide=exit_price(q.get(key),t)
            z.update(exit=t,flag=flag,pnl=round(proceeds-z['cost'],2),
                widepnl=round(wide-z['cost'],2),spy=z['cost']*(s/z['entryspot']-1))
        if t>'2026-09-25': continue
        strikes=collections.defaultdict(set)
        for e,k,r in q: strikes[e].add(k)
        dte={e:(date.fromisoformat(e)-date.fromisoformat(t)).days for e in strikes}
        ex=[e for e in strikes if 21<=dte[e]<=42]
        atm=sk=None
        e=min(ex,key=lambda x:(abs(dte[x]-30),x)) if ex else None
        if e: atm,sk=surface(q,strikes[e],t,s,e,dte[e])
        prev=sorted(x for x in skew[-60:] if x is not None)
        threshold=prev[m.ceil(.75*len(prev))-1] if len(prev)>=45 else None
        skew.append(sk)
        streak=streak+1 if bounds and bounds[0]<=s<=bounds[1] else 0
        bounds=None
        nxt=dates[i+1]
        if nxt in strikes:
            k=near(strikes[nxt],s)
            a,b=[mid(q.get((nxt,k,r)),t) for r in ('CALL','PUT')]
            if a and b: bounds=(k-a-b,k+a+b)
        if t<'2024-01-02': continue
        vol=rv(S,i-20,i)
        ret=[m.log(S[j]/S[j-1]) for j in range(i-19,i+1)]
        rho=st.correlation(ret[:-1],ret[1:])
        z=dict(signal=t,rv20=vol,ret20=s/S[i-20]-1,ret3=s/S[i-3]-1,
            streak=streak,rho=rho,atm=atm,skew=sk,threshold=threshold,
            H1=s<S[i-20] and vol>=.18 and s>S[i-3],H2=streak>=3,H3=rho>0,
            H4=vol>atm if atm is not None else None,
            H5=(dates[i-2][:7]!=t[:7] or dates[i+2][:7]!=t[:7]) if t<'2026-09' else None,
            H6=sk>threshold if None not in (sk,threshold) else None,
            status='no_contract')
        # Outcome-only diagnostics. Never inputs to signal construction or selection.
        z['breakout']=int(not bounds[0]<=S[i+1]<=bounds[1]) if bounds else None
        z['rv_gap']=rv(S,i,idx[e])-atm if atm is not None and e in idx else None
        rows.append(z)
        key=select(q,t,s,dte)
        if key:
            exp,k,_=key
            assert exp in idx and idx[exp]-1>i+1
            z.update(expiry=exp,strike=k,dte=dte[exp],bucket=min(2,(dte[exp]-21)//7))
            pending=z,key
    assert not exits and not pending
    writecsv(out/'ledger.csv',rows)
    raw=json.dumps(manifest,sort_keys=True).encode()
    (out/'manifest.json').write_bytes(raw)
    return rows,hashlib.sha256(raw).hexdigest(),S[idx['2026-09-25']]/S[idx['2024-01-02']]-1

def pathstats(a):
    end=''
    total=peak=dd=need=streak=longest=0
    picks=[]
    for z in a:
        if z['entry']<=end: continue
        picks.append(z)
        end=z['exit']
        need=max(need,z['cost']-total)
        total+=z['pnl']
        peak=max(peak,total)
        dd=max(dd,peak-total)
        streak=streak+1 if z['pnl']<=0 else 0
        longest=max(longest,streak)
    return dict(n=len(picks),net=total,drawdown=dd,required=need,longest=longest,
        largest=max((z['pnl'] for z in picks),default=None)),picks

def summarize(rows,h,out):
    signal=[z for z in rows if h=='All' or z[h] is True]
    fills=[z for z in rows if z['status']=='filled']
    a=[z for z in signal if z['status']=='filled']
    base=dict(screen=h,signals=len(signal),missing=sum(z.get(h,True) is None for z in rows),
        status=dict(collections.Counter(z['status'] for z in signal)),
        exits=dict(collections.Counter(z['flag'] for z in a)),n=len(a))
    if not a: return dict(base,verdict='insufficient')
    paths,picks=pathstats(a)
    paths['annual']=len(picks)*365.25/((date.fromisoformat('2026-08-31' if h=='H5' else rows[-1]['signal'])-date.fromisoformat(rows[0]['signal'])).days+1)
    writecsv(out/(h+'_slot.csv'),picks)
    controls=collections.defaultdict(list)
    for z in fills:
        if h!='All' and z[h] is False: controls[z['quarter'],z['bucket']].append(z['pnl'])
    dif=[]
    for z in a:
        c=controls[z['quarter'],z['bucket']]
        if c: dif.append(z['pnl']-mean(c))
    y=[z['pnl'] for z in a]
    qtrs=sorted(set(quarter(z['signal']) for z in rows if h!='H5' or z['signal']<'2026-09'))
    blocks=[[z['pnl'] for z in a if z['quarter']==q] for q in qtrs]
    assert sum(map(len,blocks))==len(a)
    loo=[(sum(y)-sum(b))/(len(y)-len(b)) for b in blocks if b and len(b)<len(y)]
    rng=random.Random(271226)
    boot=[]
    for _ in range(5000):
        v=rng.choices(blocks,k=len(blocks))
        n=sum(map(len,v))
        if n: boot.append(sum(map(sum,v))/n)
    boot.sort()
    non=[z['pnl'] for z in a if z['entry'][:7] not in ('2026-03','2026-04')]
    diag={}
    if h in ('H2','H4'):
        key='breakout' if h=='H2' else 'rv_gap'
        for name,group in [('signal',signal),('all',rows)]:
            v=[z[key] for z in group if z[key] is not None]
            diag[name]=[len(v),mean(v)]
    active=sum(bool(b) for b in blocks)
    flags=[]
    if h!='All':
        if mean(y)<=0 or (dif and mean(dif)<=0): flags.append('reject')
        if any(v<=0 for v in [mean(y)-2,paths['net']]+loo+([mean(non)] if non else [])):
            flags.append('fragile')
        if len(y)<30 or active<6 or len(dif)<.8*len(y) or not non or not loo:
            flags.append('insufficient')
    yearly={}
    for yr in ['2024','2025','2026']:
        vals=[z['pnl'] for z in a if z['entry'].startswith(yr)]
        yearly[yr]=[len(vals),sum(vals),mean(vals)]
    return dict(base,avg=mean(y),net=sum(y),median=st.median(y),wins=sum(t>0 for t in y),
        gain=mean([t for t in y if t>0]),loss=mean([t for t in y if t<0]),spy=mean([z['spy'] for z in a]),
        matched=len(dif),uplift=mean(dif),stress=mean(y)-2,wide=mean([z['widepnl'] for z in a]),
        ex1=sum(sorted(y)[:-1]),ex5=sum(sorted(y)[:-5]),outside=mean(non),outside_sum=sum(non),
        quarters=active,loo=[min(loo),max(loo)] if loo else None,
        ci=[boot[int(len(boot)*p)] for p in (.025,.975)],slot=paths,year=yearly,diagnostic=diag,
        verdict=','.join(flags) or ('baseline' if h=='All' else 'review only'))

def main():
    out=Path(sys.argv[1])
    out.mkdir(exist_ok=False)
    rows,digest,buyhold=replay(Path('data/backtest_cache'),out)
    summaries=[summarize(rows,h,out) for h in ['All','H1','H2','H3','H4','H5','H6']]
    report=dict(data_hash=digest,code_hash=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        sessions=len(rows),buyhold=buyhold,results=summaries)
    (out/'results.json').write_text(json.dumps(report,indent=2,allow_nan=False))
    print(digest,len(rows),buyhold)
    for row in summaries:
        print(row['screen'],row['signals'],row['n'],row.get('avg'),row['verdict'])

if __name__=='__main__':
    main()
