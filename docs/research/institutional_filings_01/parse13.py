from pathlib import Path
import zipfile,glob,concurrent.futures as cf,gzip,csv,io
def parse(x):
    z=zipfile.ZipFile(x)
    for section in ['SUBMISSION','SUMMARYPAGE','INFOTABLE']:
        f=next(n for n in z.namelist() if n.endswith(section+'.tsv'))
        with z.open(f) as src,gzip.open(x+'.'+section+'.gz','wb',compresslevel=2) as out:
            if section!='INFOTABLE':
                out.write(src.read())
                continue
            h=next(src).rstrip().split(b'\t')
            assert h[4]==b'CUSIP' and h[9]==b'PUTCALL'
            out.write(b'key\tcusip\tleg\tissuer\n')
            for line in src:
                if b'\tPut\t' not in line and b'\tCall\t' not in line: continue
                a=line.split(b'\t')
                if len(a)>10 and a[9] in (b'Put',b'Call') and float(a[7])>0:
                    out.write(b'\t'.join([a[0],a[4].upper().strip(),a[9],a[2].replace(b'"',b'')])+b'\n')
    print(x,flush=True)
if __name__=='__main__':
    with cf.ProcessPoolExecutor(4) as p:list(p.map(parse,sorted(glob.glob('*_form13f.zip'))))