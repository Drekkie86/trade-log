from pathlib import Path
import pandas as pd,zipfile,io,hashlib,subprocess,re,concurrent.futures as cf,time
def extract(url):
    name=url.split('/')[-1]; f=Path(name[:6]+'.zip')
    if not f.exists():
        time.sleep(1)
        subprocess.run(['curl','-sSLf','--max-time','90','--retry','2','https://www.sec.gov'+url,'-o',str(f)],check=True)
    z=zipfile.ZipFile(f)
    def table(tag,cols):
        key=next(t for t in z.namelist() if t.split('/')[-1].upper()==tag+'.TSV')
        return pd.read_csv(z.open(key),sep='\t',usecols=cols.split(),dtype=str,keep_default_na=False,quoting=3,encoding_errors='replace')
    k='ACCESSION_NUMBER'
    d=table('DERIV_TRANS',k+' SECURITY_TITLE EXPIRATION_DATE TRANS_DATE CONV_EXERCISE_PRICE TRANS_PRICEPERSHARE TRANS_CODE TRANS_ACQUIRED_DISP_CD EQUITY_SWAP_INVOLVED')
    sub=table('SUBMISSION',k+' FILING_DATE DOCUMENT_TYPE ISSUERCIK ISSUERTRADINGSYMBOL')
    d=d[(d.TRANS_CODE=='P')&(d.TRANS_ACQUIRED_DISP_CD=='A')&d.SECURITY_TITLE.str.contains(r'\b(?:puts?|calls?)\b',case=False)]
    q=d.merge(sub[sub.DOCUMENT_TYPE=='4'],on=k)
    q=q[(pd.to_numeric(q.TRANS_PRICEPERSHARE,errors='coerce')>0)&(pd.to_numeric(q.CONV_EXERCISE_PRICE,errors='coerce')>0)&(q.EXPIRATION_DATE!='')]
    print(f,len(q),hashlib.sha256(f.read_bytes()).hexdigest(),flush=True)
    return q
if __name__=='__main__':
    links=[x for x in re.findall('href="([^"]+_form345.zip)"',Path('insider.htm').read_text()) if '2015q1'<=x.split('/')[-1][:6]<='2026q3']
    print(len(links),flush=True)
    with cf.ThreadPoolExecutor(3) as pool:
        a=pd.concat(pool.map(extract,links),ignore_index=True)
    a.to_csv('filings.csv',index=False)
    print(a.ACCESSION_NUMBER.nunique(),a.ISSUERCIK.nunique(),a.SECURITY_TITLE.value_counts().head(8))