from pathlib import Path
import pandas as pd,numpy as np,sys,hashlib
base=Path(sys.argv[1])
def src(k):return base/('christiania_xm01_'+k)
def dst(k):return base/('christiania_wm01_'+k)
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
import time,requests,re,io,zipfile
from bisect import bisect_right
from datetime import date,timedelta
from statistics import quantiles
# Independently re-read position counts by column number and recompute using an inclusive quartile.
points={}
for y in range(2010,2026):
    table=pd.read_csv(dst(str(y)+'.zip'),encoding='latin-1',dtype=str)
    for name,dt,k,oi,buy,sell in table.iloc[:,[0,2,3,7,14,15]].values:
        if k.strip() not in ('13874A','209742','239742','23977A'):continue
        points.setdefault(k.strip(),{})[date.fromisoformat(dt)]=(int(oi),int(buy),int(sell))
allrows=pd.concat([pd.read_csv(dst(f+'.csv')) for f in ('monthly','weekly')])
changes={}
for code,day in points.items():
    hist=sorted(day)
    for i,d in enumerate(hist[1:],1):
        p=hist[i-1]
        assert 5<=(d-p).days<=9
        u,L,S=day[d]
        prev,PL,PS=day[p]
        changes[code,d]=(abs((L-PL)-(S-PS))/prev,p)
checked=0
for row in allrows.itertuples():
    if row.hot<0:continue
    k=row.code
    assert k=={'SPY':'13874A','QQQ':'209742','IWM':('23977A' if int(row.signal[:4])<=2017 else '239742')}[row.fund]
    latest=date.fromisoformat(row.signal)-timedelta(days=7)
    days=sorted(points[k])
    i=bisect_right(days,latest)-1
    d=days[i]
    assert str(d)==row.report and (latest-d).days<7
    refs=[changes[k,t][0] for t in days[max(1,i-104):i]]
    assert len(refs)>=52
    thr=quantiles(refs,n=4,method='inclusive')[2]
    assert int(changes[k,d][0]>=thr)==row.hot
    checked+=1
print('rechecked',checked)
led=pd.read_csv(dst('ledger.csv'))
q=led[(led.arm=='same')].merge(pd.read_csv(dst('monthly.csv'))[['fund','month','code']],on=['fund','month'])
archive=set()
for r in q.itertuples():
    t=date.fromisoformat(r.report)
    archive.add((t,r.code))
    archive.add((changes[r.code,t][1],r.code))
def fetch(d):
    url='https://www.cftc.gov/sites/default/files/files/dea/cotarchives/'+d.strftime('%Y')+'/futures/financial_lf'+d.strftime('%m%d%y')+'.htm'
    f=dst('hist_'+str(d)+'.htm')
    if not f.exists():
        res=requests.get(url,timeout=12)
        res.raise_for_status()
        f.write_bytes(res.content)
        time.sleep(.28)
    return f.read_bytes().decode('latin1')
verified=0
for d,k in sorted(archive):
    try:
        s=fetch(d)
        l=s.split('Code #'+k)[1].split('Changes from')[0]
        nums=[int(i.replace(',','')) for i in re.findall(r'[0-9][0-9,]*',l)]
        assert len(nums)==15
        actual=(nums[0],nums[7],nums[8])
        assert actual==points[k][d],(k,d,actual,points[k][d])
        verified+=1
    except Exception as exc:
        print('review archive',d,k,str(exc)[:155])
print('vintage checks',verified,len(archive))
print('gross receipts beyond costs and caps')
op=pd.read_csv(src('opportunities.csv'))
df=op.merge(pd.read_csv(dst('monthly.csv')),on=['fund','month','signal'])
print(df[(df.flag==1)&(df.hot==1)&(df.extreme==1)][['fund','month','status','bad','bad_itm','put_exit','call_exit','marked']].to_string(index=False))
print(df[(df.status=='ready')&(df.cap==1)&(df.hot>=0)].groupby('hot')[['net','marked','extreme']].mean())
print('covered monthly spans',df[df.hot>=0].signal.agg(['min','max']).to_dict())
print('net paid winners and avoided losses',q[(q.hot==0)&(q.status=='ready')].groupby(q.pnl>0).pnl.agg(['sum','size']))
print('ages counts', (pd.to_datetime(q.signal)-pd.to_datetime(q.report)).dt.days.value_counts().to_dict())
