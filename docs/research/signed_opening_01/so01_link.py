from sc01_core import *
import gzip,base64
assert sha(BASE/'so01_priors.csv')=='ae609d89795e210a90470694c56c287edc9d5227f21c277998a2fffc6115b292'
assert sha(BASE/'so01_pairs.csv')=='3a5fb2039f7ef0a80f53f4b4070f76e51d6b87ecb7376ab2338da7bda4293acc'
p=pd.read_csv(BASE/'so01_priors.csv')
q=pd.read_csv(BASE/'so01_pairs.csv')
fx=rates()
@lru_cache(None)
def option(t,d):
 a=data(ROOT/'option_eod'/t/(d+'.json'))
 x={}
 for v in a:
  k=(v['right'][0],v['expiration'],v['strike'])
  if k in x or v['symbol']!=t or v['created'][:10]!=d:x[k]=None
  else:x[k]=v
 return x
def get(r,legs,expiry,entry,exit):
 t=r['name']
 start=closes(t).get(entry);end=closes(t).get(exit)
 if not start or not end:return {'status':'spot'}
 premium=cost=sale=stress_sale=mark=bad=unc=0
 live=liveout=True
 for c,k in legs:
  if (k-start)*(1 if c=='C' else -1)<=0:return {'status':'ITM'}
  a=option(t,entry).get((c,expiry,k))
  state=market(a,start,'entry')
  if state!='ok':return {'status':'entry_'+state}
  premium+=100*a['ask']
  live=live and a['volume']>0 and a.get('last_trade',entry)[:10]==entry
  b=option(t,exit).get((c,expiry,k))
  st=market(b,end,'exit')
  if st=='ok':
   sale+=max(0,b['bid']*100-2)
   stress_sale+=max(0,b['bid']*100-4)
   liveout=liveout and b['volume']>0 and b.get('last_trade',exit)[:10]==exit
  elif st!='zero':
   bad+=1
   liveout=False
   unc+=int((end-k)*(1 if c=='C' else -1)>0)
  if b and b['bid']>0:mark+=max(0,100*b['bid']-2)
 cash=(premium+2*len(legs))*1.0025/fx[entry]
 return dict(status='ready' if premium<=150.00001 else 'cap',prem=premium,cost=cash,received=sale*.9975/fx[exit],net=sale*.9975/fx[exit]-cash,stress=stress_sale*.9975/fx[exit]-cash-2*len(legs)*1.0025/fx[entry],live=int(live and liveout),bad=bad,unc=unc,marked=mark*.9975/fx[exit]-cash)
cache=[]
for j,r in p.iterrows():
 v=get(r,[(r.cp,r.strike)],r.expiry,'2025-03-28','2025-04-04')
 cache.append(dict(i=j,**{k:v.get(k) for k in ('status','net','bad','unc','live')}))
for key,tbl in [('panel',pd.DataFrame(cache))]:
 file=BASE/('so01_'+key+'.csv')
 tbl.to_csv(file,index=False,float_format='%.8f',lineterminator='\n')
 buf=base64.b64encode(gzip.compress(file.read_bytes(),mtime=0))
 file.with_suffix('.txt').write_bytes(buf)
 print(key,len(tbl),sha(file),len(buf))
sel=BASE/'so01_selected.csv'
assert sha(sel)=='c7770190f896631ecc4d369a68245b52de02c096aee258c86157207f81fecb35'
ans=[]
for _,r in pd.read_csv(sel).iterrows():
 pair=r.cp=='pair'
 legs=[('P',r.kp),('C',r.kc)] if pair else [(r.cp,r.strike)]
 for entry in ['2025-03-28','2025-03-31']:
  if entry=='2025-03-28' and r.arm=='overnight':continue
  for exit in ['2025-03-31','2025-04-04','2025-04-10']:
   if exit<=entry or r.expiry<=exit or (pair and exit!='2025-04-10'):continue
   v=get(r,legs,r.expiry,entry,exit)
   ans.append(dict(arm=r.arm,entry=entry,exit=exit,**v))
file=BASE/'so01_paths.csv'
pd.DataFrame(ans).to_csv(file,index=False,float_format='%.9f',lineterminator='\n')
buf=base64.b64encode(gzip.compress(file.read_bytes(),mtime=0))
file.with_suffix('.txt').write_bytes(buf)
print('paths',len(ans),sha(file),len(buf))
print('FX',[(d,fx[d]) for d in ['2025-03-28','2025-03-31','2025-04-04','2025-04-10']])
print('inputs',len(H),hashlib.sha256(json.dumps(H,sort_keys=True).encode()).hexdigest())