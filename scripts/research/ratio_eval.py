"""Paired selection comparison and private shared-account ledger."""
from ratio import *


def interval(blocks):
    rng=random.Random(271226)
    x=[(sum(a),len(a)) for a in blocks.values()]
    sims=[]
    for _ in range(10000):
        a=rng.choices(x,k=len(x))
        sims.append(sum(v for v,n in a)/sum(n for v,n in a))
    sims.sort()
    return [sims[250],sims[9750]]


def compare(sched):
    pairs=[]
    for t,a,b in sched:
        if len(a)<2: continue
        top=min(a,key=rank)
        pairs.append(dict(t=t,quarter=t[:4]+str((int(t[5:7])-1)//3),changed=b!=top,
            original=b.get('pnl',0),ratio=top.get('pnl',0),uniform=st.mean(z.get('pnl',0) for z in a),
            oldfill='pnl' in b,newfill='pnl' in top,uniformfill=st.mean(int('pnl' in z) for z in a),
            oldh=b['hurdle'],newh=top['hurdle'],oldd=b['dte'],newd=top['dte']))
    print('contests',len(pairs),sum(z['changed'] for z in pairs))
    print({k:round(st.mean(z[k] for z in pairs),5) for k in list(pairs[0])[3:]})
    for k in ['original','uniform']:
        blocks=defaultdict(list)
        for z in pairs: blocks[z['quarter']].append(z['ratio']-z[k])
        print(k,st.mean(z['ratio']-z[k] for z in pairs),interval(blocks),
              'positive quarters',sum(sum(a)>0 for a in blocks.values()),len(blocks))
    return pairs


def main(p,args):
    data=json.loads((p/'scored.json').read_text())
    fx=args['usd_per_eur']
    start=args['cash_usd']
    assert round(fx*args['eur'],2)==start
    for name in ['all','no_TSLA']:
        old=prepare([z for z in data if name=='all' or z['symbol']!='TSLA'])
        new=[(t,a,min(a,key=rank)) for t,a,b in old]
        print(name)
        writecsv(p/(name+'_pairs.csv'),compare(old))
        for label,s,field in [('old',old,'pnl'),('ratio',new,'pnl'),('wide',new,'wide')]:
            end,tr,dd,c=replay(s,start,field,trace=True)
            print(label,'USD/EUR',end,round(end/fx,2),'n,wins,ddUSD',len(tr),
                sum(z[field]>0 for z in tr),dd,c)
            if label!='ratio': continue
            assert all(x['exit']<y['entry'] for x,y in zip(tr,tr[1:]))
            bal=start
            for z in tr:
                assert z['cost']<=bal
                bal=round(bal+z['pnl'],2)
                assert z['balance']==bal
                z.update(eur_net=round(z['pnl']/fx,2),eur_cash=round(bal/fx,2))
                print(z['entry'],z['symbol'],z['cost'],z['flag'],z['pnl'],z['eur_cash'])
            if tr: writecsv(p/(name+'_ledger.csv'),tr)
        for t,a,b in new:
            if t=='2024-06-21':
                print('June ranking',[(z['symbol'],round(z['ratio'],3)) for z in sorted(a,key=rank)])


if __name__=='__main__': main(Path(sys.argv[1]),json.loads(Path(sys.argv[2]).read_text()))
