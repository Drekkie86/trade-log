# Post-result scrutiny. Run from same folder as cache.py with identical arguments.
import runpy,sys,contextlib,io
from pathlib import Path
with contextlib.redirect_stdout(io.StringIO()):
    z=runpy.run_path(str(Path(__file__).with_name(Path(__file__).name.replace('audit.py','cache.py'))))
globals().update({k:v for k,v in z.items() if not k.startswith('_')})
def paidrows(a):
    rows=[]
    for r in sorted(a,key=lambda r:(r['i'],r['t'])):
        if rows and r['i']<=rows[-1]['end']:continue
        if max(r['sel'],r['cost'])<=150 and r['cost']*1.0025/1.1<=start+sum((x['paid']*.9975-x['cost']*1.0025)/1.1 for x in rows):rows.append(r)
    return rows
a=[r for r in results if r['fam']=='A' and r['g']]
pick=paidrows(a)
def balance(rows):return money(start+sum((r['paid']*.9975-r['cost']*1.0025)/1.1 for r in rows))
print('A selected detailed')
for r in sorted(a,key=lambda r:r['i']):
    i=r['i']
    t=r['t']
    s=stocks(t)
    print('+' if r in pick else '-',t,dates[i-1],r['cost'],money(r['paid']),money((s[dates[r['end']]]/s[dates[i]]-1)*100))
print('fixed path removing 1/2/3',*[balance(sorted(pick,key=lambda r:r['pnl'])[:-n]) for n in (1,2,3)])
print('exclude company')
for t in sorted(set(r['t'] for r in pick)):
    print(t,wallet([r for r in a if r['t']!=t]))
for yr in ('2023','2024','2025'):
    print(yr,wallet([r for r in a if dates[r['i']].startswith(yr)]))
print('stress same',money(start+sum(((r['stress']+r['cost']+2)*.9975-(r['cost']+2)*1.0025)/1.1 for r in pick)))

import random
rng=random.Random(196)
bank={'GS','BAC','JPM','MS'}
print('ex banks',wallet([r for r in a if r['t'] not in bank]),stats([r for r in a if r['t'] not in bank]))
func=run.__globals__
def switch(t):
    func['stock']=stocks(t)
    return func['stock']
original=func['debit']
sig={}
def trace(t,i,legs):
    cost=original(t,i,legs)
    if cost:sig[t,i]=legs
    return cost
func['debit']=trace
for r in pick:
    if r['pnl']<=0:continue
    t=r['t']
    s=switch(t)
    run(t,'verify',1,r['i']-1,r['end'])
    assert results[-1]['pnl']==r['pnl']
    leg=sig[t,r['i']][0]
    print('audit',t,leg,[(dates[i],s[dates[i]],quote(t,i,leg),chain(t,i)[leg]['last_trade'][11:16]) for i in [r['i'],r['end']]])
err=[]
for l in Path(sys.argv[4]).read_text(encoding='utf-8-sig').splitlines():
    t,d,k,e,r,actual=l.split(',')
    if d not in index:continue
    j=index[d]+int(k)
    s=switch(t)
    mov=change(s,j)
    if mov is None:continue
    if actual:err.append(abs(float(actual)-100*mov))
    if abs(mov)<=.4 and mov>change(spy,j) and float(e)>=.1 and 0<=float(r)<=100:
        run(t,'new',int(float(r)>=10),j,j+21)
print('cross audit',len(err),sum(x<=.25 for x in err),sum(x>2 for x in err))
for g in [0,1]:
    y=[r for r in results if r['fam']=='new' and r['g']==g]
    print('2026',g,dict(counts['new',g]),stats(y),wallet(y))
    print([(r['t'],dates[r['i']],r['cost'],money(r['paid'])) for r in paidrows(y)])
for t in sorted(events):
    s=switch(t)
    for r in pick:
        if t!=r['t']:run(t,'random',0,r['i']-1,r['end'])
choices=[[r for r in results if r['fam']=='random' and r['i']==p['i']] for p in pick]
print('choice counts',[len(k) for k in choices])
draws=sorted(balance([rng.choice(k) for k in choices if k]) for _ in range(10000))
print('same date balances', [draws[i] for i in [249,4999,9499,9749]],'beat or tie',sum(x>=balance(pick) for x in draws))

# Post hoc sensitivities only. Compare observed noncrossed bids vs default zero for rejected exits.
for fam in ['A','new','C','TAIL']:
    sig.clear()
    rows=paidrows([r for r in results if r['fam']==fam and r['g']])
    assert money(balance(rows))==wallet([r for r in results if r["fam"]==fam and r["g"]])[1]
    rawcash=start
    zeros=bad=0
    for r in rows:
        t=r['t']
        i=r['i']
        s=switch(t)
        run(t,'TAIL' if fam=='TAIL' else 'loose',1,i-1,r['end'])
        assert results[-1]['pnl']==r['pnl']
        legs=sig[t,i]
        for leg in legs:
            if quote(t,r['end'],leg):continue
            row=chain(t,r['end']).get(leg)
            if row and row['bid']==0:zeros+=1
            elif row and row['ask']>=row['bid']>0 and row['bid_size']>0:
                rawcash+=max(0,row['bid']*100-2)*.9975/1.1
            else:bad+=1
    print(fam,'zero bid legs',zeros,'other absent',bad,'loose bid',money(rawcash+balance(rows)-start))
# Entry activity sensitivity on the original contract, no substitutions at selection.
for cutoff in ['15:00','15:45']:
    ok=[]
    for r in a:
        t=r['t']
        switch(t)
        run(t,'activity',1,r['i']-1,r['end'])
        k=sig[t,r['i']][0]
        if chain(t,r['i'])[k]['last_trade'][11:16]>=cutoff:ok.append(r)
    print(cutoff,len(ok),wallet(ok))
