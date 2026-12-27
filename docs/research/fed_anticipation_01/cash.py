from pathlib import Path
import pandas as pd,numpy as np,sys,json,hashlib,io,re,requests,html
from xml.etree import ElementTree as ET
from zipfile import ZipFile
from urllib.parse import urljoin
home=Path(sys.argv[1])
d=home/'christiania_u01_sources'
def f(ext):return d.with_suffix('.'+ext)
def out(ext):return home/('christiania_u02_'+ext)
def clean(t):return re.sub(r'\s+',' ',html.unescape(re.sub('<[^>]+>',' ',t))).strip()
def get(url,name):
 p=out(name)
 if not p.exists():
    r=requests.get(url,timeout=22,headers={'User-Agent':'Mozilla/5.0'})
    r.raise_for_status()
    p.write_bytes(r.content)
 return p.read_bytes()
fedsite='https://www.federalreserve.gov'
def market():
    a=json.loads(f("spy").read_bytes())['chart']['result'][0]
    dates=pd.to_datetime(a['timestamp'],unit='s').normalize()
    assert dates.is_unique and dates.is_monotonic_increasing
    price=pd.Series(a["indicators"]["quote"][0]["close"],index=dates)
    return dates,price
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
dates,spot=market()
def day(i):return dates[int(i)].strftime('%Y-%m-%d')
# Uses no Fed outcomes. Signal is sealed. All currency results remain private.
assert sha(out("forecast.csv"))=="b4f160556943e9c400d5a8ff677a5eb277373ca5cc49429fd140c403bf06061a"
a=pd.read_csv(out("forecast.csv"))
a=a[(a.stress==1)&(a.meeting.between('2008-01-01','2025-12-31'))].copy()
assert not a.forecast.isna().any()
a['j']=a.meeting.map(lambda t:dates.get_loc(pd.Timestamp(t)))
a['year']=a.meeting.str[:4].astype(int)
assert (a.j-2).map(day).equals(a.signal) and (a.j-1).map(day).equals(a.entry)
adj=pd.Series(json.loads(f("spy").read_bytes())['chart']['result'][0]["indicators"]["adjclose"][0]["adjclose"],index=dates)
with ZipFile(f('fx')) as z:
    forex=pd.read_csv(z.open('eurofxref-hist.csv'),parse_dates=['Date']).set_index('Date').USD.sort_index()
fx=forex.reindex(dates,method='ffill')
assert fx[dates.year>=2008].between(.7,1.8).all()
initial=float(sys.argv[2])
assert initial>0
needed=set(dates[j+b] for j in a.j for b in (-2,-1,1,21))
parts=[]
for year in range(2008,2026):
    frame=pd.read_parquet(f(str(year)+'.parquet'))
    parts.append(frame[frame.date.isin(needed)].copy())
q=pd.concat(parts,ignore_index=True)
q['underlying']=q.date.map(spot)
q['ok']=(q.bid>0)&(q.ask>=q.bid)&(q.bid_size>0)&(q.ask_size>0)&(q.ask-q.bid<=q.ask*.25+1e-10)&(q.bid<=q.underlying)&(q.ask+1e-6>=q.underlying-q.strike)&(~q.duplicated(['date','expiration','strike'],keep=False))
q['dist']=(q.ask*100-100).abs().round(6)
by={dates.get_loc(t):h for t,h in q.groupby('date')}
print('missing sessions',sorted(needed-set(q.date)))
def book(i):
    return by.get(i,q.iloc[:0])
def select(j):
    i=j-2
    b=book(i)
    b=b[(b.expiration-dates[i]).dt.days.between(37,51)&b.strike.between(spot.iat[i],1.25*spot.iat[i])&b.ask.between(.50,1.50)&(b.volume>0)&b.ok]
    if b.empty:return None
    return b.sort_values(['expiration','dist','strike']).iloc[0]
picks={j:select(j) for j in a.j}
def snapshot(i,p):
    b=book(i)
    b=b[(b.expiration==p.expiration)&(b.strike==p.strike)]
    return b.iloc[0] if len(b)==1 else None
def trade(e,h,slip=0):
    j=e.j
    p=picks[j]
    r=dict(meeting=e.meeting,signal=e.signal,entry=day(j-1),exit=day(j+h),year=e.year,forecast=int(e.forecast),spy=100*(adj.iat[j+h]/adj.iat[j-1]-1))
    if p is None:return dict(r,status='no_selection')
    r.update(strike=p.strike,expiry=str(p.expiration.date()))
    v=snapshot(j-1,p)
    if v is None or not v.ok:return dict(r,status='no_entry')
    if v.ask>1.5:return dict(r,status='cap')
    assert dates[j+h]<p.expiration and dates[j-1]-dates[j-2]>=pd.Timedelta(days=1)
    w=snapshot(j+h,p)
    ok=w is not None and w.ok
    bid=w.bid if w is not None and np.isfinite(w.bid) and w.bid>0 else 0
    premium=(100*v.ask+2+slip)*1.0025/fx.iat[j-1]
    def receipt(price,k):
        return max(0,100*price-2-slip)*.9975/fx.iat[k]
    ex=dates.searchsorted(p.expiration,side='right')-1
    assert ex>=j+h
    intrinsic=max(0,spot.iat[ex]-p.strike)
    r.update(ask=v.ask,exit_bid=bid,debit=premium,sale=receipt(bid,j+h) if ok else 0,
             mark_sale=receipt(bid,j+h),expiry_sale=receipt(intrinsic,ex),expiry_day=day(ex),
             itm=int(spot.iat[j+h]>p.strike))
    return dict(r,status='quoted' if ok else 'unverified')
def cashrun(frame,h,slip=0):
    cash=peak=initial
    dd=0
    done=-1
    log=[]
    for e in frame.sort_values('j').itertuples():
        r=trade(e,h,slip)
        if e.j-1<=done:r['status']='overlap'
        elif r.get('debit',0)>cash:r['status']='capital'
        if r['status'] in ['quoted','unverified']:
            done=e.j+h
            r['net']=r['sale']-r['debit']
            r['marknet']=r['mark_sale']-r['debit']
            r['exnet']=r['expiry_sale']-r['debit']
            cash+=r['net']
            assert cash>=-1e-8
            peak=max(peak,cash)
            dd=max(dd,1-cash/peak)
        r.update(balance=cash)
        log.append(r)
    return pd.DataFrame(log),cash,dd
def shares(frame,h):
    cash=initial
    done=-1
    count=0
    for j in frame.j:
        if j-1<=done:continue
        n=int((cash*fx.iat[j-1]/1.0025-2)//spot.iat[j-1])
        if n<1:continue
        cost=n*spot.iat[j-1]
        cash-=(cost+2)*1.0025/fx.iat[j-1]
        assert cash>=-1e-8
        cash+=(cost*adj.iat[j+h]/adj.iat[j-1]-2)*.9975/fx.iat[j+h]
        count+=1
        done=j+h
    return round(cash,2),count
logs=[]
for k,frame in [('signal',a[a.forecast==1]),('all',a),('others',a[a.forecast==0])]:
    for h in [21,1]:
        z,cash,dd=cashrun(frame,h)
        z['arm']=k
        z['h']=h
        logs.append(z)
        filled=z[z.status.isin(['quoted','unverified'])].copy()
        print(k,h,len(z),z.status.value_counts().to_dict())
        stress=cashrun(frame,h,2)[1]
        print('ending, DD, slippage, without best, mark, shares, count',round(cash,2),round(100*dd,2),round(stress,2),round(cash-max([0]+filled.net.tolist()),2),round(initial+filled.marknet.sum(),2),shares(frame,h))
        print('early,late, wins, missing ITM',round(filled[filled.year<2017].net.sum(),2),round(filled[filled.year>=2017].net.sum(),2),int((filled.net>0).sum()),int(filled[filled.status=='unverified'].itm.sum()))
        if h==21:
            overlaps=int((filled.expiry_day.shift(1).fillna('')>=filled.entry).sum())
            prior=initial+filled.exnet.cumsum()-filled.exnet
            if overlaps or (prior<filled.debit).any():
                print('Not a feasible single-slot expiry path. Overlaps',overlaps)
            else:
                print('Expiry equity,ex best,overlap count',round(initial+filled.exnet.sum(),2),round(initial+filled.exnet.sum()-max([0]+filled.exnet.tolist()),2),overlaps)
        if k=='signal':
            print(z[['meeting','status','spy','debit','net','marknet','exnet','balance']].round(2).to_string(index=False))
full=pd.concat(logs,ignore_index=True)
full.to_csv(out('private.csv'),index=False,float_format='%.6f',lineterminator='\n')
full[full.arm.eq('all')][['meeting','signal','entry','exit','h','forecast','status','spy']].to_csv(out('attempts.csv'),index=False,float_format='%.4f',lineterminator='\n')
print('files',sha(out('private.csv')),sha(out('attempts.csv')))
