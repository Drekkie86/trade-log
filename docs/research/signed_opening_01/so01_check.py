from pathlib import Path
import json,csv,sys,zipfile,io
import decimal
from decimal import Decimal as D
from datetime import date
root=Path('data/backtest_cache/option_eod')
folder=Path(sys.argv[1])
with zipfile.ZipFile(folder/'christiania_xm01_fx.zip') as arc:
    rates={x['Date']:D(x['USD']) for x in csv.DictReader(io.TextIOWrapper(arc.open('eurofxref-hist.csv'))) if x['USD'] not in ('','N/A')}
def check(sym,cp,k,e,entry,exit):
    def tick(d):
        records=json.loads((root/sym/(d+'.json')).read_text(),parse_float=D)
        v,=[r for r in records if r['symbol']==sym and r['expiration']==e and r['strike']==k and r['right'][0]==cp]
        assert v['created'][:10]==d and v['ask']>=v['bid']>=0
        assert v['bid_size']>0 and v['ask_size']>0
        return v
    opening=tick(entry)
    liquidation=tick(exit)
    ask=opening['ask']*100
    bid=liquidation['bid']*100
    assert ask>0 and (opening['ask']-opening['bid'])<=opening['ask']*D('.25')
    cost=(ask+2)*D('1.0025')/rates[entry]
    sale=max(0,bid-2)*D('.9975')/rates[exit]
    print(sym,entry,exit,ask,bid,round(cost,5),round(sale-cost,5),opening['last_trade'],liquidation['last_trade'])
    return sale-cost
assert abs(check('SPY','P',520,'2025-04-17','2025-03-28','2025-04-04')-D('1993.24'))<D('.005')
assert abs(check('SPY','P',520,'2025-04-17','2025-03-31','2025-04-04')-D('2020.42'))<D('.005')
assert abs(check('TLT','C',92,'2025-04-11','2025-03-31','2025-04-04')-D('70.53'))<D('.005')
