"""AC-01. Run offline from trade-log root with Python 3.11+. Writes only new output."""
import argparse
import calendar
import csv
import hashlib
import json
import math
import random
import statistics as stat
from collections import Counter, defaultdict
from datetime import date, timedelta
from pathlib import Path

FUNDS = "QQQ IWM DIA XLF XLK XLE XLV XLI XLP XLY SMH TLT GLD SLV HYG".split()
STOCKS = "AAPL MSFT NVDA AMZN META GOOGL TSLA AMD AVGO NFLX ORCL CRM JPM BAC GS MS V MA XOM CVX UNH LLY PLTR INTC COST WMT HD CAT BA GE MU COIN".split()
SPLITS = {("WMT","2024-02-26"):3, ("NVDA","2024-06-10"):10,
          ("AVGO","2024-07-15"):10, ("NFLX","2025-11-17"):10}
D = date.fromisoformat
LEGS = ("CALL","PUT")


def avg(items):
    a = [v for v in items if v is not None]
    return stat.fmean(a) if a else None


def write_csv(path, rows):
    with path.open("x", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(dict.fromkeys(k for r in rows for k in r)))
        w.writeheader()
        w.writerows(rows)


def dump(path, obj):
    with path.open("x", encoding="utf-8") as f:
        json.dump(obj, f, indent=2, allow_nan=False, sort_keys=True)


class Cache:
    def __init__(self, base):
        self.base = base
        self.hashes = {}
        self.errors = Counter()
        self.days = sorted(p.stem for p in (base/"option_eod"/"SPY").glob("*.json")
                           if "2023-06-12" <= p.stem <= "2026-11-06")
        if len(self.days)!=856 or self.days[0]!="2023-06-12" or self.days[-1]!="2026-11-06":
            raise ValueError("Reference calendar differs from AC-01")
        self.index = {d:i for i,d in enumerate(self.days)}
        self.prices = {}
        self.jumps = {}
        self.inv = {}

    def read(self, p):
        data = p.read_bytes()
        name = p.relative_to(self.base).as_posix()
        digest = hashlib.sha256(data).hexdigest()
        if self.hashes.setdefault(name,digest)!=digest:
            raise RuntimeError("Cache changed during replay")
        return json.loads(data)

    def inventory(self):
        for s in FUNDS+STOCKS:
            vals = defaultdict(set)
            sources = sorted((self.base/"stock_eod").glob(s+"_*.json"))
            bad = 0
            for p in sources:
                try:
                    a = [(r[0], float(r[1])) for r in self.read(p)]
                    for d,x in a:
                        if d in self.index and 0<x<math.inf:
                            vals[d].add(x)
                except (ValueError,TypeError,IndexError,KeyError,OSError):
                    bad += 1
            prices = [next(iter(vals[d])) if len(vals[d])==1 else None for d in self.days]
            self.prices[s] = prices
            jumps = {}
            for i,(a,b) in enumerate(zip(prices,prices[1:]),1):
                if a and b and max(a/b,b/a)>1.4:
                    k = SPLITS.get((s,self.days[i]))
                    jumps[i] = k if k and abs(a/b/k-1)<=.15 else None
            self.jumps[s] = jumps
            files = {f.stem:f.stat().st_size for f in (self.base/"option_eod"/s).glob("*.json")
                     if f.stem in self.index}
            ok = sorted(d for d,v in files.items() if v)
            self.inv[s] = dict(symbol=s,kind="ETF" if s in FUNDS else "stock",
                sources=len(sources),bad_sources=bad,closes=sum(bool(x) for x in prices),
                conflicts=sum(len(v)>1 for v in vals.values()),chains=len(ok),
                first=ok[0] if ok else "",last=ok[-1] if ok else "",
                absent=len(prices)-len(files),empty=len(files)-len(ok),bytes=sum(files.values()),
                paired=sum(bool(prices[self.index[d]]) for d in ok),
                breaks=" ".join(self.days[i]+"="+str(k) for i,k in jumps.items()),
                signal_parsed=0,eligible=0,filled=0)

    def chain(self,s,i):
        t = self.days[i]
        try:
            a = self.read(self.base/"option_eod"/s/(t+".json"))
            if not isinstance(a,list) or not a: raise ValueError()
            q = {}
            for r in a:
                key = (r["expiration"],float(r["strike"]),r["right"])
                D(key[0])
                if (r["symbol"]!=s or key in q or key[2] not in LEGS or
                    not 0<key[1]<math.inf or str(r["created"])[:10]!=t):
                    raise ValueError()
                q[key] = r
            return q
        except (ValueError,KeyError,TypeError,OSError):
            self.errors[s+" "+t] += 1
            return {}

    def broken(self,s,i,j):
        # A split can change deliverables even if a vendor back-adjusted its closes.
        return (None in self.prices[s][i:j+1] or any(i<k<=j for k in self.jumps[s])
                or any(sym==s and self.days[i]<d<=self.days[j] for sym,d in SPLITS))


def cycles(days):
    for i,t in enumerate(days[:-1]):
        d = D(t)
        if d.year<2024: continue
        friday = d.replace(day=15)
        friday += timedelta(days=(calendar.FRIDAY-friday.weekday())%7)
        nxt = D(days[i+1])
        if d<=friday<nxt and nxt+timedelta(days=40)<=D(days[-1]):
            yield i


def ac(a):
    mu = stat.fmean(a)
    x = [v-mu for v in a]
    var = sum(v*v for v in x)
    return sum(u*v for u,v in zip(x,x[1:]))/var if var else None


def features(db,s,i):
    a = db.prices[s][i-252:i+1]
    if len(a)!=253 or None in a or a[-1]<5: return None
    r = []
    for j,(x,y) in enumerate(zip(a,a[1:]),i-251):
        factor = db.jumps[s].get(j,1)
        if factor is None: return None
        r.append(y*factor/x)
    p = ac([math.log(x) for x in r])
    b = ac([x-1 for x in r[-132:]])
    return (p,b) if None not in (p,b) else None


def valid(r,t,spot,k,right):
    if not r: return False
    try:
        b,a = r["bid"],r["ask"]
        return (0<b<=a<= (spot if right=="CALL" else k) and
                a+.05>=max(0,(spot-k)*(1 if right=="CALL" else -1)) and
                a+b>=.25 and a-b<=.1*(a+b)+1e-10 and
                min(r["bid_size"],r["ask_size"],r["volume"])>0 and
                r["created"][:10]==r["last_trade"][:10]==t)
    except (TypeError,KeyError): return False


def choose(q,t,entry,spot):
    choices = []
    for (e,k,right),r in q.items():
        if right!="CALL" or abs(k-spot)>.05*spot: continue
        n = (D(e)-D(entry)).days
        if 25<=n<=40 and all(valid(q.get((e,k,l)),t,spot,k,l) for l in LEGS):
            choices.append((abs(n-30),e,abs(k-spot),k))
    if choices:
        _,exp,_,strike = min(choices)
        return exp,strike


def close_leg(r,t):
    if not r: return 0,"missing"
    try:
        b,a = r["bid"],r["ask"]
        if b==0: return 0,"zero"
        if not (0<b<=a<math.inf and r["bid_size"]>0 and
                r["created"][:10]==r["last_trade"][:10]==t):
            return 0,"invalid"
        if a-b>.175*(a+b)+1e-10: return 0,"wide"
        return max(0,round(b*100-3,2)),"valid"
    except (TypeError,KeyError): return 0,"invalid"


def assign(a):
    for field,label in [("rho","q"),("rho132","q132")]:
        for j,z in enumerate(sorted(a,key=lambda r:(r[field],r["symbol"]))):
            z[label]=1+5*j//len(a)


def replay(db):
    log = []
    for i in cycles(db.days):
        t,en = db.days[i:i+2]
        group = []
        for s in STOCKS:
            z = dict(symbol=s,signal=t,entry=en,quarter=t[:4]+"Q"+str((int(t[5:7])-1)//3+1))
            log.append(z)
            q = db.chain(s,i)
            db.inv[s]["signal_parsed"] += int(bool(q))
            f = features(db,s,i)
            if not q: z["status"]="chain"; continue
            if not f: z["status"]="history"; continue
            spot = db.prices[s][i]
            pick = choose(q,t,en,spot)
            if not pick: z["status"]="no_pair"; continue
            e,k = pick
            z.update(rho=f[0],rho132=f[1],spot=spot,expiry=e,strike=k)
            group.append(z)
            db.inv[s]["eligible"] += 1
        if len(group)<15:
            for z in group: z["status"]="thin_month"
            continue
        assign(group)
        for z in group:
            price(db,i,z)
    return log


def price(db,i,z):
    s,e,k,en = (z[l] for l in ("symbol","expiry","strike","entry"))
    z.update(status="entry_reject",ret=0,call=0,put=0,stress=0)
    if db.broken(s,i,i+1): return
    spot = db.prices[s][i+1]
    q = db.chain(s,i+1)
    pair = [q.get((e,k,l)) for l in LEGS]
    if not all(valid(r,en,spot,k,l) for r,l in zip(pair,LEGS)): return
    db.inv[s]["filled"] += 1
    costs = [round(r["ask"]*100+3,2) for r in pair]
    mid = sum((r["ask"]+r["bid"])/2 for r in pair)
    j = max(j for j,t in enumerate(db.days) if t<e)
    assert i+1<j<len(db.days)-1
    ex = db.days[j]
    if e not in db.index or db.broken(s,i+1,j):
        legs = [(0,"uncertain")]*2
    else:
        chain = db.chain(s,j)
        legs = [close_leg(chain.get((e,k,l)),ex) for l in LEGS]
    cost = sum(costs)
    sale = sum(v for v,_ in legs)
    z.update(status="filled",exit=ex,entry_spot=spot,cost=cost,net=round(sale-cost,2),
             ret=sale/cost-1,stress=sum(max(v-3,0) for v,_ in legs)/(cost+6)-1,
             call=legs[0][0]/costs[0]-1,put=legs[1][0]/costs[1]-1,
             cflag=legs[0][1],pflag=legs[1][1],premium=mid/spot)
    if e in db.index and not db.broken(s,i+1,db.index[e]):
        end = db.prices[s][db.index[e]]
        z.update(gross=abs(end-k)/mid-1,move=abs(end/spot-1))


def monthly(a,field="ret"):
    groups = defaultdict(list)
    for z in a:
        if z.get(field) is not None: groups[z["signal"]].append(z[field])
    return {t:avg(x) for t,x in sorted(groups.items())}


def summary(a):
    fills = [z for z in a if z["status"]=="filled"]
    flags = Counter(z[l] for z in fills for l in ("cflag","pflag"))
    costs = [z["cost"] for z in fills]
    net = [z["net"] for z in fills]
    peak = max((sum(z["cost"] for z in fills if z["entry"]<=t<=z["exit"])
                for t in set(z["entry"] for z in fills)),default=0)
    return dict(n=len(a),filled=len(fills),months=len(monthly(a)),flags=dict(flags),
        fill=len(fills)/len(a) if a else 0,
        uncertain=1-(flags["valid"]+flags["zero"])/(2*len(fills)) if fills else 1,
        filled_return=avg(monthly(fills).values()),median_cost=stat.median(costs) if costs else None,
        gross_count=sum("gross" in z for z in fills),peak_open_debits=round(peak,2),
        one_lot_net=round(sum(net),2),one_lot_debits=round(sum(costs),2),
        best=max(net,default=None),worst=min(net,default=None),
        wins=sum(x>0 for x in net),double=sum(p>=c for p,c in zip(net,costs)),
        **{k:avg(monthly(a,k).values()) for k in ("rho","rho132","ret","call","put",
                                                 "stress","gross","move","premium")})


def contrast(a,key,field="ret"):
    hi,lo = [monthly([z for z in a if z[key]==q],field) for q in (5,1)]
    return {t:v-lo[t] for t,v in hi.items() if t in lo}


def interval(values,quarters):
    if not values: return None
    blocks = defaultdict(list)
    for t,v in values.items(): blocks[quarters[t]].append(v)
    rng = random.Random(271226)
    x = list(blocks.values())
    sims = []
    for _ in range(10000):
        sample = rng.choices(x,k=len(x))
        sims.append(sum(map(sum,sample))/sum(map(len,sample)))
    sims.sort()
    return [sims[250],sims[9750]]


def analyze(rows,key):
    a = [z for z in rows if key in z]
    if not a: return {"decision":["insufficient"]}
    quarters = {z["signal"]:z["quarter"] for z in a}
    qs = [summary([z for z in a if z[key]==g]) for g in range(1,6)]
    top,bot = qs[-1],qs[0]
    all_names = summary(a)
    spread = contrast(a,key)
    high = monthly([z for z in a if z[key]==5])
    delta = avg(spread.values())
    hi_ci,ci = interval(high,quarters),interval(spread,quarters)
    loo = {}
    for field in ("symbol","quarter"):
        loo[field] = {k:avg(contrast([z for z in a if z[field]!=k],key).values())
                      for k in sorted(set(z[field] for z in a))}
    filled = avg(contrast([z for z in a if z["status"]=="filled"],key).values())
    verdict = []
    if (len(high)<24 or len(set(quarters.values()))<8 or
        any(z["fill"]<.75 or z["uncertain"]>.1 for z in (top,bot))):
        verdict.append("insufficient")
    if min(delta,top["ret"],top["ret"]-all_names["ret"])<=0:
        verdict.append("reject")
    if (min(hi_ci[0],ci[0],top["stress"],filled or 0)<=0 or
        any(l["ret"]>=r["ret"] for l,r in zip(qs,qs[1:])) or
        any((v or 0)<=0 for d in loo.values() for v in d.values())):
        verdict.append("fragile")
    yearly = {y:dict(top=avg(v for t,v in high.items() if t.startswith(y)),
                     gap=avg(v for t,v in spread.items() if t.startswith(y)))
              for y in sorted(set(t[:4] for t in high))}
    return dict(quintiles=qs,universe=all_names,high_minus_low=delta,filled_gap=filled,
                high_ci=hi_ci,gap_ci=ci,leave_out=loo,year=yearly,monthly_high=high,
                monthly_gap=spread,decision=verdict or ["review only"])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("out",type=Path)
    parser.add_argument("--cache",type=Path,default=Path("data/backtest_cache"))
    parser.add_argument("--inventory-only",action="store_true")
    args = parser.parse_args()
    db = Cache(args.cache)
    db.inventory()
    args.out.mkdir(exist_ok=False,parents=True)
    write_csv(args.out/"coverage.csv",list(db.inv.values()))
    print("Non-SPY inventory",len(db.inv),"instruments with paired sessions",
          sum(r["paired"]>0 for r in db.inv.values()),flush=True)
    samples = []
    for s in FUNDS+STOCKS:
        files = [i for i,t in enumerate(db.days) if (args.cache/"option_eod"/s/(t+".json")).is_file()]
        for i in sorted(set(files[:1]+files[len(files)//2:len(files)//2+1]+files[-1:])):
            q = db.chain(s,i)
            samples.append(dict(symbol=s,session=db.days[i],rows=len(q),
                                has_calls=any(k[2]=="CALL" for k in q),
                                has_puts=any(k[2]=="PUT" for k in q)))
    write_csv(args.out/"chain_samples.csv",samples)
    if args.inventory_only: return
    log = replay(db)
    write_csv(args.out/"inventory.csv",list(db.inv.values()))
    write_csv(args.out/"private_ledger.csv",log)
    dump(args.out/"manifest.json",db.hashes)
    digest = lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
    results = dict(primary=analyze(log,"q"),sensitivity=analyze(log,"q132"),
        rejects=dict(Counter(z["status"] for z in log)),bad_chain_reads=sum(db.errors.values()),
        code_hash=digest(Path(__file__)),manifest_hash=digest(args.out/"manifest.json"))
    dump(args.out/"results.json",results)
    dump(args.out/"chain_errors.json",dict(db.errors))
    for label in ("primary","sensitivity"):
        result = results[label]
        print(label,result["decision"],result.get("high_minus_low"))
        for index,q in enumerate(result.get("quintiles",[]),1):
            print(index,q["n"],q["filled"],q["ret"],q["call"],q["put"],q["one_lot_net"])


if __name__=="__main__":
    main()
