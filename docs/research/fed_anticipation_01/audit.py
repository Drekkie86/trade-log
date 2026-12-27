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
from decimal import Decimal as D
from itertools import combinations
from math import comb
from collections import Counter
import bisect
data=pd.read_csv(out('private.csv'))
s=pd.read_csv(out('scored.csv'))
forecasts=pd.read_csv(out('forecast.csv'))
initial=D(sys.argv[2])
assert len(forecasts)==183 and forecasts.meeting.is_unique
assert (forecasts.rate_asof<forecasts.signal).all()
assert (forecasts.vintage<forecasts.signal.str[:7]).all()
assert (forecasts.jobs_month<forecasts.vintage).all() and (forecasts.cpi_month<forecasts.vintage).all()
check=forecasts.dropna(subset=['forecast'])
assert (check.score==check[['spy_down','yield_down','jobs_slower','cpi_cooling']].sum(axis=1)).all()
assert ((check.score.ge(3)&check.stress.eq(1))==check.forecast).all()
for sh,m,lab in [(2,5,'statement'),(4,6,'combined')]:
    with ZipFile(f('fed')) as z:
        rows=ET.fromstring(z.read('xl/worksheets/sheet%d.xml'%sh)).findall('.//{*}row')[1:]
    labels={}
    for row in rows:
        t=[c.findtext('{*}v') for c in row[:m+1]]
        if not t or t[3]!='0':continue
        d0=(pd.Timestamp('1899-12-30')+pd.to_timedelta(int(t[0]),unit='D')).strftime('%Y-%m-%d')
        if '2004-01-01'<=d0<'2027-01-01':labels[d0]=int(D(t[m]).quantize(D('0.0000000001'))<D('-0.01'))
    assert set(labels)==set(forecasts.meeting)
    assert (s.meeting.map(labels)==s[lab]).all()
with ZipFile(f('fx')) as z:
    forex=pd.read_csv(z.open('eurofxref-hist.csv'),dtype=str)
rates=dict(zip(forex.Date,forex.USD))
def eur(day,usd,factor):
    pos=bisect.bisect_right(sorted(rates),day)-1
    return usd*D(factor)/D(rates[sorted(rates)[pos]])
def quoteOK(q,spot0):
    return q.ask>=q.bid>0 and q.ask_size>0 and q.bid_size>0 and q.bid+1e-10>=.75*q.ask and q.bid<=spot0 and q.ask+1e-6>=spot0-q.strike
rawlogs=data[data.arm=='all'].copy()
all_dates=set(pd.to_datetime(rawlogs[['signal','entry','exit']].to_numpy().ravel()))
quotes={}
for y in range(2008,2026):
    b=pd.read_parquet(f(str(y)+'.parquet'))
    quotes.update(dict(list(b[b.date.isin(all_dates)].groupby('date'))))
for r in rawlogs.itertuples():
    c=quotes[pd.Timestamp(r.signal)]
    spot0=spot[r.signal]
    c=c[(c.expiration-c.date).dt.days.between(37,51)&c.ask.between(.5,1.5)&c.strike.between(spot0,spot0*1.25)]
    z=[(v.expiration,abs(D(str(v.ask))-D(1)),v.strike) for v in c.drop_duplicates(['strike','expiration'],keep=False).itertuples() if v.volume>0 and quoteOK(v,spot0)]
    if not z:
        assert r.status=='no_selection'
        if r.forecast and r.h==21:print('early skip',r.meeting,'in range, both sizes, volume, spread',len(c),int(((c.ask_size>0)&(c.bid_size>0)).sum()),int((c.volume>0).sum()),int((c.bid>=.75*c.ask).sum()))
        continue
    ex,_,k=min(z)
    assert ex==pd.Timestamp(r.expiry) and r.strike==k
    def leg(day):
        b=quotes[pd.Timestamp(day)]
        b=b[(b.expiration==ex)&(b.strike==k)]
        return b.iloc[0] if len(b)==1 else None
    v=leg(r.entry)
    if r.status=='cap':
        assert v.ask>1.5
        continue
    assert v is not None and quoteOK(v,spot[r.entry]) and v.ask==r.ask and v.ask<=1.5
    w=leg(r.exit)
    ok=w is not None and quoteOK(w,spot[r.exit])
    assert (r.status=='quoted')==ok
    cost=eur(r.entry,D(str(v.ask))*100+2,'1.0025')
    sale=eur(r.exit,max(D(0),D(str(w.bid))*100-2),'0.9975') if ok else D(0)
    assert abs(float(sale-cost)-r.net)<.000001
    if r.meeting=='2020-07-29':
        print('July',r.h,r.entry,r.exit,r.strike,r.expiry,'stock',spot[r.entry],spot[r.exit],spot[r.expiry_day],'bid/ask/volume for entry exit',v.bid,v.ask,v.volume,w.bid,w.ask,w.volume)
for (arm,h),log in data.groupby(['arm','h']):
    assert np.allclose(float(initial)+log.net.fillna(0).cumsum(),log.balance,atol=.00005,rtol=0)
    fills=log.dropna(subset=['net'])
    assert (fills.entry>fills.exit.shift().fillna('')).all()
    assert (fills.exit<fills.expiry).all()
    assert all(fills.balance>=0)
    assert all(fills.balance-fills.sale>=-1e-6)
print('quote, timing, outcome and cash checks passed')
def sums(xs,n):
    return np.fromiter((sum(t) for t in combinations(xs,n)),dtype='int64',count=comb(len(xs),n))
def summarize(blocks,observed):
    n=sum(len(v)*len(w) for v,w in blocks)
    def cdf(x):return sum(np.searchsorted(w,x-v,side='right').sum() for v,w in blocks)
    def kth(k):
        lo=min(v.min()+w.min() for v,w in blocks)
        hi=max(v.max()+w.max() for v,w in blocks)
        while lo<hi:
            mid=(lo+hi)//2
            if cdf(mid)>=k:hi=mid
            else:lo=mid+1
        return lo
    med=(kth((n+1)//2)+kth((n+2)//2))/2
    print(n, (n-cdf(observed-1))/n, round(float(initial)+med/1e6,2))
for h in [21,1]:
    z=rawlogs[(rawlogs.h==h)&rawlogs.net.notna()].merge(s[['meeting','statement']],on='meeting')
    selected=z[z.forecast==1]
    print('horizon',h,selected.groupby('statement').net.agg(['count','sum']).to_dict())
    print('selected outcomes',selected[['meeting','statement','net']].round(2).to_string(index=False))
    assert z.debit.nlargest(len(selected)).sum()<float(initial)
    assert (z.entry>z.exit.shift().fillna('')).all()
    z['micro']=(z.net*1e6).round().astype('int64')
    n=len(selected)
    obs=z[z.forecast==1].micro.sum()
    xs=z.micro.tolist()
    b=len(xs)//2
    blocks=[(sums(xs[:b],i),np.sort(sums(xs[b:],n-i))) for i in range(n+1) if i<=b and n-i<=len(xs)-b]
    print('all subsets count,tail,median')
    summarize(blocks,obs)
    vals=np.array([0],dtype='int64')
    for year,g in z.groupby('year'):
        vals=(vals[:,None]+sums(g.micro.tolist(),int(g.forecast.sum()))).ravel()
    print('year counts fixed')
    summarize([(np.array([0],dtype='int64'),np.sort(vals))],obs)
