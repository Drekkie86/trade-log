from four_eval import *
import csv
for label in ['all','AMD_TSLA']:
    for g in 'ABCD':
        for z in csv.DictReader(open(q/(label+g+'.csv'))):
            for k in ['entry','exit']:
                path=Path('data/backtest_cache/option_eod')/z['symbol']/(z[k]+'.json')
                if not path.exists():assert k=='exit' and z['flag']=='missing';continue
                a=[r for r in read(path) if r['right']=='CALL' and r['strike']==float(z['strike']) and r['expiration']==z['expiry']]
                if k=='entry':assert round(100*a[0]['ask']+3,2)==float(z['cost'])
                if k=='exit' and z['flag']=='valid':assert round(max(0,100*a[0]['bid']-3)-float(z['cost']),2)==float(z['pnl'])
print('quotes checked')
s=prepare(old)
for a in run(s)[1]:
    if a['pnl']>=4*a['cost']:
        z,=[z for z in rows if z['symbol']==a['symbol'] and z['signal']==a['signal']]
        print('former',z['entry'],z['symbol'],z['level'],z['status'],z.get('cost'),z.get('pnl'))
for ex in [(),('AMD','TSLA')]:
    s=prepare([z for z in rows if z['symbol'] not in ex and z['level']==3])
    print(ex,[(z['symbol'],z['entry'],z['pnl'],z['wide']) for z in run(s,4)[1] if z['pnl']>0 or z['wide']!=z['pnl']])
    for g in [2,3]:
        t=prepare([z for z in rows if z['symbol'] not in ex and z['level']>=g])
        wc=Counter()
        for m in range(22):
            b,tr,d=run([x for x in t if m<=month(x[0])<m+12])
            if b>=2*start:wc.update((z['symbol'],z['entry'],z['pnl']) for z in tr if z['pnl']>0)
        print(g,wc.most_common(3))
