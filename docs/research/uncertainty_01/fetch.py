# U01 public downloads. Pass the private work directory as first argument.
from pathlib import Path
import pandas as pd, numpy as np, sys, json, hashlib, io
from xml.etree import ElementTree as ET
from zipfile import ZipFile
d = Path(sys.argv[1]) / 'christiania_u01_sources'

def f(ext):
    return d.with_suffix('.' + ext)
d.parent.mkdir(parents=True, exist_ok=True)
root = d
import requests, concurrent.futures as cf
urls = {'fed': 'https://www.frbsf.org/wp-content/uploads/USMPD.xlsx?2026-12-24', 'gpr': 'https://www.matteoiacoviello.com/gpr_files/data_gpr_daily_recent.dta', 'vix': 'https://cdn.cboe.com/api/global/us_indices/daily_prices/VIX_History.csv', 'spy': 'https://query1.finance.yahoo.com/v8/finance/chart/SPY?period1=725846400&period2=1798329600&interval=1d', 'fx': 'https://www.ecb.europa.eu/stats/eurofxref/eurofxref-hist.zip', 'list': 'https://api.github.com/repos/anahatsingh-ui/options-dataset-hist/contents/spy?ref=37f6c456fe1a4775c875673fb8ef907d5cd2fd66'}

def fetch(k):
    try:
        f = root.with_suffix('.' + k)
        if not f.exists():
            r = requests.get(urls[k], headers={'User-Agent': 'Mozilla/5.0'}, timeout=22)
            r.raise_for_status()
            f.write_bytes(r.content)
        print(k, f.stat().st_size, hashlib.sha256(f.read_bytes()).hexdigest())
    except Exception:
        raise
with cf.ThreadPoolExecutor(4) as pool:
    list(pool.map(fetch, urls))

# Locally cache the subset. No raw chains belong in Git.
import requests, time, concurrent.futures as cf

def pull(v):
    year = v['name'][-12:-8]
    out = f(year + '.parquet')
    if out.exists():
        return
    for trial in range(3):
        try:
            r = requests.get(v['download_url'], timeout=90)
            r.raise_for_status()
            data = r.content
            assert hashlib.sha1(b'blob ' + str(len(data)).encode() + b'\x00' + data).hexdigest() == v['sha']
            a = pd.read_parquet(io.BytesIO(data), columns=['date', 'type', 'strike', 'expiration', 'bid', 'ask', 'bid_size', 'ask_size', 'volume'], filters=[('type', '=', 'call')])
            for c in ['date', 'expiration']:
                a[c] = pd.to_datetime(a[c])
            b = a[(a.expiration - a.date).dt.days.between(1, 60)]
            assert len(b) > 1000
            b.to_parquet(out, index=False)
            print(year, len(b), b.date.nunique(), int(((b.ask_size > 0) & (b.bid_size > 0)).sum()), b.date.max().date(), flush=True)
            return
        except Exception as e:
            print(year, trial, str(e)[:75], flush=True)
            time.sleep(2)
    raise RuntimeError(year)
with cf.ThreadPoolExecutor(2) as pool:
    list(pool.map(pull, [v for v in json.loads(f('list').read_bytes()) if v['name'].startswith('options_') and v['name'].endswith('.parquet')]))
assert all((f(str(y) + '.parquet').is_file() for y in range(2008, 2026)))
