from sc01_core import *

def prior(r):
    t=r.name
    d=D[idx[r.signal]-1]
    if r.signal in SPL.get(t,{}):return np.nan
    spot=closes(t).get(d)
    if not spot:return np.nan
    q=chain(t,d,r.expiry) or {}
    legs=[q.get(('P',r.kp)),q.get(('C',r.kc))]
    if any(market(v,spot,'entry')!='ok' for v in legs):return np.nan
    return round(100*sum(v['ask'] for v in legs),3)
z=pd.read_csv(out('outcomes.csv'),float_precision='round_trip')
z=z[z.status=='ready'].copy()
z['before']=[prior(r) for r in z.itertuples()]
p=z[['name','friday','before','ask','premium','stress_debit','active_entry']].copy()
write(p,'ifprices')
g=z['exit'].map(lambda x:D[min(idx[x]+2,len(D)-1)])
p=z.assign(endfile=g,putpct=z.volPR,callpct=z.volCR,dist=z.distance/z.spot)
cols='name friday signal entry exit endfile year C cheap large shock extreme big status cap top first costfirst net debit proceeds marked active stress midpoint intrinsic premiumEUR bad zero unc ret dist putpct callpct spread'.split()
p[cols].to_csv(out('analysis.csv'),index=False,float_format='%.8f',lineterminator='\n')
(BASE/'days.txt').write_bytes((' '.join(x.replace('-','') for x in D)+'\n').encode())
