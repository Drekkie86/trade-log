from cash import prepare,replay
from pathlib import Path
import sys,json,hashlib,statistics

p=Path(sys.argv[1])
raw=(p/'run1/events.json').read_bytes()
assert hashlib.sha256(raw).hexdigest()=='29399bb1c7d75fc71750661bbbc91045d5234040312986ad858702eb90efa474'
cfg=json.loads((p/'parameters.json').read_text())
start=round(cfg['cash_usd']*100)
fx=cfg['usd_per_eur']
assert start==round(cfg['eur']*fx*100)
def run(s,cap,f):
    cash=peak=start
    dd=big=count=0
    end=''
    gains=[]
    for t,a,z in s:
        if t<=end or z['status']!='fill':continue
        cost=round(100*z['cost'])
        if cost>min(cap,cash):continue
        end=z['exit']
        gain=round(100*z[f])
        assert t<end and gain>=-cost
        cash+=gain
        peak=max(cash,peak)
        dd=max(dd,peak-cash)
        count+=1
        big+=gain>=4*cost
        gains.append((gain,z['symbol'],t))
    ref=[(t,a,dict(z,status='budget') if round(z.get('cost',0)*100)>cap else z) for t,a,z in s]
    b,tr,d,_=replay(ref,start/100,f,trace=True)
    assert (cash,count,dd)==(round(b*100),len(tr),round(d*100))
    return cash,count,big,dd,max(gains,default=None),end

for ex in [False,True]:
    s=prepare([z for z in json.loads(raw) if not ex or z['symbol']!='TSLA'])
    for cap in [15000,start//8]:
        for f in ['pnl','wide']:
            r=run(s,cap,f)
            print(ex,cap,f,r,round(r[0]/100/fx,2),round(100*r[0]/start-100,2))
        w=[run([x for x in s if m<=12*(int(x[0][:4])-2024)+int(x[0][5:7])-1<m+12],cap,'pnl') for m in range(22)]
        med=statistics.median(x[0] for x in w)
        print('medianEUR,%,below,capture,profit',round(med/100/fx,2),round(100*med/start-100,2),sum(x[0]<5000 for x in w),sum(x[2]>0 for x in w),sum(x[0]>start for x in w))
