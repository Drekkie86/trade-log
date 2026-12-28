from sc01_core import *
seal=sys.argv[2]
assert sha(out('signals.csv'))==seal
a=pd.read_csv(out('signals.csv'),float_precision='round_trip')
fx=rates()
def link(r):
 t=r['name']
 i,j=idx[r['signal']],idx[r['last']]
 x,y=D[i+1],D[j-1]
 assert r['signal']<x<y<r['last']<=r['expiry']
 s=closes(t).get(x)
 z=closes(t).get(y)
 r.update(entry=x,exit=y,year=int(x[:4]),xe=fx[x],ye=fx[y],sx=s,sy=z)
 def reject(code):return dict(r,status=code)
 if s is None:return reject('missing_spot')
 if z is not None:
  r.update(extreme=int(abs(z-s)>=2*r['distance']),big=int(abs(z/s-1)>=.05),ret=z/s-1)
 if not r['kp']<s<r['kc']:return reject('otm')
 def legs(d):
  q=chain(t,d,r['expiry']) or {}
  return [q.get((c,r['k'+c.lower()])) for c in 'PC']
 ask=0
 live=True
 for c,q in zip('PC',legs(x)):
  code=market(q,s,'entry')
  if code!='ok':return reject('entry_'+code)
  ask+=100*q['ask']
  live=live and q['volume']>0 and q.get('last_trade',x)[:10]==x
  r[c+'ask']=q['ask']
  r[c+'bid0']=q['bid']
 r.update(premium=ask,active_entry=int(live))
 if ask>150.0000001 or not r['cap']:return reject('price_cap')
 cost=(ask+4)*1.0025/fx[x]
 sale=raw=stress=mid=active=0
 bad=zero=unc=0
 for c,q in zip('PC',legs(y)):
  code=market(q,z,'exit') if z is not None else 'spot'
  bid=q['bid']*100 if q and q['bid']>0 else 0
  itm=(c=='P' and z<r['kp'] or c=='C' and z>r['kc']) if z is not None else True
  r[c+'state']=code
  r[c+'bid']=bid/100
  raw+=max(bid-2,0)
  if code=='ok':
   sale+=max(0,bid-2)
   stress+=max(0,bid-4)
   mid+=50*(q['bid']+q['ask'])
   if q['volume']>0 and q.get('last_trade',y)[:10]==y:active+=max(0,bid-2)
  else:
   if code=='zero':zero+=1
   else:bad+=1
   unc+=int(itm)
 def conv(u):return u*.9975/fx[y]
 midcost=sum(r[c+'ask']+r[c+'bid0'] for c in 'PC')*50
 intrinsic=100*max(0,z-r['kc'],r['kp']-z) if z is not None else np.nan
 paid=(ask+8)*1.0025/fx[x]
 r.update(status='ready',debit=cost,proceeds=conv(sale),net=conv(sale)-cost,
  marked=conv(raw)-cost,active=conv(active)-cost,stress_debit=paid,stress=conv(stress)-paid,
  midpoint=mid/fx[y]-midcost/fx[x],intrinsic=intrinsic/fx[y],premiumEUR=ask/fx[x],
  bad=bad,zero=zero,unc=unc)
 return r
z=pd.DataFrame([link(r) for r in a[a.valid].sort_values(['friday','priority']).to_dict('records')])
write(z,'outcomes')
out('linkinputs.json').write_text(json.dumps(H,sort_keys=True))
print('input',sha(out('linkinputs.json')),len(H))
print(z.status.value_counts().to_dict(),z.extreme.isna().sum(),z.entry.nunique())
print(z[z.status=='ready'].groupby('C')[['net','bad','zero','unc','extreme']].sum())