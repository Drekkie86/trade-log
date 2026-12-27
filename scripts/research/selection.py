"""Private, read-only H1 attribution. Run beside the original cash.py."""
import sys,json,random,statistics as st,hashlib
from collections import defaultdict, Counter
from pathlib import Path
from cash import prepare,replay

P=Path(sys.argv[1])
settings=json.loads(Path(sys.argv[2]).read_text())
start=settings['cash_usd']
fx=settings['usd_per_eur']
rows=json.loads((P/'events.json').read_text())
assert len(rows)==4101
print('input',hashlib.sha256((P/'events.json').read_bytes()).hexdigest())
full=prepare(rows)
ex=prepare([z for z in rows if z['symbol']!='TSLA'])
day='2024-06-21'
key=lambda z:(z['spread'],-z['volume'],z['symbol'])
def stats(s,boot=True):
    data=[]
    for t,opts,b in s:
        if len(opts)<2:continue
        opts=sorted(opts,key=key)
        assert b==opts[0]
        def vec(z):
            return [z.get('pnl',0),z.get('wide',0),int(z['status']=='fill'),
                    z.get('pnl',0)/z.get('cost',1)]
        x=vec(b)
        m=[st.mean(a) for a in zip(*map(vec,opts))]
        data.append((t[:4]+'Q'+str((int(t[5:7])-1)//3+1),x,m,x[0]-m[0],x[0]-vec(opts[1])[0]))
    n=len(data)
    blocks=defaultdict(list)
    for q,x,m,d,_ in data: blocks[q].append(d)
    print('n',n,'pnl,wide,fill,roi',[[round(st.mean(a),5) for a in zip(*(r[k] for r in data))] for k in (1,2)])
    print('uplift,vs second',*[round(st.mean(r[k] for r in data),4) for k in (3,4)],'wins,losses',sum(r[3]>0 for r in data),sum(r[3]<0 for r in data))
    if boot:
        print("qualification by quarter",{q:st.mean(x[2]-m[2] for k,x,m,_,_ in data if k==q) for q in blocks})
        print('quarters',[(q,len(v),round(st.mean(v),2)) for q,v in blocks.items()])
        rng=random.Random(271226)
        groups=[(sum(v),len(v)) for v in blocks.values()]
        sims=[]
        for _ in range(10000):
            v=rng.choices(groups,k=len(groups))
            sims.append(sum(a for a,b in v)/sum(b for a,b in v))
        sims.sort()
        print('interval',sims[250],sims[9750])
def run(s):
    v,tr,dd,c=replay(s,start,trace=True)
    print('end',round(v/fx,2),'n',len(tr),'dd',round(dd/fx,2),'last',tr[-1]['exit'], 'peak gain',max(z['pnl'] for z in tr))
    return v,tr
for name,s in [('full',full),('ex',ex)]:
    print(name)
    stats(s)
    v,tr=run(s)
    if name=='full':
        assert v==json.loads((P/'balances.json').read_text())['main']['cash']
        active=[(t,a,b) for t,a,b in s if not any(z['entry']<t<=z['exit'] for z in tr)]
        assert len(active)==48
        print('active'); stats(active,False)
        print('active minus day');stats([r for r in active if r[0]!=day],False)
    rng=random.Random(settings['seed'])
    vals=sorted(replay(s,start,rng=rng)[0] for _ in range(10000))
    if name=='full': assert vals==json.loads((P/'random.json').read_text())
    print('random above / equal / median EUR / profitable',sum(x>v for x in vals),vals.count(v),round(st.median(vals)/fx,2),sum(x>start for x in vals))
t,a,b=next(r for r in full if r[0]==day)
print('skip');run([r for r in full if r[0]!=day])
for z in sorted(a,key=key):
    print(z['symbol'],z['status'],round(z['spread']*100,3),z.get('pnl',0),end=' ')
    run([(dt,o,z if dt==day else r) for dt,o,r in full])
print('spread ties',sum(len(a)>1 and sum(z['spread']==b['spread'] for z in a)>1 for t,a,b in full))
