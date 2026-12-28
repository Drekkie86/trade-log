"""OV01. Run on a private working copy. Set PYTHONPATH to the pinned SC01 folder."""
from sc01_core import *
import gzip,base64
from pathlib import Path
src='pub' if PUBLIC else 'cache'
def save(frame,key):
 file=BASE/('ov01_'+src+'_'+key+'.csv')
 frame.to_csv(file,index=False,float_format='%.10g',lineterminator='\n')
 enc=base64.b64encode(gzip.compress(file.read_bytes(),mtime=0))
 file.with_suffix('.txt').write_bytes(enc)
 print(file.name,len(frame),sha(file),len(enc),flush=True)
cal=BASE/('calendar.csv' if PUBLIC else 'so01_calendar.csv')
assert sha(cal)=='526108525e10694042d4bb293c874ad69695fbb7145703f223664b029fb59750'
days=pd.read_csv(cal,usecols=['entry','exit','status'])
assert len(days)==171 and sum(days.status=='ok')==152
if PUBLIC:
 import pyarrow.parquet as pq
 D[:]=pd.to_datetime((BASE/'days.txt').read_text().split(),format='%Y%m%d').strftime('%Y-%m-%d').tolist()
 idx={d:i for i,d in enumerate(D)}
 tbl=pd.read_parquet(BASE/'underlying_prices.parquet',columns=['date','close'])
 assert tbl.date.is_unique
 spots={'SPY':dict(zip(tbl.date,tbl.close))}
 names=['SPY']
 enddate='2025-12-12'
 tables={}
 for yr in [2023,2024,2025]:
  path=BASE/f'options_{yr}.parquet'
  H[path.name]=sha(path)
  q=pq.read_table(path,columns=['date','symbol','expiration','strike','type','bid','ask','bid_size','ask_size','volume','contract_id'],filters=[('type','=','put'),('date','>=',D[0])]).to_pandas()
  assert (q.symbol=='SPY').all()
  q=q[q.contract_id.str.startswith('SPY2')].copy()
  q=q[(pd.to_datetime(q.expiration)-pd.to_datetime(q.date)).dt.days.between(0,32)]
  q=q.rename(columns={'date':'created','type':'right'});q['right']='P'
  for d,t in q.groupby('created',sort=False):tables[d]=t
  del q
else:
 names=sorted(N+" DIA GLD HYG IWM QQQ SLV SMH SPY TLT XLE XLF XLI XLK XLP XLV XLY".split())
 assert len(names)==48
 enddate=D[-1]
 spots={n:closes(n) for n in names}
fx=rates()
assert len(D)==856
def load(t,d):
 if PUBLIC:return tables[d].to_dict('records') if d in tables else []
 p=ROOT/'option_eod'/t/(d+'.json')
 return data(p) if p.is_file() else []
def encode(v):
 return (v['right'][0],v['expiration'],v['strike'])
def clean(v,t,d):
 return v['symbol']==t and v['created'][:10]==d
def chainmap(t,d,keys=None):
 a={}
 for v in load(t,d):
  key=encode(v)
  if keys is not None and key not in keys:continue
  a[key]=v if key not in a and clean(v,t,d) else None
 return a
def sortkey(r,field):
 return (-r[field],r['spread'],r['name'],r['expiry'],r['cp'],r['strike'])
def makepicks():
 ans=[];report=[]
 for num,(f,end,status) in enumerate(days.itertuples(index=False,name=None)):
  i=idx[f];prior=D[i-1]
  assert end==D[i+5] and prior<f<D[i+1]<end
  if end>enddate:continue
  pool=[];miss=[];an=None;total=None
  for t in names:
   s=spots[t].get(prior)
   aa=chainmap(t,prior)
   if not s or not aa:
    miss.append(t);continue
   lo,hi=day(f,8),day(f,30)
   if t=='SPY':
    exp={e for c,e,k in aa if c=='P' and lo<=e<=hi}
    ex=min(exp,key=lambda e:(abs((date.fromisoformat(e)-date.fromisoformat(f)).days-20),e)) if exp else None
   ok=[]
   for (c,e,k),v in aa.items():
    if not v or not lo<=e<=hi or not .9*s<=k<=1.1*s or (c=='C' and k<=s) or (c=='P' and k>=s):continue
    if any(prior<=x<=e for x in SPL.get(t,{})) or not .10<=v['ask']<=1.50 or market(v,s,'signal')!='ok':continue
    ok.append(dict(name=t,cp=c,expiry=e,strike=k,ask0=v['ask'],spread=(v['ask']-v['bid'])/v['ask'],v0=v['volume'],v1=0))
   if t=='SPY':
    group=[r for r in ok if r['cp']=='P' and r['expiry']==ex]
    if group:
     m=520/spots[t]['2025-03-27']
     candidate=min(group,key=lambda r:(abs(r['strike']/s-m),r['strike']))
     if abs(candidate['strike']/s-m)<=.005 and day(f,17)<=ex<=day(f,23):
      an=candidate.copy()
      an['rank']=1+sum(x['v0']>an['v0'] for x in group)
      an['n']=len(group)
   if not ok:continue
   mkt=chainmap(t,f,set((r['cp'],r['expiry'],r['strike']) for r in ok))
   if not mkt:miss.append(t)
   for r in ok:
    v=mkt.get((r['cp'],r['expiry'],r['strike']))
    if v:r['v1']=v['volume']
   pool.extend(ok)
  base=dict(f=f,prior=prior,end=end,ok=int(status=='ok'),miss=len(miss))
  ranks=sorted([x for x in pool if x['v1']>0],key=lambda r:sortkey(r,'v1'))
  checks=dict(**base,eligible=len(pool),traded=len(ranks),missing=' '.join(miss))
  if f=='2025-03-28':
   for j,r in enumerate(ranks):
    if (r['name'],r['cp'],r['strike'],r['expiry'])==('SPY','P',520,'2025-04-17'):checks['spy_rank']=j+1
   print('Anchor',checks,flush=True)
  report.append(checks)
  lead=ranks[0] if ranks else None
  control=None
  if lead:
   peers=[x for x in ranks[1:] if (x['name'],x['expiry'],x['cp'])==(lead['name'],lead['expiry'],lead['cp'])]
   if peers:control=min(peers,key=lambda r:(abs(r['ask0']-lead['ask0']),abs(r['strike']-lead['strike']),r['strike']))
  early=min(pool,key=lambda r:sortkey(r,'v0')) if pool else None
  picks={'top':lead,'control':control,'early':early,'analog':an}
  if not PUBLIC:picks['spy']=next((x for x in ranks if x['name']=='SPY' and x['cp']=='P'),None)
  for arm,r in picks.items():
   ans.append(dict(**base,arm=arm,entry=f if arm in ('early','analog') else D[i+1],**(r or {})))
  if num%25==0:print('Screened',num+1,flush=True)
 save(pd.DataFrame(ans),'picks')
 save(pd.DataFrame(report),'coverage')
 if not PUBLIC:
  volumes=[]
  for d in D:
   a=chainmap('SPY',d)
   volumes.append(dict(d=d,puts=sum(v['volume'] for (c,e,k),v in a.items() if c=='P' and v) if a else None))
  save(pd.DataFrame(volumes),'puts')
def quote(t,d,k):
 return chainmap(t,d,{k}).get(k)
def activity(a,d):
 if not a or a['volume']<=0:return False
 return PUBLIC or (a.get('last_trade') or '')[:10]==d
def outcome(r):
 if pd.isna(r['name']):return dict(state='none')
 t,c,e,k=r['name'],r['cp'],r['expiry'],r['strike']
 d,z=r['entry'],r['end']
 assert r['prior']<d<z
 if r['arm'] not in ('early','analog'):assert r['f']<d
 if e<=z:return dict(state='expiry')
 s=spots[t].get(d)
 if not s:return dict(state='no_spot')
 if (k-s)*(1 if c=='C' else -1)<=0:return dict(state='itm')
 key=c,e,k
 a=quote(t,d,key)
 st=market(a,s,'entry')
 if st!='ok':return dict(state='entry_'+st)
 b=quote(t,z,key)
 spot=spots[t].get(z)
 state=market(b,spot,'exit') if spot else 'no_spot'
 exitbid=100*b['bid'] if state=='ok' else 0
 ask=100*a['ask']
 cost=(ask+2)*1.0025/fx[d]
 sale=max(exitbid-2,0)*.9975/fx[z]
 fav=((spot/s-1)*(1 if c=='C' else -1)) if spot else None
 return dict(state='ready' if ask<=150.00001 else 'cap',cost=cost,net=sale-cost,extra=2*1.0025/fx[d],
 stress_sale=max(exitbid-4,0)*.9975/fx[z],gross=exitbid-ask,active=int(activity(a,d) and activity(b,z)),
 exit_state=state,unresolved=int(state not in ('ok','zero')),unc=int(state!='ok' and (not spot or (k-spot)*(1 if c=='P' else -1)>0)),move=fav)
if __name__=='__main__':
 if 'link' not in sys.argv:makepicks()
 else:
  file=BASE/('ov01_'+src+'_picks.csv')
  assert sha(file)==sys.argv[-1]
  p=pd.read_csv(file,float_precision='round_trip')
  results=pd.DataFrame([outcome(r) for r in p.to_dict('records')])
  save(pd.concat([p,results],axis=1),'linked')
 print('Inputs',len(H),hashlib.sha256(json.dumps(H,sort_keys=True).encode()).hexdigest())
