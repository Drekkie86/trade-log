from sources import *
import csv,statistics as st,random,collections,math
from statistics import mean
def table(n):return list(csv.DictReader((p/n).open(encoding='utf-8-sig')))
def write(n,a):
 with (p/n).open('w',newline='') as f:
  w=csv.DictWriter(f,fieldnames=list(a[0]));w.writeheader();w.writerows(a)
secdata=json.loads((p/'filings.json').read_text())
links=table('links.csv')
px={}
for t in list(names)+['XLP','XLY']:
 a=json.loads((p/(t+'.json')).read_text())['chart']['result'][0]
 v=a['indicators']['quote'][0];adj=a['indicators']['adjclose'][0]['adjclose']
 px[t]={dt.datetime.fromtimestamp(b,dt.timezone.utc).date().isoformat():(o*z/c,z) for b,o,c,z in zip(a['timestamp'],v['open'],v['close'],adj) if o and c and z}
days=sorted(px['XLP'])
def sector(t):return 'XLP' if t in ['WMT','PG','GIS','KMB','CHD'] else 'XLY'
def avg(a):return mean(a) if a else None
events=[];detail=[];matrix=[]
for r in table('guidance.csv'):
 c=r['customer'];ym=r['year']+'-'+r['month'].zfill(2)
 (d,rd,stamp,acc),=[x for x in secdata[c][0] if x[0][:7]==ym]
 assert (d==rd or d in ("2018-08-22","2025-11-20")) and stamp[:10]==d and stamp[11:16]<'20:00',(d,rd,stamp)
 i=days.index(d);entry,end=days[i+1],days[i+5]
 def react(t):return 100*(px[t][d][1]/px[t][days[i-1]][1]-1)
 def ret(t):return 100*(px[t][end][1]/px[t][entry][0]-1)
 move=react(c)-react(sector(c))
 baskets={};buckets=[[],[]];nets=[];ctrl=[]
 for t in list(names)[3:]:
  if any(d<=x[0]<=end or d<=x[1]<=end for x in secdata[t][0]):continue
  if any(entry not in px[s] or end not in px[s] for s in [t,sector(t)]):continue
  net=ret(t)-.20;excess=net-ret(sector(t))
  if sector(t)!=sector(c) and t!='SMG':ctrl.append(excess)
  vintage=max(x[0] for x in secdata[t][1] if x[0]<d)
  if (dt.date.fromisoformat(d)-dt.date.fromisoformat(vintage)).days>450:continue
  for x in links:
   if x['supplier']!=t or x['filed']!=vintage:continue
   baskets.setdefault(x['customer'],[]).append(excess)
   if x['customer']==c:
    nets.append(net)
    if x['basis']=='consolidated':buckets[int(float(x['percent'])>=20)].append(excess)
    detail.append(dict(event=d,customer=c,supplier=t,vintage=vintage,weight=x['percent'],basis=x['basis'],entry=entry,end=end,net=net,excess=excess))
 if not nets:continue
 events.append(dict(date=d,customer=c,accession=acc,accepted=stamp,entry=entry,end=end,change=r['change'],move=move,proxy='up' if move>=2 else 'flat' if abs(move)<=1 else 'other',n=len(nets),net=mean(nets),excess=mean(baskets[c]),control=avg(ctrl),low=avg(buckets[0]),high=avg(buckets[1])))
 matrix.append({s:mean(v) for s,v in baskets.items()})
write('panel.csv',detail);write('events.csv',events)
def fmt(v):return round(v,3) if v!=None else None
print('sample',len(events),len(detail),collections.Counter(x['change'] for x in events))
for col in ['change','proxy']:
 a=[r for r in events if r[col]=='up']
 by=collections.defaultdict(list)
 for r in a:by[r['date'][:7]].append(r['excess'])
 rng=random.Random(271226)
 b=list(by.values())
 boot=sorted(mean(x for block in rng.choices(b,k=len(b)) for x in block) for i in range(10000))
 def report(label,a):
  print(label,len(a),sum(x['n'] for x in a),sum(x['excess']>0 for x in a),*[fmt(avg([x[k] for x in a if x[k]!=None])) for k in ['net','excess','control','low','high']])
 report(col,a)
 print('quarters',len(b),fmt(boot[250]),fmt(boot[9750]))
 for c in ['WMT','HD','LOW']:report(c,[r for r in a if r['customer']==c])
 report('flat',[r for r in events if r[col]=='flat'])
 report('early',[r for r in a if r['date']<'2022'])
 report('late',[r for r in a if r['date']>='2022'])
 perm=[];rng=random.Random(271226)
 labels=[r['customer'] for r in a];m=[v for r,v in zip(events,matrix) if r[col]=='up']
 for _ in range(10000):
  rng.shuffle(labels);perm.append(mean(v[t] for v,t in zip(m,labels) if t in v))
 print('placebo mean, fraction >= observed',fmt(mean(perm)),fmt(sum(x>=mean(r['excess'] for r in a) for x in perm)/10000))
 if col=='change':print([(r['date'],r['customer'],fmt(r['excess'])) for r in a])
