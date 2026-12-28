from christiania_of01_panel import *
assert sha(dst("signals.csv"))=="60533729a0aa8805d8ab2adc32dca44763a4e4bd9e968d8cb12dc372f38135e6"
a=pd.read_csv(dst('signals.csv'))
a=a[a.complete].copy()
with ZipFile(file('fx.zip')) as z:
    forex=pd.read_csv(z.open('eurofxref-hist.csv'),parse_dates=['Date']).set_index('Date').USD.sort_index()
fx=forex.reindex(D,method='ffill')
assert fx.loc['2008':'2025'].between(.7,1.8).all()
def times(r):
    s=D.get_loc(pd.Timestamp(r.signal))
    j=D.searchsorted(pd.Timestamp(r.expiration),side='right')-1
    assert s+1<j-1 and j-1-s<=13
    return D[s+1],D[j-1],D[j]
def measure(r,lookup):
    b=r.fund
    p=P[b]
    x,y,z=times(r)
    assert x in p.index and y in p.index and z in p.index
    sp=p.at[x]
    end=p.at[y]
    ret=end/sp-1
    amount=abs(end-sp)
    row=dict(**r._asdict(),entry=day(x),exit=day(y),last=day(z),year=x.year,
        ret=ret,extreme=int(amount>=2*r.distance),direction=int(np.sign(ret)),
        expiry_pay=100*max(0,r.kp-p.at[z],p.at[z]-r.kc),move=amount/r.distance)
    def snap(t,s,k):
        group=lookup.get((t,pd.Timestamp(r.expiration)))
        return quote(group,s,k) if group is not None else None
    if not r.kp<sp<r.kc:return dict(row,status='itm_entry')
    asks=[]
    for s,k in [('put',r.kp),('call',r.kc)]:
        v=snap(x,s,k)
        ok=market(v,s,sp,'entry')
        if ok!='ok':return dict(row,status='entry_'+ok)
        asks.append(v.ask)
    ask=sum(asks)*100
    receipt=mark=stress=0.
    failures=unbid=baditm=0
    for s,k in [('put',r.kp),('call',r.kc)]:
        v=snap(y,s,k)
        state=market(v,s,end,'exit')
        row[s+'_exit']=state
        itm=end<k if s=='put' else end>k
        bid=(v.bid if v is not None and np.isfinite(v.bid) and v.bid>0 else 0)*100
        payout=max(0,bid-2)
        mark+=payout
        if state=='ok':
            receipt+=payout
            stress+=max(0,bid-4)
        elif state=='no_bid':
            unbid+=1
        else:failures+=1
        if state!='ok' and itm:baditm+=1
    def debit(v):return (v+4)*1.0025/fx.at[x]
    def sale(v,t=y):return v*.9975/fx.at[t]
    cost=debit(ask)
    return dict(row,status='ready' if ask<=150+1e-8 else 'above_cap',premium=ask,debit=cost,
        receipt=sale(receipt),net=sale(receipt)-cost,marked=sale(mark)-cost,
        stress_debit=debit(ask+4),stressed=sale(stress)-debit(ask+4),
        expiry_net=sale(max(row['expiry_pay']-2,0),z)-cost,
        bad=failures,zero_bid=unbid,bad_itm=baditm,win=int(sale(receipt)>cost))

events=[]
for (b,yr),g in a.groupby(['fund',a.friday.str[:4].astype(int)]):
    lookup=terms(b,yr)
    for r in g.itertuples(index=False):events.append(measure(r,lookup))
z=pd.DataFrame(events).sort_values(['friday','priority']).reset_index(drop=True)
assert len(z)==len(a)
z['big']=(z.ret.abs()>=.05).astype(int)
write(z,'outcomes.csv')
write(z[['fund','friday','signal','entry','exit','A','B','C','D','J','S','top','xm','cap','status','big','extreme','put_exit','call_exit']],'audit.csv')
assert sha(src('opportunities.csv'))=='7b3670073c44a987d98fe2347de48ee6da2d4c1eb0073b413fd6c482453e9a7e'
prior=pd.read_csv(src('opportunities.csv'))
j=z[z.monthly==1].merge(prior,on=['fund','signal'],suffixes=('','_orig'),validate='one_to_one')
print('same monthly',len(j),len(z[z.monthly==1]))
assert len(j)==len(z[z.monthly==1])
for k in ['kp','kc','distance','ask','ret','net','premium','extreme','debit','receipt']:
    assert np.allclose(j[k],j[k+'_orig'],atol=1e-6,equal_nan=True),k
assert (j.status==j.status_orig).all()
print('dates',z.friday.nunique(),z.signal.min(),z.signal.max(),z.status.value_counts().to_dict())
print('missing or imprecise',z.put_exit.value_counts().to_dict(),z.call_exit.value_counts().to_dict())
