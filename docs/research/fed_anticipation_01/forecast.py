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
# Calendar and input snapshots only. No access to Fed outcomes or option outcomes.
from collections import defaultdict
def vintages(t,wanted):
    cols={}
    panels=defaultdict(dict)
    with ZipFile(out(t+'.xlsx')) as z:
        strings=[''.join(i.itertext()) for i in ET.fromstring(z.read('xl/sharedStrings.xml')).findall('.//{*}si')]
        def cell(c):
            x=c.findtext('{*}v')
            return strings[int(x)] if c.get('t')=='s' and x else x
        with z.open('xl/worksheets/sheet1.xml') as h:
            for _,r in ET.iterparse(h):
                if not r.tag.endswith('}row'):continue
                if r.get('r')=='1':
                    for c in r[1:]:
                        a=re.fullmatch(t.upper()+r'(\d\d)M(\d+)',cell(c) or '')
                        if not a:continue
                        key=pd.Period(year=2000+int(a[1]),month=int(a[2]),freq='M')
                        if key in wanted:cols[c.get('r')[:-1]]=key
                elif len(r):
                    val=cell(r[0])
                    if not val or not re.fullmatch(r'\d{4}:\d{1,2}',val):continue
                    obs=pd.Period(val.replace(':','-'),freq='M')
                    if obs.year<2001:continue
                    for c in r[1:]:
                        col=re.match('[A-Z]+',c.get('r'))[0]
                        if col not in cols:continue
                        vintage=cols[col]
                        if obs>=vintage:continue
                        v=cell(c)
                        if v is not None and re.fullmatch(r'[0-9.]+',v) and v!='.':
                            assert float(v)>0
                            panels[vintage][obs]=float(v)
                r.clear()
    return panels
calendar=Path(__file__).with_name('calendar.txt')
if not calendar.exists():calendar=out('calendar.txt')
schedule=[]
for line in calendar.read_text(encoding="utf-8-sig").splitlines():
    year,notice,*months=line.split()
    for md in months:
        t=pd.Timestamp(year+'-'+md[:2]+'-'+md[2:])
        j=dates.get_loc(t)
        assert pd.Timestamp(notice[:8])<dates[j-2]
        schedule.append(j)
assert len(schedule)==183 and schedule==sorted(set(schedule))
vix=pd.read_csv(f('vix'),parse_dates=['DATE'],date_format='%m/%d/%Y').set_index('DATE').CLOSE
vint={dates[j-2].to_period('M')-1 for j in schedule}
cpi=vintages('pcpi',vint)
jobs=vintages('employ',vint)
treas=pd.concat([pd.read_csv(out(str(y)+'.csv'))[['Date','2 Yr']] for y in range(2003,2027)])
treas['Date']=pd.to_datetime(treas.Date,format='%m/%d/%Y')
ts=pd.to_numeric(treas.set_index('Date')['2 Yr'],errors='coerce').dropna().sort_index()
assert ts.index.is_unique
def lagyield(t):
    x=ts.index[ts.index.searchsorted(t)-1]
    assert x<t and (t-x).days<=7
    return x,ts.at[x]
signals=[]
for j in schedule:
    i=j-2
    t=dates[i]
    vint=t.to_period('M')-1
    assert vint.end_time<t
    a,b=jobs[vint],cpi[vint]
    u,w=max(a),max(b)
    assert max(u,w)<vint
    xx,current=lagyield(t)
    yy,prior=lagyield(dates[i-20])
    z=dict(meeting=day(j),signal=day(i),entry=day(j-1),stress=int(vix.at[t]>=20),vintage=str(vint),jobs_month=str(u),cpi_month=str(w),rate_asof=str(xx.date()),past_rate_asof=str(yy.date()))
    assert np.isfinite(vix.at[t]) and np.isfinite(spot.iloc[[i,i-20]]).all()
    z['spy_down']=int(spot.iloc[i]<spot.iloc[i-20])
    z['yield_down']=int(current<prior)
    if not (all(u-lag in a for lag in (0,3,6)) and all(w-lag in b for lag in (0,3,12,15))):
        print('abstain',day(j),vint,u,w)
        z.update(jobs_slower=None,cpi_cooling=None,score=None,forecast=None)
        signals.append(z)
        continue
    z['jobs_slower']=int(a[u]-a[u-3]<a[u-3]-a[u-6])
    z['cpi_cooling']=int(b[w]/b[w-12]<b[w-3]/b[w-15])
    z['score']=sum(z[c] for c in ('spy_down','yield_down','jobs_slower','cpi_cooling'))
    z['forecast']=int(z['stress']==1 and z['score']>=3)
    signals.append(z)
events=pd.DataFrame(signals).astype({c:'Int64' for c in ['forecast','score','cpi_cooling','jobs_slower']})
events.to_csv(out("forecast.csv"),index=False,lineterminator='\n')
print('forecast',sha(out("forecast.csv")))
print(events.groupby([events.meeting.str[:4].astype(int)>2025,'stress']).forecast.agg(['count','sum']))
print(events[events.forecast.eq(1)].meeting.to_list())
files=[f(t) for t in ['vix','spy']]+[out(t+'.xlsx') for t in ['pcpi','employ']]+[out(str(y)+'.csv') for y in range(2003,2027)]
out('sources.txt').write_text(''.join(f'{sha(p)}  {p.name}\n' for p in files))
