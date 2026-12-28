import re,urllib.request as ur,concurrent.futures,shutil,hashlib,time,zipfile,sys,json
from pathlib import Path
def download(path):
 dest=Path(path.split('/')[-1]);u='https://www.sec.gov'+path
 for i in range(3):
  try:
   if not zipfile.is_zipfile(dest):
    time.sleep(0.5+i*2)
    req=ur.Request(u,headers={'User-Agent':'Christiania public research archive (research project github.com/Drekkie86/trade-log)'})
    with ur.urlopen(req,timeout=90) as r,dest.with_suffix('.tmp').open('wb') as f:shutil.copyfileobj(r,f)
    if zipfile.is_zipfile(dest.with_suffix('.tmp')):dest.with_suffix('.tmp').replace(dest)
    else:raise ValueError(dest.with_suffix('.tmp').stat().st_size)
   with zipfile.ZipFile(dest) as z:
    print(dest,dest.stat().st_size,hashlib.sha256(dest.read_bytes()).hexdigest(),flush=True)
   return
  except Exception as e: print(dest,i,str(e)[:90],flush=True)
if __name__=='__main__':
 links=re.findall('href="([^"]+_form13f.zip)"',Path('sec.htm').read_text())
 with concurrent.futures.ThreadPoolExecutor(3) as p:list(p.map(download,links[:16]))
