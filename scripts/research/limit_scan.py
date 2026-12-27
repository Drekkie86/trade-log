"""Shared balance H1. Use with spy_screen_01.py at #186. No network."""
from pathlib import Path
import math, json, csv, sys, random, hashlib
from collections import defaultdict, Counter
from datetime import date
from spy_screen_01 import quality, select, exit_price, rv, writecsv

FUNDS = "QQQ IWM DIA XLF XLK XLE XLV XLI XLP XLY SMH TLT GLD SLV HYG".split()
STOCKS = "AAPL MSFT NVDA AMZN META GOOGL TSLA AMD AVGO NFLX ORCL CRM JPM BAC GS MS V MA XOM CVX UNH LLY PLTR INTC COST WMT HD CAT BA GE MU COIN".split()
SPLITS = {("WMT","2024-02-26"):3, ("NVDA","2024-06-10"):10,
          ("AVGO","2024-07-15"):10, ("NFLX","2025-11-17"):10}
D = date.fromisoformat

SPLITS.update({(x,"2025-12-05"):2 for x in ("XLK","XLY","XLE")})
NAMES = sorted(["SPY"]+FUNDS+STOCKS)
BASE = Path("data/backtest_cache")
DIGEST = {}


def read(p):
    data=p.read_bytes()
    DIGEST[p.relative_to(BASE).as_posix()]=hashlib.sha256(data).hexdigest()
    return json.loads(data)


def scan(sym,days,idx):
    prices=defaultdict(set)
    for p in sorted((BASE/"stock_eod").glob(sym+"_*.json")):
        for d,v,*_ in read(p):
            if 0<v<math.inf: prices[d].add(v)
    S=[next(iter(prices[d])) if len(prices[d])==1 else None for d in days]
    jumps={}
    for i,(a,b) in enumerate(zip(S,S[1:]),1):
        if not a or not b or max(a/b,b/a)>1.4 or (sym,days[i]) in SPLITS:
            factor=SPLITS.get((sym,days[i]))
            jumps[i]=factor if a and b and factor and abs(a/b/factor-1)<=.15 else None
    signals={}
    for i,t in enumerate(days):
        if not '2024-01-02'<=t<='2026-09-25': continue
        w=S[i-20:i+1]
        js=[(j,k) for j,k in jumps.items() if i-20<j<=i]
        if None in w or any(not k for j,k in js): continue
        for j,k in js:
            w[:j-i+20]=[x/k for x in w[:j-i+20]]
        v=rv(w,0,20)
        if v>=.18:
            level=0 if w[-1]>=w[0] else 1 if w[-1]<=w[-4] else 2
            signals[i]=(level,v)
    rows=[]
    entries={}
    exits=defaultdict(list)
    for i,t in enumerate(days):
        if i not in signals and i not in entries and i not in exits: continue
        q={}
        try:
            a=read(BASE/"option_eod"/sym/(t+".json"))
            for r in a:
                if r['right']!='CALL': continue
                key=r['expiration'],float(r['strike']),'CALL'
                if key in q or r['symbol']!=sym or str(r['created'])[:10]!=t:
                    raise ValueError()
                q[key]=r
        except (FileNotFoundError,ValueError,TypeError,KeyError):
            q={}
        for z,key in exits.pop(i,[]):
            flag,v,w=exit_price(q.get(key),t)
            if any(idx[z['entry']]<j<=i for j in jumps):
                flag,v,w='break',0,0
            z.update(ret=S[i]/S[z['ix']]-1 if flag!='break' else None,flag=flag,exit=t,pnl=round(v-z['cost'],2),wide=round(w-z['cost'],2))
        if i in entries:
            z,key=entries.pop(i)
            r=q.get(key)
            if i in jumps or not r: z['status']='missing'
            else:
                lo,hi,o,c=[r.get(x) or 0 for x in ('low','high','open','close')]
                bar=bool(r['volume']>=1 and r['last_trade'] and r['last_trade'][:10]==t and 0<lo<=min(o,c)<=max(o,c)<=hi)
                z.update(status='observed',low=lo if bar else None,ask=r['ask'] if quality(r,t) else None,cost=0)
                exits[idx[key[0]]-1].append((z,key))
        if i in signals:
            z=dict(signal=t,symbol=sym,entry=days[i+1],clean=i+1 not in jumps,level=signals[i][0],vol=signals[i][1],ix=i+1,status='no_contract' if q else 'no_chain')
            rows.append(z)
            dte={e:(D(e)-D(t)).days for e in set(k[0] for k in q)}
            key=select(q,t,S[i],dte)
            if key:
                e,k,_=key
                r=q[key]
                z.update(expiry=e,strike=k,spread=round(2*(r['ask']-r['bid'])/(r['ask']+r['bid']),12),
                         volume=r['volume'])
                if e in idx: entries[i+1]=z,key
                else: z['status']='invalid_expiry'
    assert not entries and not exits
    return rows


def worker(args):
    DIGEST.clear()
    rows=scan(*args)
    print(args[0],len(rows),flush=True)
    return rows,dict(DIGEST)


def collect(out):
    days=sorted(p.stem for p in (BASE/'option_eod/SPY').glob('*.json')
                if '2023-06-12'<=p.stem<='2026-11-06')
    assert len(days)==856
    idx={d:i for i,d in enumerate(days)}
    rows=[]
    from concurrent.futures import ProcessPoolExecutor
    with ProcessPoolExecutor(6) as pool:
        for a,h in pool.map(worker,[(s,days,idx) for s in NAMES]):
            rows+=a
            DIGEST.update(h)
    (out/'events.json').write_text(json.dumps(rows,allow_nan=False))
    (out/'hashes.json').write_text(json.dumps(DIGEST,sort_keys=True))
    writecsv(out/'signals.csv',rows)
    return rows


if __name__=='__main__' and sys.argv[1]=='scan':
    output=Path(sys.argv[2])
    output.mkdir(exist_ok=False)
    collect(output)
