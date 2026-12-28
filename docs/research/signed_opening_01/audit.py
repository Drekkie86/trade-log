"""Additional calculations and checks on already sealed inputs. Numeric starting cash is private."""
import csv,sys,pandas as pd,numpy as np,hashlib
from pathlib import Path
from collections import defaultdict,Counter
bank=float(sys.argv[1])
for line in Path('SEALED.sha256').read_text().splitlines():
    h,k=line.split()
    assert hashlib.sha256(Path(k).read_bytes()).hexdigest()==h
inputs={'panel':'bd352f070faf90d8384258bd86a8a28bddbbaebea69e37adb13b16dace8e6fa2','paths':'398b7cf00985128b5f9a6e2eab447caae9ccc2b386652072d798cd05aa0f97da','calendar':'526108525e10694042d4bb293c874ad69695fbb7145703f223664b029fb59750'}
for k,h in inputs.items():assert hashlib.sha256(Path(k+'.csv').read_bytes()).hexdigest()==h
def key(r):
    return r['name'],r['cp'],r['expiry'].replace('-',''),float(r['strike'])
def records(file):
    with open(file+'.csv',encoding='utf-8-sig') as f:yield from csv.DictReader(f)
prev={key(r):float(r['spread']) for r in records('priors')}
v={}
for a in records('1m'):
    k=a['underlying'],a['call_or_put'],a['expiration_date'],float(a['strike_price'])
    if k not in prev or a['option_symbol']!=k[0] or a['series_type']!='S' or a['security_type'] not in ['1','2']:continue
    sums={}
    for side in ['buy','sell']:
        sums[side]=sum(int(a[p+'_open_'+side+'_vol']) for p in ['cust_100_199','cust_gt_199','procust_lt_100','procust_100_199','procust_gt_199'])
    v[k]=(sums['buy']-sums['sell'],sums['buy']+sums['sell'],sums['buy'])
assert len(prev)==1091 and len(v)==744
for i in [0,1]:
    leader=min([k for k in v if v[k][i]>0],key=lambda k:(-v[k][i],prev[k],-v[k][2],k[0],k[2],k[1],k[3]))
    assert leader==('SPY','P','20250417',520) and v[leader]==(1900,2100,2000)
pos=pd.read_csv('paths.csv')
assert pos.net.notna().all() and (pos.cost<=bank).all() and np.allclose(pos.net,pos.received-pos.cost)
assert pos.live.min()==1 and pos.unc.max()==pos.bad.max()==0
for left,right in [('signed','unsigned'),('two-sided','all48')]:
    np.testing.assert_allclose(pos[pos.arm==left].net,pos[pos.arm==right].net)
for k,frame in pos.groupby('arm'):
    assert not frame.duplicated(['entry','exit']).any()
pos['policy_end']=bank+pos.net.where(pos.status=='ready',0)
pos['cap_relaxed_end']=bank+pos.net
pos['risk_if_paid_pct']=100*pos.cost/bank
pos['cap_relaxed_stress_end']=bank+pos.stress
pos.to_csv('private_paths.csv',index=False,float_format='%.8f')
z=pd.read_csv('direct.csv').rename(columns={'net':'signed'}).join(pd.read_csv('panel.csv'))
assert (z.i==z.index).all() and len(z)==1091
spy=z[(z.name=='SPY')&(z.cp=='P')&z.status.isin(['ready','cap'])]
winner=spy[(spy.strike==520)&(spy.expiry=='2025-04-17')].iloc[0]
assert len(spy)==61 and spy.net.min()>0 and spy.live.min()==1
print('same date: higher, eligible, return',sum(spy.net>winner.net),len(spy),winner.net)
print('ex leader',spy[spy.index!=winner.name].net.median())
print('same maturity ex leader',spy[(spy.expiry=='2025-04-17')&(spy.strike!=520)].net.median())
print('sign by side',z[z.status=='ready'].assign(sign=np.sign(z.signed)).groupby(['sign','cp']).net.agg(['size','mean','median']))
cal=pd.read_csv('calendar.csv')
assert not cal.entry.duplicated().any()
t=cal[(cal.status=='ok')&(cal.cost<=bank)]
assert abs(t[t.entry=='2025-03-28'].net.item()-winner.net)<.00001
for u in [t,t[t.entry!='2025-03-28'],t[(t.exit<'2025-03-28')|(t.entry>'2025-04-10')],t[t.capped==1]]:
    print('timing',len(u),sum(u.net>0),u.net.mean(),u.net.median(),u.net.max(),u.unverified.sum())
f=pd.read_csv('filings.csv')
overlap=f[f.ISSUERTRADINGSYMBOL.isin(pd.read_csv('pairs.csv').name)]
print('SEC screened rows, forms, CIKs; candidate overlaps',len(f),f.ACCESSION_NUMBER.nunique(),f.ISSUERCIK.nunique(),len(overlap))
assert (pd.to_datetime(overlap.FILING_DATE,format='%d-%b-%Y')<'2023-06-12').all()
print('Verified opening ranking, cash paths, SPY timing and SEC screen')