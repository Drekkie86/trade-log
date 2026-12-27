# Read calendar from pinned inputs described in RESULTS.md, output CSV to stdout.
import pandas as pd
from pathlib import Path
import sys
root=Path(sys.argv[1])
symbols="AAPL AMD AMZN AVGO BA BAC CAT COIN COST CRM CVX GE GOOGL GS HD INTC JPM LLY MA META MS MSFT MU NFLX NVDA ORCL PLTR TSLA UNH V WMT XOM".split()
x=pd.read_csv(root/'eps.csv',nrows=20000)
x=x[x.ticker.isin(symbols)&x.earnings_date.between('2021-01-01','2025-12-31')&x['Reported EPS'].notna()].copy()
x['time']=x['Earnings Date'].str[11:16]
x=x[(x.time<'09:30')|(x.time>='16:00')].sort_values(['ticker','earnings_date'])
for t,z in x.groupby('ticker'):
    file=root/(t+'.csv')
    r=pd.read_csv(file,index_col=0)['Adj Close'].pct_change(fill_method=None) if file.exists() else None
    dates=pd.to_datetime(z.earnings_date)
    for i,a in z.iterrows():
        if ((dates-dates[i]).dt.days.abs()<=45).sum()>1:continue
        d=a.earnings_date
        pm=int(a.time>='16:00')
        move=''
        if r is not None and d in r.index and r.index.get_loc(d)+pm<len(r):
            move=round(r.iloc[r.index.get_loc(d)+pm],8)
        print(t,d,pm,a['EPS Estimate'],a['Surprise(%)'],move,sep=',')
