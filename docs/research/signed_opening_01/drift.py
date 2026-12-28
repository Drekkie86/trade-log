from seal import *
for l in Path('SEALED.sha256').read_text().splitlines():
    h,p=l.split()
    assert h==sha(p)
q=opening('1m.csv')
a=tape(set(q.name))
e=signals(a).drop_duplicates(K+['side']).copy()
assert pd.read_csv('events.csv').exec_id.tolist()==list(e.exec_id)
ec=pd.read_csv('flow.csv')
names=set(pd.read_csv('pairs.csv').name)
b=a[(a.bid>0)&(a.ask>=a.bid)&(a.bid>=.75*a.ask-1e-9)]
nb=b.drop_duplicates(K+['ts','ask','bid']).drop_duplicates(K+['ts'],keep=False).sort_values('ts')
book={k:g[['ts','bid','ask']].values.tolist() for k,g in nb.groupby(K)}
def first(r,t,t2):
    k=tuple(r[i] for i in K)
    for when,bid,ask in book.get(k,[]):
        if t<=when<=t2:return (when,bid,ask)
    return (None,np.nan,np.nan)
def phase(r):
    for y,z in [(5,15),(30,60)]:
        cutoff=r['ts']+pd.Timedelta(minutes=z)
        r['ok'+str(y)]=cutoff<=D+pd.Timedelta(hours=16)
        t,bid,ask=first(r,r['ts']+pd.Timedelta(minutes=y),cutoff) if r['ok'+str(y)] else (None,np.nan,np.nan)
        r['mid'+str(y)]=100*((bid+ask)/(r['bid']+r['ask'])-1)
        r['net'+str(y)]=100*(bid-r['ask'])
        r['lag'+str(y)]=(t-r['ts']).total_seconds()/60 if t else np.nan
        if y==5:a0=ask
    r['delayed']=100*(bid-a0)
    return r
f=pd.DataFrame([phase(r) for r in e.to_dict('records')])
f['core']=f.name.isin(names)
f.to_csv('moves.csv',index=False)
def stats(f,col='side'):
    for c in [True,False]:
        for size in ([False,True] if col=='side' else [False]):
            y=f[f.core] if c else f
            if size:y=y[y.big]
            print('core',c,'large',size,'n',len(y))
            for h in ([5,30] if col=='side' else [55]):
                t=y[y['ok'+str(h)]]
                k='mid'+str(h)
                n='net'+str(h)
                z=t[t[k].notna()]
                print(h,t.groupby(col).size().to_dict(),z.groupby(col).agg({k:['size','mean','median'],n:['mean','median'], 'name':'nunique'}).round(2).to_dict())
                print('positive midpoint, positive net',z[z[k]>0].groupby(col).size().to_dict(),z[z[n]>0].groupby(col).size().to_dict())
                m=z.groupby(['name','cp',col])[k].mean().unstack()
                if 'B' in m and 'S' in m:
                    d=(m['B']-m['S']).dropna()
                    print('within',len(d),round(d.mean(),2))
            if col=='side':print('delayed',y.groupby(col).delayed.agg(['count','mean','median']).round(2).to_dict())
stats(f)
def delayed(r):
    t,u,v=first(r,D+pd.Timedelta('13h21m'),D+pd.Timedelta('13h36m'))
    w,b,a=first(r,D+pd.Timedelta('14h16m'),D+pd.Timedelta('14h46m'))
    return dict(name=r['name'],cp=r['cp'],side='B' if r['net']>0 else ('S' if r['net']<0 else 'Z'),ok55=True,mid55=100*((b+a)/(u+v)-1),net55=100*(b-v),near=t is not None,far=w is not None)
s=pd.DataFrame([delayed(r) for r in ec.to_dict('records')])
s['core']=s.name.isin(names)
print('snapshot',s.groupby(['core','side'])[['near','far']].sum())
s.to_csv('delay.csv',index=False)
s['which']=s.side
stats(s,'which')
for g in [q,opening('10m.csv')]:
    print('selected',g[(g.name=='SPY')&(g.cp=='P')&(g.strike==520)&(g.expiry=='2025-04-17')].to_dict('records'))
print('tape selected',book.get(('SPY','P','2025-04-17',520.0),[])[:10])
