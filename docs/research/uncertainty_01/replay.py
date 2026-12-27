# U01. Run offline with private work directory and private initial capital as arguments.
from pathlib import Path
import pandas as pd, numpy as np, sys, json, hashlib, io
from xml.etree import ElementTree as ET
from zipfile import ZipFile
d = Path(sys.argv[1]) / 'christiania_u01_sources'

def f(ext):
    return d.with_suffix('.' + ext)
from scipy.stats import norm
a = json.loads(f('spy').read_bytes())['chart']['result'][0]
dates = pd.to_datetime(a['timestamp'], unit='s').normalize()
spot = pd.Series(a['indicators']['quote'][0]['close'], index=dates)
adj = pd.Series(a['indicators']['adjclose'][0]['adjclose'], index=dates)
assert dates.is_unique and dates.is_monotonic_increasing and adj.notna().all()
raw = pd.read_csv(f('vix'), parse_dates=['DATE'], date_format='%m/%d/%Y').set_index('DATE').CLOSE
v = raw.reindex(dates)
print('VIX gaps', dates[v.isna()][:10], v.isna().sum())
g = pd.read_stata(f('gpr')).set_index('date').GPRD.astype(float).rolling(7).mean()
assert (g.index.to_series().diff().dropna() == pd.Timedelta(days=1)).all()

def date(i):
    return dates[int(i)].strftime('%Y-%m-%d') if pd.notna(i) else ''

def ix(t):
    return int(dates.searchsorted(t))

def avail(k, t):
    if k == 'G':
        t = t + pd.Timedelta(days=7 + -t.weekday() % 7)
    return ix(t)
end = pd.Timestamp('2025-12-31')
events = []

def add(k, t, y, label):
    i = avail(k, t)
    j = avail(k, y)
    events.append(dict(family=k, onset=str(t.date()), classification=str(y.date()), status=label, start=i, decision=j, relief=j if label == 'relief' else np.nan))
for k, x, n, lock in [('V', v, 20, 42), ('G', g, 30, 60)]:
    if k == 'G':
        history = x.shift().rolling(1825)
        upper = history.quantile(0.975)
        lower = history.quantile(0.75)
        shock = (x > upper).where(upper.notna())
    else:
        shock = (x >= 30).where(x.notna())
    starts = (shock == True) & (shock.shift().rolling(20).sum() == 0)
    last = -lock
    for i in np.flatnonzero(starts):
        t = x.index[i]
        if t < dates[0] or t > end or i - last < lock:
            continue
        last = i
        path = x.iloc[i + 1:i + n + 1]
        assert len(path) == n and path.notna().all()
        hits = path <= (25 if k == 'V' else lower.iloc[i])
        resolved = hits[hits & hits.shift(fill_value=False)]
        if len(resolved):
            add(k, t, resolved.index[0], 'relief')
        else:
            add(k, t, path.index[-1], 'escalated' if path.iloc[-1] >= x.iloc[i] else 'persistent')
with ZipFile(f('fed')) as z:
    rows = ET.fromstring(z.read('xl/worksheets/sheet2.xml')).findall('.//{*}row')[1:]
for row in rows:
    cells = {''.join((i for i in c.get('r') if i.isalpha())): ''.join(c.itertext()) for c in row}
    if not cells.get('A'):
        continue
    t = pd.Timestamp('1899-12-30') + pd.to_timedelta(float(cells['A']), unit='D')
    if t <= dates[0] or t > end or float(cells['D']) != 0 or (not v.iloc[ix(t) - 1] >= 20):
        continue
    surprise = round(float(cells.get('F') or 'nan'), 10)
    add('F', t, t, 'missing' if np.isnan(surprise) else 'relief' if surprise < -0.01 else 'adverse' if surprise > 0.01 else 'neutral')
e = pd.DataFrame(events).sort_values(['onset', 'family']).reset_index(drop=True)
assert not e.duplicated(['family', 'onset']).any()
print(pd.crosstab(e.family, e.status))
e.to_csv(f('inventory'), index=False)
print('events', hashlib.sha256(f('inventory').read_bytes()).hexdigest())
print('stress', e[e.family == 'V'][['onset', 'classification', 'status']].to_string(index=False))

# Delayed returns and deterministic matches
e = pd.read_csv(f('inventory'))
e['control'] = np.nan
X = np.column_stack([v / 5, adj.pct_change(5) / 0.03, (adj / adj.rolling(63).max() - 1) / 0.05])
n = len(dates)
indices = np.arange(n)

def ret(i):
    if pd.isna(i):
        return np.nan
    i = int(i)
    return 100 * (adj.iloc[i + 21] / adj.iloc[i + 1] - 1)

def ci(sub):
    d = sub.diff_pp
    y = sub.groupby('year').diff_pp.agg(['sum', 'count']).to_numpy()
    boot = y[np.random.default_rng(185).integers(len(y), size=(10000, len(y)))].sum(axis=1)
    lo = np.percentile(boot[:, 0] / boot[:, 1], [0.83333333, 2.5, 97.5, 99.16666667])
    power = (norm.ppf(1 - 0.05 / 6) + norm.ppf(0.8)) * d.std()
    print('pairs,years,mu,intervals,mde,n', len(d), len(y), round(d.mean(), 4), lo.round(3), round(power / np.sqrt(len(d)), 2), int(np.ceil(power ** 2)))
for k, a in e[e.relief.notna()].groupby('family'):
    ids = a.relief.astype(int).values
    ok = (indices < n - 21) & np.isfinite(X).all(axis=1)
    for z in ids:
        ok &= abs(indices - z) >= 21
    for m, row in a.iterrows():
        j = int(row.relief)
        cand = np.flatnonzero(ok & (dates.year == dates[j].year) & (abs(indices - j) >= 25))
        if len(cand) and np.isfinite(X[j]).all():
            e.loc[m, 'control'] = cand[np.argmin(((X[cand] - X[j]) ** 2).sum(axis=1))]
for c in ['start', 'relief', 'control']:
    e[c + '_pct'] = e[c].apply(ret)
e['year'] = e.decision.apply(lambda i: dates[int(i)].year)
e['diff_pp'] = e.relief_pct - e.control_pct
e['before_pct'] = e.apply(lambda r: 100 * (adj.iloc[int(r.decision + 1)] / adj.iloc[int(r.start + 1)] - 1), axis=1)
e['jump_pct'] = e.apply(lambda r: 100 * (adj.iloc[int(r.decision + 1)] / adj.iloc[int(r.start - 1)] - 1), axis=1)
for k, frame in e.groupby('family'):
    sub = frame.dropna(subset=['diff_pp'])
    print(k, 'total,relief,matched,matchdates,all-onset,wait', len(frame), frame.relief.count(), len(sub), sub.control.nunique(), frame.start_pct.mean(), frame.relief_pct.fillna(0).mean())
    print('relief v comp; before from first possible; from previous', sub[['relief_pct', 'control_pct', 'before_pct', 'jump_pct']].mean().round(4).to_list())
    print('positive, +10% counts', [(int((sub[c] > 0).sum()), int((sub[c] >= 10).sum())) for c in ['relief_pct', 'control_pct']])
    ci(sub)
    print('periods', [(len(s), round(s.diff_pp.mean(), 3)) for s in [sub[sub.year < 2017], sub[sub.year >= 2017]]])
    print('onset by hindsight status', frame.groupby('status').start_pct.agg(['mean', 'count']).round(2).to_dict())
    print('best diff, worst diff,exbest', sub.diff_pp.max(), sub.diff_pp.min(), sub.drop(sub.diff_pp.idxmax()).diff_pp.mean())
e.to_csv(f('signals'), index=False)
pub = e.copy()
for c in ['start', 'decision', 'relief', 'control']:
    pub[c] = e[c].apply(date)
pub = pub.drop(columns=['year', 'relief'])
pub.to_csv(f('public'), index=False, float_format='%.4f', lineterminator='\n')
print('same date cluster', len(e.dropna(subset=['relief'])), e.relief.nunique())
print(pub[pub.family == 'G'][['onset', 'classification', 'status', 'decision']].to_string(index=False))

# Falsification after seeing the underlying contrasts
e = pd.read_csv(f('signals'))
X = np.column_stack([v / 5, adj.pct_change(5) / 0.03, (adj / adj.rolling(63).max() - 1) / 0.05])
n = len(dates)
indices = np.arange(n)
s = e[e.family == 'F'].copy()
s['yes'] = s.status == 'relief'
p = s[s.yes].copy()
other = s[~s.yes]

def means(sub):
    return (round(sub.start_pct.mean(), 4), int((sub.start_pct >= 10).sum()), len(sub))
print('target and others', means(p), means(other))
for early in [True, False]:
    print('early?', early, means(p[(p.year < 2017) == early]), means(other[(other.year < 2017) == early]))
yrs = []
rng = np.random.default_rng(185)
sim = np.zeros(10000)
for k, frame in s.groupby('year'):
    a = frame.start_pct.values
    m = int(frame.yes.sum())
    yrs.append([frame.loc[frame.yes, 'start_pct'].sum(), m, frame.loc[~frame.yes, 'start_pct'].sum(), len(a) - m])
    sim += a[rng.random((len(sim), len(a))).argsort(axis=1)[:, :m]].sum(axis=1)
obs = p.start_pct.sum()
print('perm', ((sim >= obs - 1e-10).sum() + 1) / 10001)
b = np.array(yrs)[np.random.default_rng(185).integers(len(yrs), size=(10000, len(yrs)))].sum(axis=1)
print('contrast', p.start_pct.mean() - other.start_pct.mean(), np.percentile(b[:, 0] / b[:, 1] - b[:, 2] / b[:, 3], [2.5, 97.5]))
for k, group in e[e.relief.notna()].groupby('family'):
    ids = group.relief.astype(int).values
    effect = []
    for i in ids:
        ok = (indices < n - 21) & np.isfinite(X).all(axis=1) & (dates.year == dates[i].year) & (abs(indices - i) >= 25)
        order = np.argsort(((X - X[i]) ** 2).sum(axis=1), kind='stable')
        anymatch = order[ok[order]]
        for z in ids:
            ok &= abs(indices - z) >= 21
        match = order[ok[order]]

        def r(j):
            return (adj.iloc[j + 21] / adj.iloc[j + 1] - 1) * 100
        effect.append([r(i) - r(match[0]), r(i) - np.mean([r(j) for j in match[:5]]), r(i) - r(anymatch[0]), np.linalg.norm(X[i] - X[match[0]])])
    print('original,5,any,mean_distance', k, np.mean(effect, axis=0))
print(p[['onset', 'relief_pct', 'control_pct', 'diff_pp']].round(1).to_string(index=False))

# Combine the date sets for efficient quote loading only
e = pd.read_csv(f('signals'))
with ZipFile(f('fx')) as z:
    fx = pd.read_csv(z.open('eurofxref-hist.csv'), parse_dates=['Date']).set_index('Date').USD.sort_index().reindex(dates, method='ffill')
assert fx[dates.year >= 2008].between(0.7, 1.8).all()
gov = pd.read_csv(io.StringIO('kind,start,law\nfunding,1995-11-14,1995-11-19\nfunding,1995-12-16,1996-01-06\nfunding,2013-10-01,2013-10-17\nfunding,2018-01-20,2018-01-22\nfunding,2018-12-22,2019-01-25\nfunding,2025-10-01,2025-11-12\ndebt,2012-12-31,2013-02-04\ndebt,2013-05-20,2013-10-17\ndebt,2014-02-10,2014-02-15\ndebt,2015-03-16,2015-11-02\ndebt,2017-03-16,2017-09-08\ndebt,2017-12-11,2018-02-09\ndebt,2019-03-04,2019-08-02\ndebt,2021-08-02,2021-12-16\ndebt,2023-01-19,2023-06-03\ndebt,2025-01-21,2025-07-04'), parse_dates=['start', 'law'])
gov['onset'] = gov.start.dt.strftime('%Y-%m-%d')
gov['start'] = gov.start.apply(ix)
gov['relief'] = gov.law.apply(ix)
gov['sessions'] = gov.relief - gov.start
gov['timing'] = np.where(gov.sessions <= 20, 'timely', 'late')
gov['family'] = 'X'
gov['control'] = np.nan
X = np.column_stack([v / 5, adj.pct_change(5) / 0.03, (adj / adj.rolling(63).max() - 1) / 0.05])
n = len(dates)
indices = np.arange(n)

def ret(i):
    i = int(i)
    return 100 * (adj.iloc[i + 21] / adj.iloc[i + 1] - 1)
ok = (indices < n - 21) & np.isfinite(X).all(axis=1)
for z in gov.relief:
    ok &= abs(indices - z) >= 21
for m, row in gov.iterrows():
    j = int(row.relief)
    cand = np.flatnonzero(ok & (dates.year == dates[j].year) & (abs(indices - j) >= 25))
    assert len(cand) and np.isfinite(X[j]).all()
    gov.loc[m, 'control'] = cand[np.argmin(((X[cand] - X[j]) ** 2).sum(axis=1))]
for c in ['start', 'relief', 'control']:
    gov[c + '_pct'] = gov[c].apply(ret)
gov['missed_pct'] = [100 * (adj.iloc[j + 1] / adj.iloc[i + 1] - 1) for i, j in zip(gov.start, gov.relief)]
out = gov.copy()
for c in ['start', 'relief', 'control']:
    out[c] = gov[c].apply(date)
out.to_csv(f('laws'), index=False, float_format='%.4f', lineterminator='\n')
print(out[['kind', 'law', 'timing', 'relief_pct', 'control_pct']].round(2).to_string(index=False))
u = gov.drop_duplicates('relief')
print('timing', gov.timing.value_counts().to_dict(), 'unique', len(u), 'mean/control,losers', u.relief_pct.mean(), u.control_pct.mean(), (u.relief_pct < 0).sum())
orig = e.copy()
e = pd.concat([e, gov], ignore_index=True)

def covered(i):
    return dates[int(i) + 1].year >= 2008 and dates[int(i) + 21].year <= 2025
signals = sorted({int(j) for c in ['relief', 'start', 'control'] for j in e[c].dropna() if covered(j)})
needed = set((dates[i + j] for i in signals for j in [0, 1, 21]))
frames = []
for year in range(2008, 2026):
    a = pd.read_parquet(f(str(year) + '.parquet'))
    frames.append(a[a.date.isin(needed)].copy())
q = pd.concat(frames, ignore_index=True)
print('Signals', len(signals), 'missing', sorted(needed - set(q.date)))
q['spot'] = q.date.map(spot)
q['good'] = (q.bid > 0) & (q.ask >= q.bid) & (q.volume > 0) & (q.ask - q.bid <= 0.25 * q.ask + 1e-10) & (q.bid <= q.spot) & (q.ask + 1e-06 >= q.spot - q.strike) & ~q.duplicated(['date', 'expiration', 'strike'], keep=False)
q['sizeok'] = (q.ask_size > 0) & (q.bid_size > 0)
q['distance'] = (100 * q.ask - 100).abs().round(6)
by = {ix(date0): part for date0, part in q.groupby('date')}

def lookup(i, strict):
    t = dates[i + 21]
    a = by.get(i, q.iloc[:0])
    a = a[(a.expiration > t) & (a.expiration <= t + pd.Timedelta(days=14)) & a.strike.between(spot.iloc[i], 1.25 * spot.iloc[i]) & a.ask.between(0.5, 1.5)]
    a = a[a.good & (a.sizeok if strict else True)]
    if a.empty:
        return dict(result='no_pick')
    pick = a.sort_values(['expiration', 'distance', 'strike']).iloc[0]

    def leg(j):
        b = by.get(j, q.iloc[:0])
        c = b[(b.strike == pick.strike) & (b.expiration == pick.expiration) & b.good & (b.sizeok if strict else True)]
        if not len(c):
            return None
        assert len(c) == 1
        return c.iloc[0]
    entry = leg(i + 1)
    if entry is None:
        return dict(result='entry_filter')
    if entry.ask > 1.5:
        return dict(result='entry_cost')
    exitrow = leg(i + 21)
    ok = exitrow is not None
    return dict(result='quoted' if ok else 'unverified', strike=pick.strike, expiry=str(pick.expiration.date()), ask=entry.ask, bid=exitrow.bid if ok else 0.0, intrinsic=max(0, spot.iloc[i + 21] - pick.strike), itm=spot.iloc[i + 21] > pick.strike)
capital = float(sys.argv[2])

def wallet(frame, c, stress=0):
    cash = peak = capital
    dd = 0
    last = -1
    log = []
    for r in frame.dropna(subset=[c]).sort_values([c, 'family']).itertuples():
        i = int(getattr(r, c))
        if not covered(i):
            continue
        a = dict(key=r.family + '-' + r.onset, signal=date(i), entry=date(i + 1), exit=date(i + 21), yr=dates[i + 1].year, stock=round(r.start_pct if c == 'start' else getattr(r, c + '_pct'), 4))
        info = allquotes[i]
        if i + 1 <= last:
            a.update(result='overlap')
        elif info['result'] not in ['quoted', 'unverified']:
            a.update(info)
        else:
            debit = (info['ask'] * 100 + 2 + stress) * 1.0025 / fx.iloc[i + 1]
            receipt = max(0, info['bid'] * 100 - 2 - stress) * 0.9975 / fx.iloc[i + 21]
            if debit > cash:
                a.update(result='capital')
            else:
                last = i + 21
                cash += receipt - debit
                assert cash >= -1e-08
                peak = max(peak, cash)
                dd = max(dd, 1 - cash / peak)
                a.update(info, net=receipt - debit, debit=debit, cash=cash)
        log.append(a)
    z = pd.DataFrame(log)
    return (z, round(cash, 2), round(dd * 100, 2))

# Primary and comparison wallets. Keep fiscal events separate.
all_events = e
e = orig
daily = []
for strict in [True, False]:
    allquotes = {i: lookup(i, strict) for i in signals}
    for k, frame in [('all', e)] + list(e.groupby('family')) + [('others', e[(e.family == 'F') & (e.status != 'relief')])]:
        for c in ['start'] if k == 'others' else ['relief', 'control', 'start']:
            z, cash, dd = wallet(frame, c)
            if not len(z):
                continue
            net = z.get('net', pd.Series(np.nan, index=z.index, dtype=float))
            wins = net[net > 0]
            stress = wallet(frame, c, 2)[1]
            print('strict' if strict else 'loose', k, c, len(z), net.count(), len(wins), int((z.result == 'unverified').sum()), cash, dd, stress, round(cash - max([0] + list(wins)), 2), round(net[z.yr < 2017].sum(), 2), round(net[z.yr >= 2017].sum(), 2))
            if strict and k == 'all':
                print(z.result.value_counts().to_dict())
                if c == 'relief':
                    print(z[['key', 'signal', 'exit', 'result', 'stock', 'net', 'cash']].round(2).to_string(index=False))
                    print('unknown ITM', z.loc[z.result == 'unverified', 'itm'].sum(), 'premia', z.debit.sum())
                    z.to_csv(f('private'), index=False)
            if strict:
                z['arm'] = k + '_' + c
                daily.append(z[['arm', 'key', 'signal', 'entry', 'exit', 'result', 'stock']].copy())
pd.concat(daily).to_csv(f('calls'), index=False, lineterminator='\n')
e = all_events

# Fiscal extension and exit audit
allquotes = {i: lookup(i, True) for i in signals}
extra = []
for frame, c in [(u, 'relief'), (u, 'control'), (gov, 'start'), (pd.concat([orig, u], ignore_index=True), 'relief')]:
    z, cash, dd = wallet(frame, c)
    print(c, len(z), z.result.value_counts().to_dict(), cash, dd, 'stress', wallet(frame, c, 2)[1])
    if len(z) < 20:
        print(z[['key', 'signal', 'exit', 'result', 'stock', 'net']].round(2).to_string(index=False))
    extra.append(z[['key', 'signal', 'entry', 'exit', 'result', 'stock']].assign(arm='X_' + c if len(z) < 20 else 'extended'))
pd.concat(extra).to_csv(f('extra'), index=False, lineterminator='\n')
z, cash, dd = wallet(orig, 'relief')
money = 0
intr = 0
settle = 0
for r in z[z.result == 'unverified'].itertuples():
    i = ix(pd.Timestamp(r.exit))
    b = by[i]
    a = b[(b.expiration == pd.Timestamp(r.expiry)) & (b.strike == r.strike)]
    assert len(a) <= 1
    if len(a):
        w = a.iloc[0]
        print(r.exit, r.expiry, 'ITM', r.itm, 'intrinsic', round(r.intrinsic, 3), 'bid ask sizes volume', w.bid, w.ask, w.bid_size, w.ask_size, w.volume)
        if w.ask >= w.bid > 0 and w.bid <= w.spot and (w.ask >= r.intrinsic):
            money += max(0, w.bid * 100 - 2) * 0.9975 / fx.iloc[i]
    else:
        print(r.exit, 'absent')
    intr += max(0, r.intrinsic * 100 - 2) * 0.9975 / fx.iloc[i]
print('pooled zero, indicative, intrinsic', cash, cash + money, cash + intr)
print('direct ratio count', len(z), 'positive SPY filled', (z.dropna(subset=['net']).stock > 0).sum(), 'wins', (z.net > 0).sum())
print(z[z.stock > 9].to_string(index=False))
print('X costs / F grouping:')
s = orig[orig.family == 'F']
t = s.groupby(['year', s.status == 'relief']).start_pct.agg(['mean', 'count']).unstack().dropna()
df = t['mean'][True] - t['mean'][False]
w = t['count'].prod(axis=1) / t['count'].sum(axis=1)
print(pd.concat([df, w], axis=1).round(2))
print('same year F minus others mean, OLS year FE, min and max leave one year', df.mean(), np.average(df, weights=w), ((sum(df * w) - df * w) / (sum(w) - w)).min(), ((sum(df * w) - df * w) / (sum(w) - w)).max())

# Sensitivity to regime, exit and exposure
with ZipFile(f('fed')) as z:
    rows = ET.fromstring(z.read('xl/worksheets/sheet2.xml')).findall('.//{*}row')[1:]
meet = []
for row in rows:
    cells = {''.join((i for i in c.get('r') if i.isalpha())): ''.join(c.itertext()) for c in row}
    if not cells.get('A'):
        continue
    t = pd.Timestamp('1899-12-30') + pd.to_timedelta(float(cells['A']), unit='D')
    if t <= dates[0] or t > pd.Timestamp('2025-12-31') or float(cells['D']) != 0:
        continue
    i = ix(t)
    surprise = round(float(cells.get('F') or 'nan'), 10)
    if np.isnan(surprise) or pd.isna(v.iloc[i - 1]) or i < 21:
        continue
    meet.append(dict(day=t, year=t.year, yes=int(surprise < -0.01), outcome=ret(i), vol=v.iloc[i - 1], prev=adj.iloc[i - 1] / adj.iloc[i - 21] - 1, sameday=adj.iloc[i] / adj.iloc[i - 1] - 1))
m = pd.DataFrame(meet)
assert (m.vol >= 20).sum() == len(orig[orig.family == 'F'])
for label, a in [('stress', m[m.vol >= 20]), ('calm', m[m.vol < 20]), ('all', m)]:
    tab = a.groupby(['year', 'yes']).outcome.agg(['mean', 'count']).unstack().dropna()
    delta = tab['mean'][1] - tab['mean'][0]
    weights = tab['count'].prod(axis=1) / tab['count'].sum(axis=1)
    sim = np.stack([delta * weights, weights], axis=1)[np.random.default_rng(185).integers(len(tab), size=(10000, len(tab)))].sum(axis=1)
    W = a[['outcome', 'yes', 'vol', 'prev', 'sameday']]
    W = W - W.groupby(a.year).transform('mean')
    beta = np.linalg.lstsq(W.values[:, 1:], W.values[:, 0], rcond=None)[0]
    print(label, len(a), a.yes.sum(), len(tab), int((delta > 0).sum()), 'weighted,lo,hi,early,late,adjusted', np.average(delta, weights=weights), np.percentile(sim[:, 0] / sim[:, 1], [2.5, 97.5]), np.average(delta[delta.index < 2017], weights=weights[weights.index < 2017]), np.average(delta[delta.index >= 2017], weights=weights[weights.index >= 2017]), beta[0])
p = u.copy()
p['diff_pp'] = p.relief_pct - p.control_pct
p['year'] = p.relief.apply(lambda i: dates[i].year)
ci(p)
print('fiscal signs, strongest omission', p.groupby(p.year < 2017).diff_pp.mean(), p.drop(p.diff_pp.idxmax()).diff_pp.mean(), p.diff_pp.idxmax())
for k, frame in [('pool', orig), ('fiscal', u), ('extended', pd.concat([orig, u], ignore_index=True))] + list(orig.groupby('family')):
    z, cash, dd = wallet(frame, 'relief')
    balance = capital
    mark = 0
    last = -1
    conflicts = 0
    n = 0
    for r in z.dropna(subset=['net']).itertuples():
        i = ix(pd.Timestamp(r.exit))
        if r.result == 'unverified':
            a = by.get(i, q.iloc[:0])
            b = a[(a.expiration == pd.Timestamp(r.expiry)) & (a.strike == r.strike)]
            if len(b) == 1:
                mark += max(0, b.iloc[0].bid * 100 - 2) * 0.9975 / fx.iloc[i]
                n += int(b.iloc[0].bid > 0.02)
        ex = dates.searchsorted(pd.Timestamp(r.expiry), side='right') - 1
        assert ex >= i
        if ix(pd.Timestamp(r.entry)) <= last:
            conflicts += 1
        last = ex
        balance += max(0, (spot.iloc[ex] - r.strike) * 100 - 2) * 0.9975 / fx.iloc[ex] - r.debit
    last = -1
    shares = capital
    count = 0
    for i in sorted(frame.relief.dropna().astype(int)):
        if not covered(i) or i + 1 <= last:
            continue
        units = int((shares * fx.iloc[i + 1] / 1.0025 - 2) // spot.iloc[i + 1])
        if units <= 0:
            continue
        value = units * spot.iloc[i + 1]
        shares -= (value + 2) * 1.0025 / fx.iloc[i + 1]
        assert shares >= -1e-08
        shares += (value * adj.iloc[i + 21] / adj.iloc[i + 1] - 2) * 0.9975 / fx.iloc[i + 21]
        last = i + 21
        count += 1
    print(k, 'risk charge, mark, positive recoveries, expiration, collisions, share, count', cash, round(cash + mark, 2), n, round(balance, 2), conflicts, round(shares, 2), count)

# Combined Fed communications and earlier-only meetings
both = []
for sheet, col in [(2, 'F'), (4, 'G')]:
    with ZipFile(f('fed')) as z:
        rows = ET.fromstring(z.read('xl/worksheets/sheet%d.xml' % sheet)).findall('.//{*}row')[1:]
    events = []
    for row in rows:
        cells = {''.join((i for i in c.get('r') if i.isalpha())): ''.join(c.itertext()) for c in row}
        if not cells.get('A'):
            continue
        t = pd.Timestamp('1899-12-30') + pd.to_timedelta(float(cells['A']), unit='D')
        i = ix(t)
        if t <= dates[0] or i + 21 >= len(dates) or float(cells['D']) != 0 or (not v.iloc[i - 1] >= 20):
            continue
        mp2 = round(float(cells.get(col) or 'nan'), 10)
        if np.isfinite(mp2):
            events.append(dict(year=t.year, day=t, start=i, yes=int(mp2 < -0.01), outcome=ret(i), relief=i if mp2 < -0.01 else np.nan, family='F', onset=str(t.date()), relief_pct=ret(i)))
    a = pd.DataFrame(events).sort_values('day')
    print('future', sheet, a[a.year == 2026][['day', 'yes', 'outcome']].to_string(index=False))
    a = a[a.year <= 2025]
    both.append(a.set_index('day').yes)
    tab = a.groupby(['year', 'yes']).outcome.agg(['mean', 'count']).unstack().dropna()
    delta = tab['mean'][1] - tab['mean'][0]
    weights = tab['count'].prod(axis=1) / tab['count'].sum(axis=1)
    print('sheet', sheet, 'counts, within', len(a), a.yes.sum(), len(tab), np.average(delta, weights=weights))
    for window in [a, a[a.year >= 2017]]:
        print('rates', window.groupby('yes').outcome.agg(['mean', 'count']).round(4).to_dict())
    recs = []
    for r in a[a.yes == 1].itertuples():
        b = a[(a.yes == 0) & (a.start + 21 <= r.start) & (a.day >= r.day - pd.Timedelta(days=365))]
        if len(b):
            o = b.iloc[-1]
            recs.append(dict(year=r.year, prior=o.onset, diff_pp=r.outcome - o.outcome))
    b = pd.DataFrame(recs)
    print('previous', len(b), b.prior.nunique(), b.groupby('year').diff_pp.size().to_dict())
    ci(b)
    new = [i for i in a[a.yes == 1].start if covered(i)]
    missing = [dates[i + j] for i in new for j in [0, 1, 21] if i + j not in by]
    if missing:
        tmp = []
        for yr in sorted({i.year for i in missing}):
            temp = pd.read_parquet(f(str(yr) + '.parquet'))
            tmp.append(temp[temp.date.isin(missing)])
        sub = pd.concat(tmp)
        sub['spot'] = sub.date.map(spot)
        sub['good'] = (sub.bid > 0) & (sub.ask >= sub.bid) & (sub.volume > 0) & (sub.ask - sub.bid <= 0.25 * sub.ask + 1e-10) & (sub.bid <= sub.spot) & (sub.ask + 1e-06 >= sub.spot - sub.strike) & ~sub.duplicated(['date', 'expiration', 'strike'], keep=False)
        sub['sizeok'] = (sub.ask_size > 0) & (sub.bid_size > 0)
        sub['distance'] = (100 * sub.ask - 100).abs().round(6)
        by.update({ix(date0): part for date0, part in sub.groupby('date')})
    allquotes.update({i: lookup(i, True) for i in new})
    z, cash, dd = wallet(a, 'relief')
    print('cash', cash, dd, z.result.value_counts().to_dict())
panel = pd.concat(both, axis=1)
print('differences', panel[panel.iloc[:, 0] != panel.iloc[:, 1]].index.tolist())
for name, frame in [('pool', orig), ('fiscal', u), ('F', orig[orig.family == 'F'])]:
    z, cash, dd = wallet(frame, 'relief')
    nets = []
    for r in z.dropna(subset=['net']).itertuples():
        ex = dates.searchsorted(pd.Timestamp(r.expiry), side='right') - 1
        nets.append(max(0, (spot.iloc[ex] - r.strike) * 100 - 2) * 0.9975 / fx.iloc[ex] - r.debit)
    print(name, 'expiry all, ex best', capital + sum(nets), capital + sum(nets) - max(nets))

# Reconcile the original simulated ledger from dated rows and FX
private = []
for label, frame in [('Main', orig), ('Statutes', u), ('Fed', orig[orig.family == 'F'])]:
    z, ending, drawdown = wallet(frame, 'relief')
    balance = capital
    markbalance = capital
    last = None
    for r in z.itertuples():
        item = {'scenario': label, 'event': r.key, 'signal': r.signal, 'entry': r.entry, 'exit': r.exit, 'result': r.result, 'move': r.stock}
        if pd.notna(r.net):
            enter = ix(pd.Timestamp(r.entry))
            exit_i = ix(pd.Timestamp(r.exit))
            assert enter + 20 == exit_i and (last is None or enter > last)
            last = exit_i
            assert dates[enter - 1] == pd.Timestamp(r.signal)
            assert dates[exit_i] < pd.Timestamp(r.expiry) <= dates[exit_i] + pd.Timedelta(days=14)

            def same(j):
                b = by.get(j, q.iloc[:0])
                return b[(b.strike == r.strike) & (b.expiration == pd.Timestamp(r.expiry))]
            first = same(enter).iloc[0]
            onexit = same(exit_i)
            assert first.ask == r.ask
            rawbid = onexit.bid.iloc[0] if len(onexit) else 0
            amount = (100 * first.ask + 2) / (fx.iat[enter] / 1.0025)
            sale = max(rawbid * 100 - 2, 0) * (0.9975 / fx.iat[exit_i])
            assert balance >= amount
            balance -= amount
            if r.result == 'quoted':
                assert rawbid == r.bid
                balance += sale
            markbalance += sale - amount
            assert abs(balance - r.cash) < 1e-06
            item.update(outlay=amount, net=r.net, balance=balance, bid_net=sale - amount, mark=markbalance)
        private.append(item)
    assert round(balance, 2) == ending
    print('reconcile', label, round(balance, 2), round(markbalance, 2))
pd.DataFrame(private).to_csv(f('ledger'), index=False, float_format='%.4f', lineterminator='\n')
for r in orig.itertuples():
    for index, recorded in [(r.start, r.start_pct), (r.relief, r.relief_pct), (r.control, r.control_pct)]:
        if pd.notna(index):
            j = int(index)
            assert np.isclose(100 * ((adj.iloc[j + 1:j + 22].pct_change().dropna() + 1).prod() - 1), recorded)
    if pd.notna(r.relief):
        assert r.start <= r.relief and abs(r.relief - r.control) >= 25
print('all reconciliation checks passed')
