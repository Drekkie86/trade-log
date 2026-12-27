from fetch import *
import statistics as st,math,hashlib
def read(n):return list(csv.DictReader((p/n).open()))
panel=read('private_panel.csv');trades=read('private_trades.csv')
assert len(rows)==len(panel)+len(read('missing.csv'))
start=float(sys.argv[1])*1.10
cash=start*.9975
for a in read('private_cash.csv'):
 d=a['date'];b=[z for z in trades if z['entry']==d]
 assert sum(float(z['cost']) for z in b)<=cash
 for z in b:
  sym=z['symbol'];f=p/(alias.get(sym,sym)+'.json')
  j=json.loads(f.read_bytes())['chart']['result'][0]
  dates=[dt.datetime.fromtimestamp(i,dt.timezone.utc).date().isoformat() for i in j['timestamp']]
  i=dates.index(d);assert dates[i+4]==z['exit']
  quotes=j['indicators']['quote'][0];adj=j['indicators']['adjclose'][0]['adjclose']
  factor=math.prod(x['numerator']/x['denominator'] for x in j.get('events',{}).get('splits',{}).values() if x['date']>j['timestamp'][i]+43200)
  qty=int(z['qty'])
  debit=qty*factor*quotes['open'][i]*1.0045+1
  credit=qty*factor*quotes['close'][i]*adj[i+4]/adj[i]*.9955-1
  assert abs(debit-float(z['cost']))<.0001 and abs(credit-float(z['proceeds']))<.0001
  cash+=credit-debit
 assert abs(cash-float(a['cash']))<.001
print('verified',len(trades),cash*.9975/1.1)
bs=read('baskets.csv')
def vals(side):
 return {d:st.mean([float(r['excess']) for r in bs if r['side']==side and r['date']==d]) for d in set(x['date'] for x in bs if x['side']==side)}
o=vals('out');i=vals('in')
print('same date spread',st.mean(o[k]-i[k] for k in o if k in i))
print('gross 0.5pp N',math.ceil((2.8*st.stdev(o.values())/.005)**2))
print('drop best worst',sorted(o.items(),key=lambda z:z[1])[::len(o)-1])
(p/'hashes.txt').write_text(''.join(hashlib.sha256(f.read_bytes()).hexdigest()+' '+f.name+'\n' for f in sorted(p.glob('*.json'))))
