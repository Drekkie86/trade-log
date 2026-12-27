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
# Score each opportunity with the information available after the signal close.
def signal(b,y,m,snap):
    fri,t=cal(y,m)
    row=dict(fund=b,month=f'{y}-{m:02}',signal=day(t))
    def reject(reason):return dict(row,reason=reason)
    if snap is None or t not in P[b].index:return reject('no_snapshot')
    options=[fri,fri+pd.Timedelta(days=1)]
    if fri not in D:options.append(fri-pd.Timedelta(days=1))
    expiration=next((x for x in options if snap.expiration.eq(x).any()),None)
    if expiration is None:return reject('no_expiry')
    row['expiration']=day(expiration)
    chain=snap[snap.expiration==expiration]
    history=P[b].loc[:t]
    S=history.iloc[-1]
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
    # Forward moves at historical starts. The last one ends today.
    r2=history.pct_change()**2
    scale=((r2.rolling(20).mean()+r2.rolling(60).mean())/2)**.5
    past=history.pct_change(10).abs()/scale.shift(10)
    norm=past.iloc[-1260:]
    assert len(norm)==1260 and np.isfinite(norm).all() and norm.index.max()==t
    moves=norm.to_numpy()*scale.iloc[-1]*S
    pay=50*(np.maximum(0,moves-(S-k1))+np.maximum(0,moves-(k2-S)))
    forecast=pay.mean()
    ratio=forecast*.9975/((cost+4)*1.0025+4*.9975)
    return dict(row,reason='valid',kp=k1,kc=k2,atm=K,distance=distance,
                ask=cost,spread=spread,expected=forecast,ratio=ratio,flag=int(ratio>=1.20),
                cap=int(cost<=150+1e-8),p_extreme=np.mean(moves>=2*distance))
records=[]
for b in funds:
    for y in range(2011 if b=='QQQ' else 2008,2026):
        times=[cal(y,m)[1] for m in range(1,13)]
        snaps=snapshots(b,y,times)
        lookup={d:g for d,g in snaps.groupby('date')}
        for m,t in enumerate(times,1):records.append(signal(b,y,m,lookup.get(t)))
a=pd.DataFrame(records)
assert len(a)==612 and not a.duplicated(['fund','month']).any()
a['priority']=a.fund.map({b:i for i,b in enumerate(funds)})
for name,sort,asc in [('top','ratio',False),('tight','spread',True)]:
    sel=a[a.cap==1].sort_values(['month',sort,'priority'],ascending=[True,asc,True]).drop_duplicates('month')
    a[name]=a.index.isin(sel.index).astype(int)
a.to_csv(file('final.csv'),index=False,lineterminator='\n')
a[['fund','month','signal','expiration','reason','flag','cap','top','tight']].to_csv(file('sealed.csv'),index=False,float_format='%.0f',lineterminator='\n')
print(pd.crosstab(a.reason,a.fund))
print('scored, flagged, affordable, top, top selected',int(a.flag.count()),a.flag.sum(),a.cap.sum(),a.top.sum(),a[a.top.eq(1)].flag.sum())
print('sealed',sha(file('final.csv')),sha(file('sealed.csv')))
