from limit_eval import *
import csv
from decimal import Decimal as D
from spy_screen_01 import exit_price
from collections import Counter
threshold=D(limit)/10000
for k in (1,3):
    cash=D(str(start))*k
    ledger=list(csv.DictReader(open(out/('strict'+str(k)+'.csv'))))
    for z in ledger:
        def quote(t):
            f=Path('data/backtest_cache/option_eod')/z['symbol']/(z[t]+'.json')
            if not f.exists():return None
            return next((r for r in read(f) if r['right']=='CALL' and r['expiration']==z['expiry'] and r['strike']==float(z['strike'])),None)
        r=quote('entry')
        assert D(str(r['low']))<=threshold-D('.01') and r['volume']>0 and cash>=threshold*100+3
        v=exit_price(quote('exit'),z['exit'])[1] if z['flag']!='break' else 0
        cash+=D(str(v))-threshold*100-3
        assert cash*100==int(z['balance'])
    print('checked',k,len(ledger),cash,ledger[-1]['exit'],min(int(z['balance']) for z in ledger))
    print('first',[(z['entry'],z['symbol'],z['low'],z['ask']) for z in ledger[:3]])
    print('wins',[(z['entry'],z['symbol'],z['net']) for z in ledger if int(z['net'])>0])
    s=prepare([z for z in rows if z['level']==2])
    w=[run(s,k,'strict',m) for m in range(22)]
    print('positive with AMD',sum(b>round(start*100*k) and any(z['symbol']=='AMD' and z['net']>300000 for z in a) for b,a,d in w))
