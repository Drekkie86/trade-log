from cash import *
p=Path(sys.argv[1])
cfg=json.loads((p/'parameters.json').read_text())
limit=int(round(cfg['cash_usd']*100)//8)/100
rows=json.loads((p/'run1/events.json').read_text())
for ex in [[],['TSLA'],['AMD'],['AMD','TSLA']]:
 s=prepare([z for z in rows if z['symbol'] not in ex])
 s=[(t,a,dict(z,status='budget') if z.get('cost',0)>limit else z) for t,a,z in s]
 b,tr,d,_=replay(s,cfg['cash_usd'],trace=True)
 print(ex,b/cfg['usd_per_eur'],len(tr),min(z['balance'] for z in tr),[(z['symbol'],z['entry'],z['pnl']) for z in tr if z['pnl']>0])
 for m in range(22):
  _,window,_,_=replay([x for x in s if m<=12*(int(x[0][:4])-2024)+int(x[0][5:7])-1<m+12],cfg['cash_usd'],trace=True)
  print(m,any(z['pnl']==3921 for z in window),window[-1]['balance'] if window else cfg['cash_usd'])
 if not ex:
  for z in tr:
   if z['pnl']<4*z['cost']:continue
   print(z['symbol'],z['strike'],z['expiry'],z['cost'])
   for k in ['entry','exit']:
    r,=[r for r in json.loads((Path('data/backtest_cache/option_eod')/z['symbol']/(z[k]+'.json')).read_text()) if r['strike']==z['strike'] and r['expiration']==z['expiry'] and r['right']=='CALL']
    print(z[k],r['bid'],r['ask'],r['volume'],r['last_trade'])
    assert round(r['ask']*100+3,2)==z['cost'] if k=='entry' else round(r['bid']*100-3-z['cost'],2)==z['pnl']
