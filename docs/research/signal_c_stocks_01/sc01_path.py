from sc01_core import *
assert sha(out('outcomes.csv'))=='7439b5ef6ab48a44a3b4b98978f5357f4aaca80022d5a7f377e633bfa69f7640'
z=pd.read_csv(out('outcomes.csv'),float_precision='round_trip')
def detail(t):
 i,x,y,j=map(idx.get,[t.signal,t.entry,t.exit,t.last])
 p=closes(t.name)
 v=np.array([p[d] for d in D[x:y+1]])
 assert v[0]==t.sx and v[-1]==t.sy
 assert (abs(v[-1]-v[0])>=2*t.distance)==bool(t.extreme)
 w=hist(t.name,i,60)
 if w:assert t.cheap==int(t.distance/t.spot<=np.std(w,ddof=1)*np.sqrt((j-i)*2/np.pi))
 return [abs(t.sx/t.spot-1)*100, int(abs(t.sy-t.spot)>=2*t.distance),int(np.abs(v-v[0]).max()>=2*t.distance),np.sqrt(np.square(np.diff(np.log(v))).sum())*100]
z[['lag','fromSignal','ever','rss']]=[detail(t) for t in z.itertuples()]
for g in [z,z[z.status=='ready']]:
 print(g.groupby('C')[['lag','fromSignal','ever','rss','extreme']].mean().round(5).to_string())
 print(g.groupby('C')[['fromSignal','ever','extreme']].sum())
print('mean signal ask and change',z[z.status=='ready'].groupby('C')[['ask','premium','active_entry']].mean())
print('days',z.signal.min(),z['exit'].max())
print('zero close',z.groupby('C').size())
print('last updated',len(D))