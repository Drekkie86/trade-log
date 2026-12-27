from pathlib import Path
import numpy as np, pandas as pd
import requests,sys,io,hashlib,time,json
from zipfile import ZipFile
from concurrent.futures import ThreadPoolExecutor
root=Path(sys.argv[1])
root.mkdir(parents=True,exist_ok=True)
def file(n):return root/('christiania_xm01_'+n)
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
funds=['SPY','QQQ','IWM']
pin='37f6c456fe1a4775c875673fb8ef907d5cd2fd66'
def get(url):
    for i in range(3):
        try:
            r=requests.get(url,timeout=80,headers={'User-Agent':'Mozilla/5.0'})
            r.raise_for_status()
            return r.content
        except Exception:
            if i==2:raise
            time.sleep(i+2)
def prices(b):
    a=json.loads(file(b+'.chart').read_bytes())['chart']['result'][0]
    idx=pd.to_datetime(a['timestamp'],unit='s').normalize()
    p=pd.Series(a['indicators']['quote'][0]['close'],index=idx,dtype=float)
    assert p.index.is_unique and p.index.is_monotonic_increasing
    assert (p.loc['2002':'2025']>0).all()
    assert p.loc['2002':'2025'].pct_change().abs().max()<.30
    return p
P={b:prices(b) for b in funds}
D=P['SPY'].index
def market(t,side,spot,mode):
    if t is None:return 'missing'
    if t.ask>0 and t.bid==0 and mode=='exit':return 'no_bid'
    if not (t.ask>=t.bid>0 and t.bid_size>0 and t.ask_size>0):return 'market'
    if mode=='signal' and not t.volume>0:return 'volume'
    if t.ask-t.bid>max(.25*t.ask,.10 if mode=='exit' else 0)+1e-10:return 'spread'
    intrinsic=max(0,(spot-t.strike) if side=='call' else (t.strike-spot))
    if t.ask+.0001<intrinsic or t.bid>(spot if side=='call' else t.strike)+.0001:return 'bounds'
    return 'ok'
def quote(t,side,k):
    b=t[(t.type==side)&(t.strike==k)]
    if len(b)!=1:return None
    r=b.iloc[0]
    # Require ordinary OSI identifiers, without a numeric adjusted-contract root.
    if r.contract_id[:-15].strip()!=r.symbol:return None
    return r
def nearest(arr,target):
    return min(arr,key=lambda k:(abs(k-target),k))
def day(t):return t.strftime('%Y-%m-%d')
def cal(y,m):
    first=pd.Timestamp(y,m,1)
    fri=first+pd.Timedelta(days=(4-first.weekday())%7+14)
    d=fri-pd.Timedelta(days=16)
    return fri,D[D.searchsorted(d,side='right')-1]
def snapshots(b,y,times):
    frames=[]
    for yr in sorted({d.year for d in times}):
        days=[d for d in times if d.year==yr]
        suffix='_dec' if yr<int(y) else ''
        frames.append(pd.read_parquet(file(f'{b}{yr}{suffix}.parquet'),filters=[('date','in',days)]))
    return pd.concat(frames,ignore_index=True)
assert sha(file('final.csv'))=='aad79a06feb9b357eb0427e83ab4fad3701f3c7ec34204771e809d08b4e6f7e0'
# Conditions at the next close do not change the contract or fund.
a=pd.read_csv(file('final.csv'))
a=a[a.reason=='valid'].copy()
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
for (b,year),sub in a.groupby(['fund',a.month.str[:4]]):
    sessions=sorted({t for r in sub.itertuples(index=False) for t in times(r)[:2]})
    frame=snapshots(b,year,sessions)
    lookup={d:g for d,g in frame.groupby(['date','expiration'])}
    for r in sub.itertuples(index=False):events.append(measure(r,lookup))
z=pd.DataFrame(events).sort_values(['month','priority']).reset_index(drop=True)
assert len(z)==len(a)
z.to_csv(file('opportunities.csv'),index=False,float_format='%.10f',lineterminator='\n')
z[['fund','month','signal','flag','cap','top','tight','entry','exit','status','extreme','put_exit','call_exit']].to_csv(file('audit.csv'),index=False,float_format='%.0f',lineterminator='\n')
print('attempts',sha(file('audit.csv')),sha(file('opportunities.csv')))
initial=float(sys.argv[2])
def account(frame,key='net'):
    cash=initial
    peak=initial
    dd=0
    last=''
    rows=[]
    for r in frame.sort_values('entry').to_dict('records'):
        t=dict(r)
        if r['status']=='ready':
            cost=r['stress_debit'] if key=='stressed' else r['debit']
            if r['entry']<=last:t['status']='overlap'
            elif cost>cash:t['status']='capital'
            else:
                last=r['last'] if key=='expiry_net' else r['exit']
                cash+=r[key]
                assert cash>=-1e-8
                peak=max(cash,peak)
                dd=max(dd,1-cash/peak)
                t['pnl']=r[key]
        t['balance']=cash
        rows.append(t)
    return pd.DataFrame(rows),cash,dd
primary=z[(z.top==1)&(z.flag==1)]
actions={'forecast':primary,'top_every':z[z.top==1],'tight_every':z[z.tight==1],'unflagged':z[(z.top==1)&(z.flag==0)]}
for b in funds:actions[b]=z[(z.fund==b)&z.flag.eq(1)&z.cap.eq(1)]
logs=[]
for name,policy in actions.items():
    ledger,cash,dd=account(policy)
    trades=ledger[ledger.status=='ready']
    print(name,len(policy),ledger.status.value_counts().to_dict(),round(cash,2),round(dd*100,2),'win',int(trades.win.sum()),'bad,pairs_zero,ITM',int((trades.bad>0).sum()),int((trades.zero_bid>0).sum()),int(trades.bad_itm.sum()))
    ledger['arm']=name
    logs.append(ledger)
    if name=='forecast':
        print(ledger[['month','fund','ratio','status','debit','net','balance','put_exit','call_exit']].round(2).to_string(index=False))
        for mode in ['marked','stressed','expiry_net']:
            d0,end,decline=account(policy,mode)
            print(mode,round(end,2),round(decline*100,2),d0.status.value_counts().to_dict())
        if len(trades):
            omit=trades.net.idxmax()
            best=trades.loc[omit]
            print('drop best frozen ledger, replay',round(cash-best.net,2),round(account(policy[policy.month!=best.month])[1],2))
            print('early,late, premium paid',trades[trades.year<2017].net.sum(),trades[trades.year>=2017].net.sum(),trades.debit.sum())
ledger=pd.concat(logs,ignore_index=True)
ledger.to_csv(file('ledger.csv'),index=False,float_format='%.8f',lineterminator='\n')
print('ledger',sha(file('ledger.csv')))
