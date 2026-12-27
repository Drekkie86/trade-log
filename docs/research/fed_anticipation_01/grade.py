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
# Score the sealed forecasts. No later point can alter the decision.
assert sha(out("forecast.csv"))=="b4f160556943e9c400d5a8ff677a5eb277373ca5cc49429fd140c403bf06061a"
a=pd.read_csv(out("forecast.csv"))
a=a[(a.stress==1)&(a.meeting<'2026-01-01')].copy()
a["year"]=a.meeting.str[:4].astype(int)
assert not a.forecast.isna().any()
a["forecast"]=a.forecast.astype(int)
a['j']=a.meeting.map(lambda t:dates.get_loc(pd.Timestamp(t)))
a['i']=a.j-2
assert a.i.map(day).equals(a.signal) and (a.j-1).map(day).equals(a.entry)
def surprises(sheet,col):
    with ZipFile(f('fed')) as z:
        rows=ET.fromstring(z.read('xl/worksheets/sheet%d.xml'%sheet)).findall('.//{*}row')
    assert ''.join(rows[0][ord(col)-65].itertext())=='MP2'
    labels={}
    for row in rows[1:]:
        cells={re.sub(r'[0-9]+','',c.get('r')):''.join(c.itertext()) for c in row}
        if not cells.get('A') or float(cells['D'])!=0:continue
        t=(pd.Timestamp('1899-12-30')+pd.to_timedelta(float(cells['A']),unit='D')).strftime('%Y-%m-%d')
        change=round(float(cells.get(col) or 'nan'),10)
        assert t not in labels
        if np.isfinite(change):labels[t]=int(change<-.01)
    return labels
def compare(z,y):
    mask=z.forecast.eq(1)
    yes=z.loc[mask,y]
    no=z.loc[~mask,y]
    return [len(z),len(yes),int(yes.sum()),int(no.sum()),round(z[y].mean(),4),round(yes.mean(),4),round(no.mean(),4),round(yes.mean()-no.mean(),4)]
for y,s,c in [('statement',2,'F'),('combined',4,'G')]:
    labels=surprises(s,c)
    a[y]=a.meeting.map(labels)
    assert a[y].notna().all()
    m=a.forecast==1
    print(y,'N,flags,hits,miss,base,precision,others,gap')
    for sname,z in [('all',a),('early',a[a.year<=2016]),('late',a[a.year>=2017]),('options',a[a.year>=2008])]:
        print(sname,compare(z,y))
    stats=[]
    omitted=[]
    for yr,z in a.groupby('year'):
        p=z[z.forecast==1][y]
        n=z[z.forecast==0][y]
        stats.append([len(p),p.sum(),len(n),n.sum()])
        omitted.append(compare(a[a.year!=yr],y)[-1])
    totals=np.array(stats)[np.random.default_rng(185).integers(len(stats),size=(10000,len(stats)))].sum(axis=1)
    b=totals[(totals[:,0]>0)&(totals[:,2]>0)]
    diff=b[:,1]/b[:,0]-b[:,3]/b[:,2]
    print('years, resamples, 95%, leave-year-out',len(stats),len(b),np.percentile(diff,[2.5,97.5]),min(omitted),max(omitted))
    print('recall',a.loc[m,y].sum()/a[y].sum())
adj=pd.Series(json.loads(f("spy").read_bytes())['chart']['result'][0]["indicators"]["adjclose"][0]["adjclose"],index=dates)
for h in [1,21]:
    a['r'+str(h)]=[(adj.iat[j+h]/adj.iat[j-1]-1)*100 for j in a.j]
for period,z in [('all',a),('option era',a[a.year>=2008])]:
    print(period,z.groupby('forecast')[['r1','r21']].agg(['mean','median','count']).round(3).to_string())
print(a[a.forecast==1][['meeting','score','statement','combined','r1','r21']].round(2).to_string(index=False))
a[['meeting','signal','entry','score','forecast','statement','combined','r1','r21']].to_csv(out('scored.csv'),index=False,float_format='%.4f',lineterminator='\n')
