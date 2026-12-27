"""H1 recovery ratio. Run from repository root with original private H1 data."""
from h1 import BASE, SPLITS, NAMES, D, quality, writecsv
from cash import prepare, replay
from collections import defaultdict, Counter
from pathlib import Path
import math, sys, json, statistics as st, hashlib, random


def verified(p, expected):
    data=p.read_bytes()
    if hashlib.sha256(data).hexdigest()!=expected:
        raise ValueError(f'input differs: {p.name}')
    return json.loads(data)


def rank(z):
    return (-z['ratio'],z['spread'],-z['volume'],z['symbol'])


def enrich(p,out):
    hashes=verified(p/'hashes.json','5227182bc4c4bc2abddebda0c4a3fa422176405a97c770225b8a6c2e04e6f072')
    rows=verified(p/'events.json','29399bb1c7d75fc71750661bbbc91045d5234040312986ad858702eb90efa474')
    def read(f):
        return verified(f,hashes[f.relative_to(BASE).as_posix()])
    days=sorted(f.stem for f in (BASE/'option_eod/SPY').glob('*.json')
                if '2023-06-12'<=f.stem<='2026-11-06')
    assert len(days)==856
    idx={t:i for i,t in enumerate(days)}
    for sym in NAMES:
        px=defaultdict(set)
        for f in sorted((BASE/'stock_eod').glob(sym+'_*.json')):
            for t,x,*_ in read(f):
                if 0<x<math.inf: px[t].add(x)
        for z in rows:
            if z['symbol']!=sym or 'spread' not in z: continue
            t=z['signal']
            i=idx[t]
            assert days[i+1]==z['entry']
            dates=days[i-3:i+1]
            assert all(len(px[d])==1 for d in dates)
            start,spot=[next(iter(px[d])) for d in (dates[0],t)]
            move=spot*math.prod(SPLITS.get((sym,d),1) for d in dates[1:])/start-1
            q=read(BASE/'option_eod'/sym/(t+'.json'))
            r,=[r for r in q if r['right']=='CALL' and r['expiration']==z['expiry']
                and r['strike']==z['strike']]
            assert quality(r,t) and r['symbol']==sym and r['volume']==z['volume']
            a,b=r['ask'],r['bid']
            assert round(2*(a-b)/(a+b),12)==z['spread']
            hurdle=(z['strike']+a+.06)/spot-1
            assert move>0 and hurdle>0 and math.isfinite(move/hurdle)
            z.update(move=move,hurdle=hurdle,ratio=round(move/hurdle,12),ask=a,spot=spot,
                     dte=(D(z['expiry'])-D(t)).days)
    out.mkdir(exist_ok=False)
    (out/'scored.json').write_text(json.dumps(rows,allow_nan=False))
    print('scored',sum('ratio' in z for z in rows))


if __name__=='__main__' and sys.argv[1]=='score':
    enrich(Path(sys.argv[2]),Path(sys.argv[3]))
