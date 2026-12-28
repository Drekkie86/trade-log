from sc01_core import *
def record(t,f,i):
 d=D[i]
 s=closes(t).get(d)
 r=dict(name=t,friday=f,signal=d,monthly=int(15<=int(f[-2:])<=21),priority=N.index(t),spot=s)
 def reject(reason):return dict(r,reason=reason)
 if not s:return reject('spot')
 q=None
 for e in [f,day(f,1)]+([day(f,-1)] if f not in idx else []):
  q=chain(t,d,e)
  if q is None:return reject('bad_chain')
  if q:break
 if not q:return reject('no_chain')
 j=bisect_right(D,e)-1
 r.update(expiry=e,last=D[j])
 if j-i<7 or day(D[j],4)<f:return reject('calendar')
 if any(d<=x<=e for x in SPL.get(t,{})):return reject('action')
 band=[v for (k,a),v in q.items() if .9*s<=a<=1.1*s and 0<=v['volume']<math.inf]
 if len({v['right'][0] for v in band})!=2:return reject('band')
 for side in ['P','C']:r['vol'+side]=sum(v['volume'] for v in band if v['right'][0]==side)
 trades=sum(v['count'] for v in band)
 if trades>0:r['size']=(r['volP']+r['volC'])/trades
 pp={k for w,k in q if w=='P'}
 cc={k for w,k in q if w=='C'}
 if not pp&cc:return reject('no_atm')
 near=lambda ks,x:min(ks,key=lambda z:(abs(z-x),z))
 k=near(pp&cc,s)
 if abs(k/s-1)>.02:return reject('atm_far')
 atm=[q[w,k] for w in 'PC']
 for v in atm:
  state=market(v,s,'signal')
  if state!='ok':return reject('atm_'+state)
 m=sum((v['ask']+v['bid'])/2 for v in atm)
 r.update(atm=k,distance=m)
 v60=hist(t,i,60)
 if v60:
  r['expected']=st.stdev(v60)*math.sqrt(2*(j-i)/math.pi)
  r['cheap']=int(m/s<=r['expected'])
 v5=hist(t,i,5)
 if v5:r['shock']=int(abs(math.exp(sum(v5))-1)>=.05)
 pair=[]
 for side,ks,sig in [('P',pp,-1),('C',cc,1)]:
  subset=[x for x in ks if (x-s)*sig>0]
  if not subset:return reject('no_wing')
  a=near(subset,s+sig*1.5*m)
  if abs(abs(a-s)-1.5*m)>.375*m:return reject('wing_far')
  v=q[side,a]
  state=market(v,s,'signal')
  if state!='ok':return reject('wing_'+state)
  if v['bid']>q[side,k]['ask']:return reject('mono')
  pair.append(v)
 ask=sum(v['ask'] for v in pair)
 width=sum(v['ask']-v['bid'] for v in pair)
 return dict(r,reason='valid',kp=pair[0]['strike'],kc=pair[1]['strike'],cap=int(100*ask<=150.0000001),ask=100*ask,spread=width/ask)
allrows=[]
for t in N:
 seen=defaultdict(list)
 for f,i in targets():
  r=record(t,f,i)
  for col in ['volP','volC','size']:
   if col not in r:continue
   v=r[col]
   h=seen[r['monthly'],col]
   if len(h)>=12:r[col+'R']=sum((x<v)+.5*(x==v) for x in h[-52:])/min(len(h),52)
   h.append(v)
  allrows.append(r)
a=pd.DataFrame(allrows)
a['valid']=a.reason.eq('valid')&a.volPR.notna()&a.volCR.notna()
a['C']=((a.volPR>=.75)&(a.volCR>=.75)).astype(int)
a['large']=(a.get('sizeR',pd.Series(np.nan,index=a.index))>=.75).astype(int).where(a.get('sizeR',pd.Series(np.nan,index=a.index)).notna())
a['both']=a.C.eq(1)&a.cheap.eq(1)
b=a[a.valid&a.cap.eq(1)].sort_values(['friday','spread','priority'])
for key,frame in [('top',b),('first',b[b.C==1]),('costfirst',b[b.both])]:
 a[key]=a.index.isin(frame.drop_duplicates('friday').index).astype(int)
assert not a.duplicated(['name','friday']).any()
print(a.reason.value_counts(),a.valid.sum(),a[a.valid].C.sum(),a[['top','first','costfirst']].sum())
write(a,'signals')
write(a[['name','friday','signal','valid','C','large','cheap','top','first','costfirst']],'flags')
out('sources.json').write_text(json.dumps(H,sort_keys=True))
print('signal inputs',len(H),sha(out('sources.json')))