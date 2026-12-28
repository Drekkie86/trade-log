from pathlib import Path
import pandas as pd,numpy as np,hashlib
import io,zipfile
K=['name','cp','expiry','strike']
D=pd.Timestamp('2025-03-28')
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def unpack(tbt,oc):
    for p,h in [(tbt,'6c99e69e43d259e81bc31334574579cf9c623f5e77ff596cacf268712cd3262c'),(oc,'445cd9d658dc06028c286e09d4ac4818bd5884d7da8addd7509f3a0fa4840552')]:
        assert sha(p)==h
        q=zipfile.ZipFile(p)
        for f in q.namelist():
            if not f.endswith('.zip'):continue
            u='tbt.csv' if 'TBT' in f else ('1m.csv' if '13_16' in f else ('10m.csv' if '12_30' in f else None))
            if not u:continue
            z=zipfile.ZipFile(io.BytesIO(q.read(f)))
            Path(u).write_bytes(z.read(next(a for a in z.namelist() if a.endswith('csv'))))
def opening(path):
    v=pd.read_csv(path,low_memory=False)
    assert len(v.trade_datetime.unique())==1
    v=v[(v.series_type=='S')&v.security_type.isin([1,2])&(v.underlying==v.option_symbol)].copy()
    v['expiry']=pd.to_datetime(v.expiration_date,format='%Y%m%d').dt.strftime('%Y-%m-%d')
    for key in ['buy','sell']:
        c=[i for i in v if i.endswith('_open_'+key+'_vol') and i.startswith(('procust_','cust_100_199','cust_gt_199'))]
        assert len(c)==5 and (v[c]>=0).all().all()
        v[key]=v[c].sum(axis=1)
    v['net']=v.buy-v.sell
    v['gross']=v.buy+v.sell
    v=v.rename(columns={'underlying':'name','call_or_put':'cp','strike_price':'strike'})
    assert not v.duplicated(K).any()
    return v[K+['buy','sell','net','gross','days_to_expire']]
def tape(roots):
    a=pd.read_csv('tbt.csv',low_memory=False)
    a['ts']=pd.to_datetime(a.transact_time,format='mixed')
    a=a.rename(columns=dict(underlying='name',call_put_flag='cp',strike_price='strike',expire_date='expiry',nbbo_bid='bid',nbbo_ask='ask'))
    a=a[(a.session=='RTH')&a.ts.between(D+pd.Timedelta('9h30m'),D+pd.Timedelta('16h'))&(a.osi_root==a.name)&a.name.isin(roots)&(pd.to_datetime(a.expiry,errors='coerce')-D).dt.days.between(8,30)].copy()
    return a
def signals(a):
    s=a[(a.trade_type=='Simple Remove')&a.complex_exec_id.isna()&(a.open_close=='O')&a.capacity.isin(['Customer','ProCustomer'])&(a.bid>0)&(a.ask>=a.bid)&(a.bid>=.75*a.ask-1e-9)]
    s=s[((s.side=='B')&(s.price>=s.ask))|((s.side=='S')&(s.price<=s.bid))].copy()
    s['big']=(s['size']>=100)|(s.capacity=='ProCustomer')
    return s.sort_values(['ts','exec_id'],kind='stable')
def main():
    q=opening('1m.csv')
    roots=set(q.name)
    s=signals(tape(roots))
    e=s.drop_duplicates(K+['side'])
    e[K+['side','ts','exec_id','big']].to_csv('events.csv',index=False)
    q=q[q.days_to_expire.between(8,30)].copy()
    q.to_csv('flow.csv',index=False)
    group=s[s.side=='B'].groupby(K)['size'].sum().rename('tbt')
    old=opening('10m.csv')[K+['net']].rename(columns={'net':'early'})
    a=pd.read_csv('priors.csv').merge(q,how='left',on=K,validate='1:1').merge(old,how='left',on=K,validate='1:1').join(group,on=K)
    print('eligible',len(a),a.net.notna().sum(),'opening',sum(a.gross>0),'positive',sum(a.net>0),'negative',sum(a.net<0),'TBT',sum(a.tbt>0))
    picks=[]
    for arm,k in [('signed','net'),('unsigned','gross'),('overnight','tbt')]:
        rank=a[a[k]>0].sort_values([k,'spread','buy','name','expiry','cp','strike'],ascending=[False,True,False,True,True,True,True])
        if len(rank):picks.append(dict(arm=arm,**rank.iloc[0].to_dict()))
    a.to_csv('direct.csv',index=False)
    p=pd.read_csv('pairs.csv')
    g=q.merge(p[['name','spot']],on='name')
    h=g[g.strike.between(.9*g.spot,1.1*g.spot)].groupby(['name','cp']).net.sum().unstack()
    p=p.join(h.rename(columns={'C':'callnet','P':'putnet'}),on='name')
    p['both']=(p.callnet>0)&(p.putnet>0)
    p.to_csv('pairs_rank.csv',index=False)
    print('pair',p.reason.value_counts().to_dict(),sum(p.both))
    b=p[p.cap==1].sort_values(['spread','name'])
    c=b[b.stock==1]
    for arm,w in [('unfiltered',c),('C',c[c.C==1]),('two-sided',c[c.both]),('intersection',c[(c.C==1)&c.both]),('all48',b[b.both])]:
        print(arm,'options',len(w))
        if not len(w):continue
        row=w.iloc[0]
        picks.append(dict(arm=arm,name=row['name'],expiry='2025-04-11',cp='pair',kp=row.kp,kc=row.kc))
    u=pd.DataFrame(picks)
    print(u.to_string(index=False))
    u.to_csv('selected.csv',index=False)
    print('event counts',e.side.value_counts().to_dict(),'professional/size',e.big.sum())
    files='1m.csv 10m.csv tbt.csv priors.csv pairs.csv direct.csv pairs_rank.csv flow.csv events.csv selected.csv'.split()
    Path('SEALED.sha256').write_text(''.join(sha(k)+'  '+k+'\n' for k in files))
if __name__=='__main__':main()