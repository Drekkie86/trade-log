from pathlib import Path
import pandas as pd,numpy as np,sys,hashlib
base=Path(sys.argv[1])
def src(k):return base/('christiania_xm01_'+k)
def dst(k):return base/('christiania_wm01_'+k)
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
import json
seed=185
def fixed(f,h):
    assert sha(f)==h
    return pd.read_csv(f)
m=fixed(dst('monthly.csv'),'fb7538e00f67d942312edb4b9d848c56db9bfd1112d262c9d5209c9d89275b78')
w=fixed(dst('weekly.csv'),'3ebeea78bd02f66a34e91d8c35049c16bf15f3b136eb442a72321797c6b7c862')
a=fixed(src('opportunities.csv'),'7b3670073c44a987d98fe2347de48ee6da2d4c1eb0073b413fd6c482453e9a7e')
o=a.merge(m,on=['fund','month','signal'],how='left',validate='one_to_one')
assert len(o)==543 and o.hot.notna().all()
initial=float(sys.argv[2])
def replay(frame,key='net',omit=None):
    balance=peak=initial
    dd=0.
    trades=[]
    last=''
    for row in frame.sort_values('entry').to_dict('records'):
        t=row.copy()
        t['pnl']=0.
        if row['month']==omit:
            t['status']='omitted'
        elif row['status']=='ready':
            assert row['entry']>last
            value=row['stress_debit'] if key=='stressed' else row['debit']
            if value>balance:t['status']='capital'
            else:
                last=row['exit']
                t['pnl']=row[key]
                balance+=row[key]
                assert balance>=0 and row['premium']<=150.0001 and row['ask']<=150.0001
                peak=max(peak,balance)
                dd=max(dd,1-balance/peak)
        t['cash']=balance
        t['draw']=dd
        trades.append(t)
    return pd.DataFrame(trades),balance,dd
primary=o[(o.top==1)&(o.flag==1)]
iwm=o[(o.fund=='IWM')&(o.cap==1)&(o.flag==1)]
top=o[o.top==1]
frames={'full':primary,'same':primary[primary.hot>=0],'keep':primary[primary.hot==1],
        'IwFull':iwm,'IwSame':iwm[iwm.hot>=0],'IwKeep':iwm[iwm.hot==1],
        'BroadSame':top[top.hot>=0],'BroadKeep':top[top.hot==1]}
logs=[]
for k,g in frames.items():
    assert g.month.is_unique
    t,c,d=replay(g)
    tr=t[t.status=='ready']
    best=tr.loc[tr.pnl.idxmax(),'month'] if tr.pnl.max()>0 else None
    vals=[c,d*100,replay(g,'stressed')[1],replay(g,'marked')[1],replay(g,omit=best)[1],tr[tr.year<2019].pnl.sum(),tr[tr.year>=2019].pnl.sum()]
    print(k,t.status.value_counts().to_dict(),'win,years,impair,ITM,unbid',int(tr.win.sum()),tr.year.nunique(),int(tr.bad.sum()),int(tr.bad_itm.sum()),int(tr.zero_bid.sum()),'cash DD% stress mark ex-best early late',np.round(vals,2))
    t['arm']=k
    logs.append(t)
    if k=='keep':print(tr[['fund','entry','exit','report','debit','receipt','pnl','cash']].round(2).to_string(index=False))
    if k=='full':print('missing or won',tr[(tr.hot<0)|(tr.win>0)][['fund','entry','report','coverage','hot','pnl']].round(2).to_string(index=False))
    if k=='keep':print(tr[['debit','receipt','pnl']].sum())
cols=['arm','fund','month','signal','report','coverage','hot','entry','exit','status','pnl','cash','debit','receipt','bad','bad_itm','zero_bid','extreme']
alllogs=pd.concat(logs)[cols]
alllogs.to_csv(dst('ledger.csv'),index=False,float_format='%.8f',lineterminator='\n')
alllogs[alllogs.arm.isin(['full','keep','same'])].to_csv(dst('focus.csv'),index=False,float_format='%.6f',lineterminator='\n')
alllogs[alllogs.arm.isin(['full'])].to_csv(dst('detail.csv'),index=False,float_format='%.6f',lineterminator='\n')
print('ledger,detail',sha(dst('ledger.csv')),sha(dst('detail.csv')))
p=o[(o.flag==1)&(o.hot==1)&(o.extreme==1)]
print('detected',p[['fund','month','top','cap','status','ret','net']].to_string(index=False))
print('hot primary losers',o[(o.flag==1)&(o.hot==1)&(o.top==1)].groupby(['fund','status']).size())
print('missing reasons',primary[primary.hot<0].groupby(['coverage','status']).size())
print('debit and entry pricing for cases',o[(o.flag==1)&(o.hot==1)&(o.extreme==1)][['fund','month','ask','premium']])
print('all hot extreme, covered',o[(o.hot==1)&(o.extreme==1)][['fund','month','flag','cap','status','net']].round(2).to_string(index=False))
