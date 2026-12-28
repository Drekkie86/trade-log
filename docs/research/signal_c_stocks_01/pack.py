from sc01_core import *
import base64,gzip
z=pd.read_csv(out('outcomes.csv'),float_precision='round_trip')
for k in ['ledger','accounts','analysis']:
 if k=='analysis':
  g=z['exit'].map(lambda x:D[min(idx[x]+2,len(D)-1)])
  p=z.assign(endfile=g,putpct=z.volPR,callpct=z.volCR,dist=z.distance/z.spot)
  cols='name friday signal entry exit endfile year C cheap large shock extreme big status cap top first costfirst net debit proceeds marked active stress midpoint intrinsic premiumEUR bad zero unc ret dist putpct callpct spread'.split()
  p[cols].to_csv(out('analysis.csv'),index=False,float_format='%.8f',lineterminator='\n')
 b=out(k+'.csv').read_bytes()
 p=base64.b64encode(gzip.compress(b,mtime=0))
 out(k+'.txt').write_bytes(p)
 print(k,len(p),len(b),sha(out(k+'.csv')))
print(pd.read_csv(out('accounts.csv')).round(3).to_string(index=False))
print(z.groupby('C')[['big','extreme']].agg(['size','sum','mean']).to_string())
print(z[z.status=='ready'].groupby('C')[['net','marked','intrinsic','midpoint','premiumEUR','stress','extreme','big']].mean())