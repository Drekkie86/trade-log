from christiania_of01_panel import *
from bisect import bisect_left,bisect_right
start=float(sys.argv[2])
def read(k):return pd.read_csv(dst(k+'.csv'),float_precision='round_trip')
a=read('signals')
z=read('outcomes')
ok=z[(z.cap==1)&(z.status=='ready')]
logs=read('ledger')
summ=read('summary')
assert len(ok)==1072 and len(z)==1886
for _,g in a.groupby(['fund','monthly']):
    assert g.signal.is_monotonic_increasing
    for col in ['volume','put','call','growth','iv','scale']:
        vals=[]
        for v,r in zip(g[col],g[col+'R']):
            if len(vals)<12 or pd.isna(v):assert pd.isna(r)
            else:
                h=sorted(vals[-52:])
                assert abs(r-(bisect_right(h,v)+bisect_left(h,v))/(2*len(h)))<1e-10
            if pd.notna(v):vals.append(v)
for t in z.itertuples():
    i=D.get_loc(pd.Timestamp(t.signal))
    assert [day(D[i+j]) for j in [-2,-1,1]]==[t.oi2,t.oi1,t.entry]
    assert t.signal<t.entry<t.exit<t.last<=t.expiration
    assert t.J==int(t.A+t.B+t.C+t.D>=3)
for _,g in a[a.complete&(a.cap==1)].groupby('friday'):
    assert g.top.sum()==1
    assert min(zip(g.spread,g.priority))==next(zip(g.spread[g.top==1],g.priority[g.top==1]))
print('verified ranks, lags and selections')
with ZipFile(file('fx.zip')) as f:
    fx=pd.read_csv(f.open('eurofxref-hist.csv')).set_index('Date').USD.dropna().sort_index()
def rate(t):return fx.loc[:t].iloc[-1]
# Use original yearly data independently of the DTE extracts.
asks={};bids={}
u=pd.concat([ok.assign(dt=ok[k],mode1=k) for k in ['entry','exit']])
for (b,yr),g in u.groupby(['fund',u.dt.str[:4]]):
    cols=['date','type','strike','expiration','bid','ask','bid_size','ask_size','contract_id']
    v=pd.read_parquet(dst(b+yr+'.parquet'),columns=cols)
    v=v[v.date.astype(str).isin(g.dt.unique())]
    v=v[v.expiration.astype(str).isin(g.expiration.unique())&v.contract_id.str[:-15].str.strip().eq(b)]
    quotes={(str(t.date)[:10],str(t.expiration)[:10],t.type,t.strike):t for t in v.itertuples()}
    for t in g.itertuples():
        cost=0
        for side,k in [('put',t.kp),('call',t.kc)]:
            q=quotes.get((t.dt,t.expiration,side,k))
            if t.mode1=='entry':
                assert q.ask>=q.bid>0 and q.ask_size>0 and q.bid_size>0
                cost+=q.ask*100+2
            elif getattr(t,side+'_exit')=='ok':
                assert q.ask>=q.bid>0 and q.bid_size>0 and q.ask_size>0
                cost+=max(q.bid*100-2,0)
            if t.top and t.J and t.net>800:
                print('check',b,t.dt,side,k,q.bid,q.ask,q.bid_size,q.ask_size,P[b].loc[t.dt],rate(t.dt))
        if t.mode1=='entry':
            assert cost<=154.000001 and abs(cost*1.0025/rate(t.dt)-t.debit)<1e-6
        else:assert abs(cost*.9975/rate(t.dt)-t.receipt)<1e-6
print('verified raw entry asks and credited exit bids',len(ok))
for st in summ.itertuples():
    h=logs[logs.arm==st.arm]
    code=st.arm[-1]
    pool=z[z[st.arm[:-1]]==1]
    if code!='0':pool=pool[pool[code]==1]
    assert len(h)==len(pool)
    assert h.friday.tolist()==pool.friday.tolist()
    for stress in [False,True]:
        bal=start
        peak=start
        dd=0
        end=''
        counted=0
        for t in pool.itertuples():
            if t.status!='ready' or end>=t.entry:continue
            cost=t.stress_debit if stress else t.debit
            if cost>bal:
                if t.entry=='2020-02-13' and st.arm in ['top0','topA','topC','topD','topJ']:print('miss',st.arm,stress,bal,cost)
                continue
            if t.entry=='2020-02-13' and st.arm in ['topC','topJ']:print('funding',st.arm,stress,bal,cost)
            bal+=t.stressed if stress else t.receipt-cost
            end=t.exit
            peak=max(peak,bal)
            dd=max(dd,1-bal/peak)
            counted+=1
        assert abs(bal-(st.stress if stress else st.balance))<1e-5
        if not stress:assert counted==st.trades and abs(dd-st.dd)<1e-6
        if stress and st.arm in ['topC','topJ']:print('stress',st.arm,counted,bal)
print('verified all account paths',len(summ))
for code in 'ACJD':
    h=ok[ok[code]==1]
    print('post hoc',code,'mean less best, except 2020, less Feb 13 SPY, positive years',h.drop(h.net.idxmax()).net.mean(),h[h.year!=2020].net.mean(),h[~((h.entry=='2020-02-13')&(h.fund=='SPY'))].net.mean(),sum(h.groupby('year').net.sum()>0))
    k=logs[(logs.status=='ready')&(logs.arm=='top'+code)]
    print('years',k.groupby('year').net.sum().round(1).to_dict())
print(z[(z.fund=='SPY')&(z.entry=='2020-02-13')][['fund','signal','A','B','C','D','volumeR','callR','putR','ivR','growthR','scaleR','distance','move','ret','net']].to_string(index=False))
print(ok[ok.top==1].groupby('C').net.agg(['size','sum','mean']))
print('verified ledger',sha(dst('ledger.csv')))
for code in ['C','J']:
    h=ok[ok[code]==1]
    ctl=ok[ok[code]==0]
    print('positive year count',code,h.year.nunique(),h[h.extreme==1].friday.nunique(),h.extreme.sum(),h.win.sum())
    print('priced extremes within cap & tradeable',code,h.extreme.mean(),ctl.extreme.mean())
    k=logs[(logs.status=='ready')&(logs.arm=='top'+code)]
    print('realized extremes',code,k.extreme.sum(),k[k.extreme==1].entry.tolist(), 'realized costly bid flags',k.zero_bid.sum())
    print('without 2020 cash pnl, fixed fills only',code,k[k.year!=2020].net.sum())
    print('late ex 2020 signal average',code,h[(h.year>2016)&(h.year!=2020)].net.mean())
    print('alert less best v control',code,h.drop(h.net.idxmax()).net.mean()-ctl.net.mean())
print('by status',logs.groupby(['arm','status']).size().unstack().fillna(0).astype(int).to_string())
print('opportunities',ok.zero_bid.sum(),ok.bad.sum(),ok.bad_itm.sum(),z.signal.nunique())
print('common counts',pd.crosstab(z.C,z.J))
