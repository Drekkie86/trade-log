from sc01_core import *
import gzip,base64
stocks=N.copy()
funds="DIA GLD HYG IWM QQQ SLV SMH SPY TLT XLE XLF XLI XLK XLP XLV XLY".split()
N.extend(funds)
assert len(N)==48
src=(BASE/'sc01_signal.py').read_text()
exec(src[src.index('def record'):src.index('allrows=[]')])
stamp='2025-03-27'
f='2025-04-11'
cf=pd.read_csv(out('flags.csv'))
assert sha(out('flags.csv'))=='e27d2b5ff9c66258cb3c19fc902ce7b8aaf8c3e50ae22af28e3fe885b1e2206b'
cf=cf[(cf.signal=='2025-03-26')&(cf.friday==f)].set_index('name')
assert len(cf)==32
def save(p,a):
 file=BASE/('so01_'+p+'.csv')
 a.to_csv(file,index=False,lineterminator='\n',float_format='%.10g')
 buf=base64.b64encode(gzip.compress(file.read_bytes(),mtime=0))
 file.with_suffix('.txt').write_bytes(buf)
 print(p,len(a),sha(file),len(buf))
rows=[]; pairs=[]
for t in sorted(N):
 s=closes(t)[stamp]
 q=data(ROOT/'option_eod'/t/(stamp+'.json'))
 counts=Counter((v['right'][0],v['strike'],v['expiration']) for v in q)
 for v in q:
  k,c,e=v['strike'],v['right'][0],v['expiration']
  if not '2025-04-05'<=e<='2025-04-27' or not .9*s<=k<=1.1*s or (c=='C' and k<=s) or (c=='P' and k>=s):continue
  if counts[c,k,e]!=1 or v['symbol']!=t or v['created'][:10]!=stamp or any(stamp<=x<=e for x in SPL.get(t,{})):continue
  if market(v,s,'signal')!='ok' or not .1<=v['ask']<=1.5:continue
  rows.append([t,c,e,k,(v['ask']-v['bid'])/v['ask']])
 a=record(t,f,idx[stamp])
 pairs.append(dict(name=t,stock=int(t in stocks),C=int(cf.loc[t,'C']) if t in stocks and cf.loc[t,'valid'] else -1,**{k:a.get(k) for k in ['reason','spot','kp','kc','cap','spread']}))
save('priors',pd.DataFrame(rows,columns=['name','cp','expiry','strike','spread']))
save('pairs',pd.DataFrame(pairs))
print('inputs',len(H),hashlib.sha256(json.dumps(H,sort_keys=True).encode()).hexdigest())