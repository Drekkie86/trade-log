from pathlib import Path
import json,csv,sys
from collections import defaultdict
from datetime import date
p=Path(sys.argv[1])
start=json.loads(Path(sys.argv[2]).read_text())['cash_usd']
a=json.loads((p/'events.json').read_text())
assert len(set(z['symbol'] for z in a))<=48
days=sorted(f.stem for f in Path('data/backtest_cache/option_eod/SPY').glob('*.json')
            if '2023-06-12'<=f.stem<='2026-11-06')
by=defaultdict(list)
for z in a:
    if 'spread' in z: by[z['signal']].append(z)
for scenario in ['main','wide','spy']:
    bal=start
    end=''
    check=[]
    for t,opts in sorted(by.items()):
        if t<end: continue
        if scenario=='spy': opts=[z for z in opts if z['symbol']=='SPY']
        if not opts: continue
        z=sorted(opts,key=lambda x:(x['spread'],-x['volume'],x['symbol']))[0]
        if z['status']!='fill' or z['cost']>bal: continue
        assert days[days.index(t)+1]==z['entry'] and z['entry']>end
        end=days[days.index(z['expiry'])-1]
        assert z['exit']==end
        def fetch(d):
            f=Path('data/backtest_cache/option_eod')/z['symbol']/(d+'.json')
            if not f.exists():return None
            return next((r for r in json.loads(f.read_bytes()) if r['right']=='CALL'
                         and r['strike']==z['strike'] and r['expiration']==z['expiry']),None)
        r=fetch(z['entry'])
        debit=round(r['ask']*100+3,2)
        assert debit==z['cost'] and 50<=debit<=150
        x=fetch(end)
        v=0
        if x and x['bid']>0 and x['ask']>=x['bid'] and x['bid_size']>0 and x['last_trade'][:10]==end and z['flag']!='break':
            if scenario=='wide' or (x['ask']-x['bid'])/(x['ask']+x['bid'])<=.17500000001:
                v=max(0,round(x['bid']*100-3,2))
        bal=round(bal-debit+v,2)
        check.append((z['entry'],z['symbol'],bal))
    actual=[(r['entry'],r['symbol'],float(r['balance'])) for r in csv.DictReader(open(p/(scenario+'.csv')))]
    assert actual==check
    print(scenario,len(check),bal,'verified')
