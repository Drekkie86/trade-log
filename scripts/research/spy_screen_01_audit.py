from pathlib import Path
import json,csv,hashlib,sys
def audit(out):
    base=Path('data/backtest_cache/option_eod/SPY')
    days=sorted(p.stem for p in base.glob('*.json'))
    results=json.loads((out/'results.json').read_text())
    rows=list(csv.DictReader((out/'ledger.csv').open()))
    assert len(rows)==len(set(z['signal'] for z in rows))==686
    filled=[z for z in rows if z['status']=='filled']
    checks={}
    for z in filled:
        i=days.index(z['signal'])
        assert days[i+1]==z['entry']<z['exit']==days[days.index(z['expiry'])-1]
        assert int(z['bucket'])==(0 if int(z['dte'])<28 else 1 if int(z['dte'])<35 else 2)
        for t in ('entry','exit'): checks.setdefault(z[t],[]).append((t,z))
    for day,items in checks.items():
        data=json.loads((base/(day+'.json')).read_bytes())
        q={(r['expiration'],r['strike']):r for r in data if r['right']=='CALL'}
        for side,z in items:
            r=q[z['expiry'],float(z['strike'])]
            if side=='entry':
                assert round(r['ask']*100)+3==float(z['cost'])
                continue
            bid,ask=r['bid'],r['ask']
            valid=(bid>0 and ask>=bid and r['bid_size']>0 and r['last_trade'][:10]==day
                   and r['created'][:10]==day and (ask-bid)/(ask+bid)<=.17500000001)
            assert valid==(z['flag']=='valid')
            proceeds=max(round(bid*100)-3,0) if valid else 0
            assert proceeds-float(z['cost'])==float(z['pnl'])
    for row in results['results']:
        h=row['screen']
        a=[z for z in filled if h=='All' or z[h]=='True']
        assert len(a)==row['n'] and sum(float(z['pnl']) for z in a)==row['net']
        picks=[]
        for z in a:
            if not picks or z['entry']>picks[-1]['exit']: picks.append(z)
        assert sum(float(z['pnl']) for z in picks)==row['slot']['net']
        assert len(picks)==row['slot']['n']
        if h=='H1': print('H1 slot',[(z['entry'],z['exit'],z['pnl']) for z in picks])
    print('Verified entries, exits, totals and one-slot paths',len(filled))
if __name__=='__main__': audit(Path(sys.argv[1]))
