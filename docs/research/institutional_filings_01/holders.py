import pandas as pd,numpy as np,glob,hashlib
from pathlib import Path
N="AAPL MSFT NVDA AMZN META GOOGL TSLA AMD AVGO NFLX ORCL CRM JPM BAC GS MS V MA XOM CVX UNH LLY PLTR INTC COST WMT HD CAT BA GE MU COIN".split()
K="037833100 594918104 67066G104 023135106 30303M102 02079K305 88160R101 007903107 11135F101 64110L106 68389X105 79466L302 46625H100 060505104 38141G104 617446448 92826C839 57636Q104 30231G102 166764100 91324P102 532457108 69608A108 458140100 22160K105 931142103 437076102 149123101 097023105 369604301 595112103 19260Q107".split()
assert len(set(K))==len(N)==32
def load(section):
    files=sorted(glob.glob('*.zip.'+section+'.gz'))
    assert len(files)==16
    return pd.concat([pd.read_csv(x,sep='\t',dtype=str,keep_default_na=False,quoting=3,encoding_errors='replace') for x in files],ignore_index=True)
def valid(key):
    if not key[-1].isdigit():return False
    digits=[int(v,36)*(1+i%2) for i,v in enumerate(key[:-1])]
    return (sum(x//10+x%10 for x in digits)+int(key[-1]))%10==0
assert all(map(valid,K))
def holders(wide=False):
    sub=load('SUBMISSION')
    meta=load('SUMMARYPAGE').set_index('ACCESSION_NUMBER')
    k='ACCESSION_NUMBER'
    sub['q']=pd.to_datetime(sub.PERIODOFREPORT,format='%d-%b-%Y',errors='coerce')
    sub['file']=pd.to_datetime(sub.FILING_DATE,format='%d-%b-%Y',errors='coerce')
    a=sub[(sub.SUBMISSIONTYPE=='13F-HR')&sub.q.dt.is_quarter_end & (sub.q>='2022-12-31') & (sub.q<='2026-09-30') & ((sub.file-sub.q).dt.days.between(0,50))].sort_values(['file',k]).drop_duplicates(['q','CIK']).set_index(k).join(meta)
    a=a[(a.ISCONFIDENTIALOMITTED.isin(['N',''] if wide else ['N']))&(pd.to_numeric(a.TABLEENTRYTOTAL,errors='coerce')>0)]
    opt=load('INFOTABLE')
    print('accounts and rows',len(a),len(opt))
    print(opt[opt.cusip.isin(K)].groupby('cusip').issuer.agg(lambda x:x.value_counts().index[0]).reindex(K).to_list())
    opt=opt[opt.cusip.str.fullmatch('[A-Z0-9]{9}')]
    b=opt.join(a[['CIK','q']],on='key',how='inner')
    print('matched rows',len(b))
    m=b.groupby(['q','CIK','cusip']).leg.nunique()
    reports=[]
    for q in sorted(a.q.unique())[1:]:
        r=q-pd.offsets.QuarterEnd()
        pair=set(a.loc[a.q==r,'CIK'])&set(a.loc[a.q==q,'CIK'])
        def sides(d):
            y=m.loc[d]
            return y[y.index.get_level_values(0).isin(pair)]
        x=pd.concat([sides(r).rename('old'),sides(q).rename('new')],axis=1).fillna(0)
        t=pd.DataFrame({'before':(x.old>0),'after':(x.new>0),'enter':(x.old==0)&(x.new==2),'leave':(x.old==2)&(x.new==0)}).groupby(level=1).sum()
        t['score']=(t.enter-t.leave)/t.before.clip(lower=1)
        good=(t.score>0)&(t.enter>=3)
        f=t.reindex(K,fill_value=0).copy()
        f['name']=N
        f['H']=((f.score.rank(ascending=False,method='first')<=8)&(f.score>0)&(f.enter>=3)).astype(int)
        f['cohort']=str(q.date())
        f['cut']=str((q+pd.Timedelta(days=50)).date())
        f['managers']=len(pair)
        f['universe']=(t.after>0).sum()
        f['broad']=good.sum()
        f['valid_broad']=sum(map(valid,t.index[good]))
        f['valid_universe']=sum(map(valid,t.index[t.after>0]))
        reports.append(f)
    h=pd.concat(reports)
    print(h.groupby('cohort').agg({'managers':'max','universe':'max','broad':'max','H':'sum','after':'min'}))
    h.to_csv('wide.csv' if wide else 'holders.csv',index=False,lineterminator='\n')
if __name__=='__main__':
    holders()
    holders(True)