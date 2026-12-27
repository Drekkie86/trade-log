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
from decimal import Decimal as Dec
import bisect
pred=pd.read_csv(file('final.csv'))
obs=pd.read_csv(file('opportunities.csv'))
w=pd.read_csv(file('ledger.csv'))
initial=float(sys.argv[2])
for label,g in w.groupby('arm'):
    tr=g[g.status=='ready'].copy()
    assert tr.month.is_unique and (tr.entry>tr.exit.shift().fillna('')).all()
    assert np.allclose(initial+g.pnl.fillna(0).cumsum(),g.balance,rtol=0,atol=.00005)
    assert (tr.debit<=tr.balance-tr.net+.00001).all() and (tr.premium<=150.0001).all()
    print(label,'trades',len(tr),'flagged years',tr.year.nunique(),'bad',int(tr.bad.sum()),'0',int(tr.zero_bid.sum()),'net, ex-best, ex-best-year, slip, expiry, mark, early,late',np.round([tr.net.sum(),tr.net.sum()-tr.net.max(),tr.net.sum()-tr.groupby('year').net.sum().max(),tr.stressed.sum(),tr.expiry_net.sum(),tr.marked.sum(),tr[tr.year<2017].net.sum(),tr[tr.year>=2017].net.sum()],2))
eligible=obs[(obs.status=='ready')&(obs.cap==1)]
i=eligible[eligible.fund.eq('IWM')].sort_values('month')
hit=i[i.flag==1]
rng=np.random.default_rng(185)
sim=np.array([rng.choice(i.net.to_numpy(),len(hit),replace=False).sum() for _ in range(10000)])
print('IWM random tail',np.mean(sim>=hit.net.sum()-1e-8),np.percentile(sim,[2.5,50,97.5]))
print('IWM missed winner',obs[obs.month.eq('2019-01')][['fund','ratio','top','status','net','signal','entry','exit']].to_string(index=False))
print('Missing exit months',obs[(obs.put_exit=='missing')|(obs.call_exit=='missing')][['month','fund','flag','cap','top','tight']].to_string(index=False))
for k,frame in [('top',w[(w.arm=='forecast')&(w.status=='ready')]),('IWM',hit)]:
    print(k,'premium, mean forecast, actual terminal, total debit, total receipt, wins, loss',np.round([frame.premium.sum(),frame.expected.mean(),frame.expiry_pay.mean(),frame.debit.sum(),frame.receipt.sum(),frame[frame.net>0].net.sum(),frame[frame.net<=0].net.sum()],2))
    print('bad stressed funding',((initial+frame.stressed.cumsum()-frame.stressed)<frame.stress_debit).sum(),'bad expiry funding',((initial+frame.expiry_net.cumsum()-frame.expiry_net)<frame.debit).sum())
print('Year-end winners',hit[hit.net>0][['month','entry','exit','kp','kc','debit','net','expiry_net','move','stressed']].round(3).to_string(index=False))
print('signed flags',pred.groupby(['flag','cap']).size().to_dict())
print('eligible forecasts slope',eligible.groupby('flag').net.mean().to_dict())
print('main earliest paid',w[w.arm.eq('forecast')].iloc[0].entry)
with ZipFile(file('fx.zip')) as f:
    tab=pd.read_csv(f.open('eurofxref-hist.csv'),dtype=str)
rates=dict(zip(tab.Date,tab.USD))
keys=sorted(rates)
def rate(day):return Dec(rates[keys[bisect.bisect_right(keys,day)-1]])
def quotes(b,y):
    df=pd.read_parquet(file(f'{b}{y}.parquet'))
    extra=file(f'{b}{y-1}_dec.parquet')
    if extra.exists():df=pd.concat([df,pd.read_parquet(extra)],ignore_index=True)
    return df.set_index(['date','expiration','type','strike']).sort_index()
def ts(b):
    h=json.loads(file(b+'.chart').read_bytes())['chart']['result'][0]
    return pd.Series(h['indicators']['quote'][0]['close'],index=pd.to_datetime(h['timestamp'],unit='s').normalize())
spy=ts('SPY')
fees={}
rechecks=0
for b in funds:
    spot=ts(b)
    r=spot.values[1:]/spot.values[:-1]-1
    # Independently index the 60 observations preceding each historical move.
    v=np.lib.stride_tricks.sliding_window_view(r,60)
    volatility=np.sqrt((np.mean(v**2,axis=1)+np.mean(v[:,-20:]**2,axis=1))/2)
    for yr,df in obs[obs.fund.eq(b)].groupby(obs.month.str[:4].astype(int)):
        q=quotes(b,yr)
        assert q.index.is_unique
        for e in df.itertuples():
            j=spot.index.get_loc(e.signal)
            assert spy.index[spy.index.get_loc(e.signal)+1]==pd.Timestamp(e.entry)
            assert spy.index[spy.index.get_loc(e.exit)+1]==pd.Timestamp(e.last)
            assert pd.Timestamp(e.signal)<pd.Timestamp(e.entry)<pd.Timestamp(e.exit)<pd.Timestamp(e.expiration)
            S=spot[e.signal]
            start=np.arange(j-1269,j-9)
            assert start[-1]+10==j
            abs_change=np.abs(spot.values[start+10]/spot.values[start]-1)
            dist=S*abs_change*volatility[j-60]/volatility[start-60]
            projected=np.r_[S+dist,S-dist]
            payout=(np.maximum(projected-e.kc,0)+np.maximum(e.kp-projected,0))*100
            assert np.isclose(e.expected,payout.mean(),atol=1e-7)
            def getrow(day,kind,k):return q.loc[(pd.Timestamp(day),pd.Timestamp(e.expiration),kind,k)]
            given=sum(getrow(e.signal,k,e.atm).bid+getrow(e.signal,k,e.atm).ask for k in ['put','call'])/2
            assert abs(given-e.distance)<1e-6
            offer=sum(getrow(e.signal,k,strike).ask for k,strike in [('put',e.kp),('call',e.kc)])*100
            ratio=payout.mean()/(4+(offer+4)*1.0025/.9975)
            assert abs(ratio-e.ratio)<1e-7 and int(ratio>=1.2)==e.flag
            rechecks+=1
            if e.status!='ready':continue
            premium=Dec(0)
            gross=Dec(0)
            proceeds=Dec(0)
            mids=Dec(0)
            for kind,strike,check in [('put',e.kp,e.put_exit),('call',e.kc,e.call_exit)]:
                enter=getrow(e.entry,kind,strike)
                assert enter.bid_size>0 and enter.ask_size>0 and enter.ask>=enter.bid>0
                premium+=Dec(str(enter.ask))*100
                if check=='missing':continue
                end=getrow(e.exit,kind,strike)
                if check=='ok':
                    assert end.bid>0 and end.ask>=end.bid and end.bid_size>0 and end.ask_size>0
                    proceeds+=max(Dec(0),100*Dec(str(end.bid))-2)
                    gross+=100*Dec(str(end.bid))
                if check=='no_bid':assert end.bid==0 and end.ask>0
                mids+=Dec(str((end.ask+end.bid-enter.ask-enter.bid)*50))
                if e.flag==1 and e.win==1:
                    print('source',e.month,b,kind,'entry bid ask vol',enter.bid,enter.ask,enter.volume,'exit',end.bid,end.ask,end.volume)
            assert abs(float(premium)-e.premium)<1e-6
            assert premium<=150
            net=proceeds*Dec('.9975')/rate(e.exit)-(premium+4)*Dec('1.0025')/rate(e.entry)
            assert abs(float(net)-e.net)<1e-6
            if e.cap==1 and e.flag==1:
                fees[(b,e.month)]=(float(gross/rate(e.exit)-premium/rate(e.entry)),float(net))
print('Rechecked pricing signals',rechecks)
for name in ['forecast','IWM']:
    tr=w[(w.arm==name)&(w.status=='ready')]
    gross,net=np.sum([fees[(e.fund,e.month)] for e in tr.itertuples()],axis=0)
    print(name,'after spreads before fees and FX markup, friction, net',gross,gross-net,net)
    print('observed >2x move',tr.extreme.sum(),'trades',len(tr),'no positive receipt',sum(tr.receipt==0))
    print('premium, actual receipt, model, realized terminal',tr.premium.mean(),tr.receipt.mean(),tr.expected.mean(),tr.expiry_pay.mean())
    print('first and last',tr.entry.min(),tr.exit.max())
    print('ex best min balance',initial+tr.net.where(tr.net!=tr.net.max(),0).cumsum().min())
focuscols=['arm','fund','month','signal','entry','exit','status','pnl','balance','ret','debit','receipt','stressed','expiry_net','zero_bid']
w[w.arm.isin(['forecast','IWM'])][focuscols].to_csv(file('focus.csv'),index=False,float_format='%.6f',lineterminator='\n')
print('verified all ready rows')
