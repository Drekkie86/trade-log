from christiania_of01_panel import *
def aggregate(x,S,col):
    if x is None:return None
    h=x[x.strike.between(.9*S,1.1*S)&x[col].ge(0)&np.isfinite(x[col])]
    if h.duplicated(['type','strike']).any() or h.type.nunique()!=2:return None
    return h
def opportunity(b,fri,snaps):
    h=D.searchsorted(fri-pd.Timedelta(days=16),side='right')-1
    t=D[h]
    row=dict(fund=b,friday=day(fri),signal=day(t),monthly=int(15<=fri.day<=21),priority=funds.index(b))
    def reject(s):return dict(row,reason=s)
    exp=next((x for x in [fri,fri+pd.Timedelta(days=1)]+([fri-pd.Timedelta(days=1)] if fri not in D else []) if (t,x) in snaps),None)
    if exp is None or t not in P[b].index:return reject('no_chain')
    row['expiration']=day(exp)
    chain=snaps[t,exp]
    S=P[b].at[t]
    z=aggregate(chain,S,'volume')
    if z is not None:
        row.update(put=z.loc[z.type=='put','volume'].sum(),call=z.loc[z.type=='call','volume'].sum())
        row['volume']=row['put']+row['call']
    z1,z2=[aggregate(snaps.get((D[h-i],exp)),S,'open_interest') for i in [1,2]]
    if z1 is not None and z2 is not None:
        match=z1[['type','contract_id','open_interest']].merge(z2[['type','contract_id','open_interest']],on=['type','contract_id'],validate='one_to_one')
        prev=match.open_interest_y.sum()
        if prev>0 and match.type.nunique()==2:
            row.update(growth=(float(match.open_interest_x.sum())-prev)/prev,oi1=day(D[h-1]),oi2=day(D[h-2]))
    if chain.duplicated(['type','strike']).any():return reject('dup')
    puts=set(chain[chain.type=='put'].strike)
    calls=set(chain[chain.type=='call'].strike)
    if not puts&calls:return reject('no_atm')
    K=nearest(puts&calls,S)
    if abs(K/S-1)>.02:return reject('atm_distance')
    atm={s:quote(chain,s,K) for s in ['call','put']}
    for side,q in atm.items():
        check=market(q,side,S,'signal')
        if check!='ok':return reject('atm_'+check)
    distance=sum((q.ask+q.bid)/2 for q in atm.values())
    row['atm']=K
    row['distance']=distance
    vols=[q.implied_volatility for q in atm.values()]
    if all(.03<=v<=3 for v in vols):row['iv']=np.mean(vols)
    row['scale']=distance/S/np.sqrt((exp-t).days/365)
    g=1.5*distance
    wings={}
    for s,a,sign in [('put',puts,-1),('call',calls,1)]:
        subset=[k for k in a if sign*(k-S)>0]
        if not subset:return reject('no_wing')
        k=nearest(subset,S+sign*g)
        if abs(abs(k-S)-g)>.25*g:return reject('wing_distance')
        q=quote(chain,s,k)
        check=market(q,s,S,'signal')
        if check!='ok':return reject('wing_'+check)
        if q.bid>atm[s].ask:return reject('monotonicity')
        wings[s]=q
    cost=sum(q.ask for q in wings.values())*100
    spread=sum(q.ask-q.bid for q in wings.values())*100/cost
    k1,k2=wings['put'].strike,wings['call'].strike
    return dict(row,reason='valid',kp=k1,kc=k2,ask=cost,spread=spread,cap=int(cost<=150+1e-8))
rows=[]
for b in funds:
    for y in range(2011 if b=='QQQ' else 2008,2026):
        snaps=terms(b,y)
        for t in pd.date_range(f'{y}-01-01',f'{y}-12-31',freq='W-FRI'):
            rows.append(opportunity(b,t,snaps))
    print(b,len(rows))
a=pd.DataFrame(rows)
assert not a.duplicated(['fund','friday']).any()
def ranks(values):
    hist=[]
    ranks=[]
    for v in values:
        r=np.nan
        if np.isfinite(v):
            if len(hist)>=12:
                x=np.array(hist[-52:])
                r=((x<v).sum()+.5*(x==v).sum())/len(x)
            hist.append(v)
        ranks.append(r)
    return ranks
for col in ['volume','put','call','growth','iv','scale']:
    a[col+'R']=a.groupby(['fund','monthly'])[col].transform(ranks)
a['complete']=a[['volumeR','putR','callR','growthR','ivR','scaleR']].notna().all(axis=1)&(a.reason=='valid')
a['A']=a.volumeR>=.75
a['B']=(a.growth>0)&(a.growthR>=.75)
a['C']=(a.callR>=.75)&(a.putR>=.75)
a['D']=(a.volumeR>=.5)&(a.volumeR-a.ivR>=.40-1e-12)
a['S']=(a.volumeR>=.5)&(a.volumeR-a.scaleR>=.40-1e-12)
a['J']=a[list('ABCD')].sum(axis=1)>=3
for k in 'ABCDSJ':a[k]=a[k].astype(int).where(a.complete,-1)
picks=a[a.complete&(a.cap==1)].sort_values(['friday','spread','priority']).drop_duplicates('friday')
a['top']=a.index.isin(picks.index).astype(int)
assert sha(src('sealed.csv'))=='98ef18d3cd6cae47bbd9c78a88517be9f720da7a0dec9289cf2f6123bf43d6ac'
xm=pd.read_csv(src('sealed.csv'))
a['month']=a.friday.str[:7]
sub=a[a.monthly==1].merge(xm,on=['fund','month','signal'],suffixes=('','_old'),validate='one_to_one')
print('same valid',len(sub),sum((sub.reason=='valid')!=(sub.reason_old=='valid')))
assert len(sub)==len(xm)
legacy=set(zip(sub.fund[(sub.top_old==1)&(sub.flag==1)],sub.signal[(sub.top_old==1)&(sub.flag==1)]))
a['xm']=[int((b,d) in legacy) for b,d in zip(a.fund,a.signal)]
assert a.xm.sum()==29
print('valid, missing ranks',a.reason.value_counts().to_dict(),a.loc[a.reason=='valid',['volumeR','growthR','ivR','scaleR']].isna().sum().to_dict())
print(a.groupby('fund').complete.sum(),len(picks))
write(a,'signals.csv')
write(a[['fund','friday','signal','monthly','reason','complete','A','B','C','D','J','S','top','xm']],'sealed.csv')
