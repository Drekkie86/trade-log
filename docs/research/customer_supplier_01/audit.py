import csv,json,datetime as dt,statistics as st,hashlib
from pathlib import Path
p=Path(__file__).parent
def read(n):return list(csv.DictReader((p/n).open()))
panel=read('panel.csv');ev=read('events.csv')
assert len(ev)==81 and len(panel)==243
sec=json.loads((p/'filings.json').read_text())
raw={}
for t in list(sec)+['XLY','XLP']:
 r=json.loads((p/(t+'.json')).read_text())['chart']['result'][0]
 assert r['meta']['symbol']==t and r['meta']['currency']=='USD'
 raw[t]={dt.datetime.fromtimestamp(b,dt.timezone.utc).date().isoformat():(o,c,z) for b,o,c,z in zip(r['timestamp'],r['indicators']['quote'][0]['open'],r['indicators']['quote'][0]['close'],r['indicators']['adjclose'][0]['adjclose'])}
for z in panel:
 t=z['supplier'];d=z['event'];e=z['entry'];f=z['end']
 assert z['vintage']==max(a[0] for a in sec[t][1] if a[0]<d)
 def calc(t):
  days=sorted(raw[t]);j=days.index(d)
  assert (days[j+1],days[j+5])==(e,f)
  o,c,a=raw[t][e]
  return raw[t][f][2]/a*c/o*100-100
 assert abs(calc(t)-.20-float(z['net']))<1e-7
 assert abs(calc(t)-.20-calc('XLP' if z['customer']=='WMT' else 'XLY')-float(z['excess']))<1e-7
for x in ev:
 a=[r for r in panel if (r['event'],r['customer'])==(x['date'],x['customer'])]
 assert len(a)==int(x['n']) and abs(st.mean(float(r['excess']) for r in a)-float(x['excess']))<1e-7
for kind in ['up','flat','down','omit']:
 b=[x for x in ev if x['change']==kind]
 a=[r for r in panel if any((r['event'],r['customer'])==(x['date'],x['customer']) for x in b)]
 print(kind,len(a),sum(float(x['net'])>0 for x in b),st.median(float(x['excess']) for x in b),sum(float(r['net'])>=5 for r in a),sum(float(r['net'])>=10 for r in a),max(float(r['net']) for r in a))
 if kind=='up':
  print('paired high-low',st.mean(float(x['high'])-float(x['low']) for x in b if x['high'] and x['low']))
  print('stress',st.mean(float(x['excess']) for x in b)-.30)
  print('neutral by supplier',[(t,round(st.mean(float(z['excess']) for z in panel if z['supplier']==t and any(x['change']=='flat' and x['date']==z['event'] and x['customer']==z['customer'] for x in ev)),2)) for t in list(sec)[3:]])
(p/'manifest.json').write_text(json.dumps({f.name:hashlib.sha256(f.read_bytes()).hexdigest() for f in p.glob('*.json') if f.name!='manifest.json'},sort_keys=True,indent=2))
