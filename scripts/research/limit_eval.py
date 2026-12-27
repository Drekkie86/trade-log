from cash import prepare,replay
from pathlib import Path
from statistics import median
import sys,json,hashlib
from spy_screen_01 import writecsv
p=Path(sys.argv[1])
q=p/'limit2'
out=p/'verified_limits'
out.mkdir(exist_ok=True)
def read(f):return json.loads(f.read_bytes())
params=read(p/'parameters.json')
fx=params['usd_per_eur']
start=params['cash_usd']
assert round(params['eur']*fx,2)==start
cap=(round(start*100)//8)/100
limit=int((cap-3)*100)//5*5
debit=limit+300
h=read(q/'hashes.json')
raw=(p/'run1/events.json').read_bytes()
assert hashlib.sha256(raw).hexdigest()=='29399bb1c7d75fc71750661bbbc91045d5234040312986ad858702eb90efa474'
assert all(h[k]==v for k,v in read(p/'run1/hashes.json').items() if k in h)
rows=read(q/'events.json')
old=json.loads(raw)
key=lambda z:(z['signal'],z['symbol'],z.get('strike'),z.get('expiry'))
assert {key(z) for z in old}=={key(z) for z in rows if z['level']==2}
for z in old:
    if z.get('cost',0)>cap:z['status']='cap'
def euro(x):return round(x/100/fx,2)
def month(t):return 12*(int(t[:4])-2024)+int(t[5:7])-1
def run(s,k,mode,m=None):
    cash=peak=round(start*100*k)
    dd=0
    end=''
    tr=[]
    for t,_,z in s:
        if m is not None and not m<=month(t)<m+12:continue
        if t<=end or cash<debit:continue
        if mode=='ask':
            if z.get('ask') is None or z['ask']*10000>limit+1e-8:continue
        elif z.get('low') is None or z['low']*10000>limit-100*int(mode!='touch')+1e-8:continue
        assert (z['ask'] if mode=='ask' else z['low']) <= limit/10000+1e-10
        end=z['exit']
        gain=round(z['wide' if mode=='wide' else 'pnl']*100)-debit
        cash+=gain
        assert cash>=0 and t<end
        peak=max(peak,cash)
        dd=max(dd,peak-cash)
        tr.append(dict(z,net=gain,balance=cash))
    return cash,tr,dd
print('limit,cost cents',limit,debit)
report=[]
for j,ex in enumerate([(),('AMD',),('TSLA',),('AMD','TSLA')]):
    orig=prepare([z for z in old if z['symbol'] not in ex])
    for k in (1,3):
        b,tr,d,_=replay(orig,round(start*k,2),trace=True)
        if k==1:assert round(b/start,3)==[10.569,3.419,10.078,2.928][j]
        print('old',j,k,round(b/fx,2),len(tr))
    for arm in ['H','control']:
        s=prepare([z for z in rows if z['symbol'] not in ex and (z['level']==2 if arm=='H' else z['level']<2 and z['clean'])])
        valid=sum(z.get('low') is not None for t,a,z in s)
        print(j,arm,valid,len(s))
        for k in (1,3):
            for mode in ['strict','touch','wide','ask']:
                b,tr,d=run(s,k,mode)
                w=[run(s,k,mode,m)[0] for m in range(22)]
                top=max(tr,key=lambda z:z['net'],default={})
                report.append(dict(ex=j,arm=arm,k=k,mode=mode,end=euro(b),n=len(tr),wins=sum(z['net']>0 for z in tr),dd=euro(d),best=top.get('symbol'),gain=euro(top.get('net',0)),median=euro(median(w)),positive=sum(x>round(start*100*k) for x in w),depleted=sum(x<debit for x in w),coverage=round(valid/len(s),4)))
                if not j and arm=='H' and tr:writecsv(out/(mode+str(k)+'.csv'),tr)
                if mode=='strict' or not j:print(mode,k,*list(report[-1].values())[4:-1])
writecsv(out/'report.csv',report)
