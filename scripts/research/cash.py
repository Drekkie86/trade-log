"""Run after h1.py scan. Private cash settings passed separately."""
import sys,json,random,statistics as st
from collections import Counter,defaultdict
from pathlib import Path
from spy_screen_01 import writecsv


def prepare(rows):
    by=defaultdict(list)
    for z in rows:
        if 'spread' in z: by[z['entry']].append(z)
    return [(t,sorted(a,key=lambda z:z['symbol']),
             min(a,key=lambda z:(z['spread'],-z['volume'],z['symbol']))) for t,a in sorted(by.items())]


def replay(schedule,start,field='pnl',rng=None,trace=False):
    end=''
    bal=peak=start
    dd=0
    picks=[]
    count=Counter()
    for t,options,best in schedule:
        if bal<50: break
        if t<=end:
            count['busy']+=1
            continue
        z=rng.choice(options) if rng else best
        if len(options)>1: count['contested']+=1
        if z['status']!='fill':
            count[z['status']]+=1
            continue
        if z['cost']>bal:
            count['cash']+=1
            continue
        end=z['exit']
        bal=round(bal+z[field],2)
        assert bal>=0 and t<end
        peak=max(peak,bal)
        dd=max(dd,round(peak-bal,2))
        if trace: picks.append(dict(z,balance=bal,choices=len(options)))
    return bal,picks,dd,dict(count)


def main(p,settings):
    args=json.loads(settings.read_text())
    start=args['cash_usd']
    fx=args['usd_per_eur']
    assert start==round(args['eur']*fx,2)
    rows=json.loads((p/'events.json').read_text())
    spy=[z for z in rows if z['symbol']=='SPY']
    assert len(spy)==35 and sum(z['status']=='fill' for z in spy)==27
    assert [z['pnl'] for z in replay(prepare(spy),1e6,trace=True)[1]]==[-68,-119,-127,1417,-75]
    sch=prepare(rows)
    print('Signals',len(rows),Counter(z['status'] for z in rows),len(sch),'candidate dates',
          len(set(z['symbol'] for z in rows)),'symbols',Counter(z['flag'] for z in rows if 'flag' in z))
    report={}
    for name,s,f in [('main',sch,'pnl'),('wide',sch,'wide'),('spy',prepare(spy),'pnl')]:
        bal,tr,dd,c=replay(s,start,f,trace=True)
        print(name,len(tr),bal,round(bal/fx,2),dd,c)
        if name=='main':
            for z in tr: print(*(z[k] for k in ['entry','symbol','exit','cost','flag','pnl','wide','balance','choices']))
        if tr: writecsv(p/(name+'.csv'),tr)
        report[name]=dict(cash=bal,drawdown=dd,counts=c,n=len(tr))
    rng=random.Random(args['seed'])
    values=sorted(replay(sch,start,rng=rng)[0] for _ in range(10000))
    report['random']=dict(median=st.median(values),p05=values[499],p95=values[9499],
                         profitable=sum(x>start for x in values),depleted=sum(x<50 for x in values),
                         distinct=len(set(values)),mean=st.mean(values))
    print(report['random'])
    (p/'balances.json').write_text(json.dumps(report,indent=2))
    (p/'random.json').write_text(json.dumps(values))


if __name__=='__main__': main(Path(sys.argv[1]),Path(sys.argv[2]))
