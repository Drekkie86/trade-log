# AS01 | Prospective rule for retrospective pitch test
28 Dec 2026. One exploratory screen only. G0 / D-001 unchanged. No activation. Before fetching later case prices. Metadata, some tickers and dates seen. Archive has retrospective fields, mechanically dropped. No claim of external blindness.

Schwager ch 7 Capital One and Altria motivate looking for cash backing while sentiment is impaired. Retail Options Trading ch 12–16 motivate matched normal behaviour. Natenberg requires a separate valuation of the contract. Potential mispricing if investors underweight an issuer's ability to survive. Alternatives include distressed risk compensation, boilerplate, hindsight summaries, sector and survivor biases. No inference about actual solvency from a word match.

Fixed below are 44 development ideas from 2013–16 and 52 candidates from 2018–24 after 2017 embargo. US quoted or intended USD listings in the Kudithipudi Pitch Archive (Graham & Doddsville). Named inventory controls. Use newsletter year because backfilled pitch dates conflict. Long pitches are potential asymmetries, not proven skew, actual fund fills or all contest submissions. No adjustments to word list after freeze. Only distinction is tag(thesis) nonempty. Contrarian entry rationale is the book example, no separate past-return filter. Archive summaries may contain retrospective information. Check original documents separately.

At end of March after issue year to next March close use Digrin monthly adjusted USD prices converted at ECB last available monthly EURUSD. Require identity and positive monthly history for Feb issue year through entry. Exclude mismatches, wrong entities and already acquired names, report all. No use of post-entry completeness for selection. Unresolved exits bound with zero and unchanged EUR gross, no replacement. Synthetic equal euro sleeves in all selected names in each year, no leverage, fractional total return approximation. Both sides 0.5% friction plus EUR 3 each side per name, reserve exit costs. Empty cohorts stay cash. Prior exits finance subsequent sleeves at same monthly marks. Controls all eligible pitches in year, annual SPY and flat cash separately. Stress double fees and friction. No executable broker or options claim.

Primary difference in annual net portfolio returns selected minus all, equal weight over seven years including idle years. Report paired sign evidence across years, terminal wealth ratios, drawdowns and fraction of complete cases gaining at least 50% USD. To warrant follow-up require positive final over SPY, cash and all under both costs, mean >5 percentage points and one-sided exact sign p<.05 with at least 6 active years and 20 selected cases. Missing outcomes must survive both scenarios. Otherwise insufficient if underpowered or no advancement. No fee budget or trade. Only independent unused evidence with actual quotes can validate. No raw text, prices or personal bankroll in Git.
 
## Source and signal code at freeze
Split at from inventory import * into inventory.py and model.py. Run python inventory.py dev and then hold. Input pages p1.json through p15.json from https://lab.kudithipudi.org/value-investing/api/ideas?kind=pitch&direction=long&page=1 changing page. Also fetch SPY and ECB eurofxref-hist.zip.
```python
import pandas as pd,json,glob
a=pd.DataFrame([i for f in sorted(glob.glob('inputs/p*.json')) for i in json.load(open(f))['ideas']])[['id','ticker','company','thesis','pitch_date','price_at_pitch','target_price','source_url','season','issue_id','author']].drop_duplicates('id')
a['date']=pd.to_datetime(a.pitch_date,format='mixed',errors='coerce')
a['ratio']=pd.to_numeric(a.target_price,errors='coerce')/pd.to_numeric(a.price_at_pitch,errors='coerce')
b=a[a.thesis.notna() & (a.pitch_date.str.len()>=7)].sort_values(['date','id'])
if __name__=='__main__':
 print(len(a),len(b));print(b.groupby(b.date.dt.year).ratio.agg(['size','count']));print(b[['pitch_date','ticker','season','ratio','source_url']].head(3).to_string(index=False));print(b.tail(3).ticker)
a['yr']=pd.to_numeric(a.season.str.extract(r'(\d{4})$')[0])
c=a[a.thesis.notna()&a.yr.between(2007,2024)&a.ticker.str.fullmatch('[A-Z]{1,5}',na=False)].sort_values(['yr','issue_id','id'],ascending=[True,False,True]).drop_duplicates('ticker')
dev='JDA LEAP MTLQU HTZ AAP DLTR SWK YUM WNC ACTV AIG XPO P POST OMI ALLE CCL CLH ARO WRLD JBLU CDK BIN FCAU HCA GPC MGM BBBY AXL VEC ISBC ELLI RNF LNKD TEN SQBG SCHW AA ADS LYV SWKS UHAL NSP ADI'.split()
hold='FDC SPLS FLT QRVO AZO WPP JD ETSY LGF JWN DF ALGN ARMK USFD GRAF DJCO NUAN EPAM SYY VRSK TDG HBI TJX FTCH DXC RP DLB ANGI CSGP ATR PLNT CLCT IDT KKR SGMS COIN LAD PYPL VRT SSD CDW TREX HGV ESGR JBI LFCR VVV BLBD SEG IBP LMB ON'.split()
rename=dict(OMI='ORN',ADS='BFH',GRAF='EAF',FLT='CPAY',SGMS='LNW',ON='ONON',LGF='LGF-A',VEC='VVX',FCAU='STLA')
def fetch(t):
 import subprocess,os
 path='inputs/'+t+'.html'
 if not os.path.exists(path):subprocess.run(['curl','-Ls','--max-time','35','--retry','1','https://www.digrin.com/stocks/detail/'+rename.get(t,t)+'/price','-o',path])
if __name__=='__main__' and __import__('sys').argv[-1] in ('dev','hold'):
 from concurrent.futures import ThreadPoolExecutor
 with ThreadPoolExecutor(5) as pool:list(pool.map(fetch,globals()[__import__('sys').argv[-1]]))
from inventory import *
import re,datetime,os,numpy as np
def prices(t):
 path='inputs/'+t+'.html'
 if not os.path.exists(path):return {}
 s=open(path).read()
 return {datetime.datetime.strptime(d,'%B %Y').strftime('%Y-%m'):(float(a),float(p)) for d,a,p in re.findall(r'<td>(\w+ \d{4}) </td>\s+<td><span [^>]+title="([\d.]+) USD"[^\n]+\n\s*<td><span [^>]+title="([\d.]+) USD"',s)}
def look(t,y):
 p=prices(t)
 months=pd.period_range(f'{y}-02',periods=26,freq='M').astype(str)
 if not all(i in p for i in months):return [None]*4
 s=np.array([p[i] for i in months])
 return [round(100*(s[12,0]/max(s[:13,0])-1),1),round(100*(s[-1,0]/s[13,0]-1),1),s[13,1],round(100*(min(s[13:,0])/s[13,0]-1),1)]
if __name__=='__main__':
 for i in c[c.ticker.isin(dev)].itertuples():
  print(i.ticker,*look(i.ticker,int(i.yr)))
pattern=r'\b(?:cash flows?|fcf|cash generat\w*|recurring revenue\w*|net cash|cash reserves?|balance sheet\w*|liquidity|asset value\w*|buybacks?|repurchas\w*|deleverag\w*|debt reduc\w*|pay down debt|return of capital)\b'
def tag(s):return ', '.join(re.findall(pattern,s.lower().replace('-',' ')))

```