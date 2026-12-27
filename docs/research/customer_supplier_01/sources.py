import urllib.request as u,json,time,sys,datetime as dt
from pathlib import Path
p=Path(__file__).parent
def get(path,url):
 f=p/path
 if not f.exists():
  time.sleep(.28)
  b=u.urlopen(u.Request(url,headers={'User-Agent':'Mozilla/5.0 Christiania research'}), timeout=20).read()
  json.loads(b)
  f.write_bytes(b)
 return json.loads(f.read_bytes())
names={"WMT":104169,"HD":354950,"LOW":60667,"PG":80424,"KMB":55785,"GIS":40704,"CHD":313927,"SMG":825542,"MAS":62996,"SWK":93556}
def sec(t,c):
 def load(n):return get(n,'https://data.sec.gov/submissions/'+n)
 a=load('CIK%010d.json'%c)
 r=a['filings']['recent']
 lst=[r]+[load(f['name']) for f in a['filings']['files'] if f['filingTo']>='2015']
 events=[];annual=[]
 for b in lst:
  for i,form in enumerate(b['form']):
   d=b['filingDate'][i]
   if d<'2015' or d>'2026-03':continue
   if form=='8-K' and '2.02' in b['items'][i]:events.append([d,b['reportDate'][i],b['acceptanceDateTime'][i],b['accessionNumber'][i]])
   if form=='10-K':annual.append([d,b['accessionNumber'][i].replace('-','')+'/'+b['primaryDocument'][i]])
 print(t,a['name'],len(events),len(annual),flush=True)
 return [events,annual]
if __name__=='__main__':
 data={}
 for t,c in names.items():
  try:data[t]=sec(t,c)
  except Exception as e:print(t,e)
 (p/'filings.json').write_text(json.dumps(data))
