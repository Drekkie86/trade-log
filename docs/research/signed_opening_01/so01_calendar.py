from sc01_core import *
import gzip,base64
spot=closes('SPY')
m=520/spot['2025-03-27']
fx=rates()
def px(d):return data(ROOT/'option_eod'/'SPY'/(d+'.json'))
def quote(d,k,e):
 vs=[a for a in px(d) if a['expiration']==e and a['right'][0]=='P' and a['strike']==k]
 if len(vs)==1 and vs[0]['symbol']=='SPY' and vs[0]['created'][:10]==d:return vs[0]
def check(i):
 y,x,z=D[i-1],D[i],D[i+5]
 r={'entry':x,'exit':z}
 arr=[a for a in px(y) if day(x,8)<=a['expiration']<=day(x,30) and a['right'][0]=='P']
 if not arr:return dict(r,status='expiry')
 e=min({a['expiration'] for a in arr},key=lambda p:(abs((date.fromisoformat(p)-date.fromisoformat(x)).days-20),p))
 dte=(date.fromisoformat(e)-date.fromisoformat(x)).days
 ks=Counter(a['strike'] for a in arr if a['expiration']==e)
 possible=[a for a in arr if a['expiration']==e and a['symbol']=='SPY' and a['created'][:10]==y and ks[a['strike']]==1 and .9*spot[y]<=a['strike']<spot[y] and .1<=a['ask']<=1.5 and market(a,spot[y],'signal')=='ok']
 if not possible:return dict(r,status='prior')
 v=min(possible,key=lambda a:(abs(a['strike']/spot[y]-m),a['strike']))
 k=v['strike']
 err=abs(k/spot[y]-m)
 r.update(err=err,dte=dte)
 if err>.005 or not 17<=dte<=23:return dict(r,status='mismatch')
 q=quote(x,k,e)
 if k>=spot[x] or market(q,spot[x],'entry')!='ok':return dict(r,status='entry')
 b=quote(z,k,e);st=market(b,spot[z],'exit')
 cost=(q['ask']*100+2)*1.0025/fx[x]
 sale=max(b['bid']*100-2,0)*.9975/fx[z] if st=='ok' else 0
 if x=='2025-03-28':assert k==520 and e=='2025-04-17' and abs(sale-cost-1993.24)<.01
 return dict(r,status='ok',capped=int(q['ask']<=1.50),cost=cost,net=sale-cost,unverified=int(st not in ('ok','zero')),unc=int(st!='ok' and k>spot[z]))
p=pd.DataFrame([check(i) for i in range(1,len(D)-5) if date.fromisoformat(D[i]).weekday()==4])
file=BASE/'so01_calendar.csv'
p.to_csv(file,index=False,float_format='%.8f',lineterminator='\n')
buf=base64.b64encode(gzip.compress(file.read_bytes(),mtime=0))
file.with_suffix('.txt').write_bytes(buf)
print('calendar',len(p),sha(file),len(buf))
print('inputs',len(H),hashlib.sha256(json.dumps(H,sort_keys=True).encode()).hexdigest())