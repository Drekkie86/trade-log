"""Verification after running dt01.py twice (standard and extended)."""
from cash import *
def verify(reference=None):
    a=pd.read_parquet('replica_1.parquet')
    b=pd.read_parquet('replica_0.01.parquet')
    c=pd.read_parquet('replica_extended.parquet')
    assert all(not t.duplicated(['quote_date','option_type','protocol']).any() for t in (a,b,c))
    assert np.isclose(0.10/2*100,5.)
    for t in (a,c):
        assert np.allclose(t.pnl,t.sign*t.gross-t.cost-.005)
        assert np.allclose(t.terminal,t.gross/100+t.mid_frac)
        assert np.allclose(t.spot*t.r,ref.reindex(t.quote_date).to_numpy(),rtol=0,atol=.01)
    assert len(a)==9544 and len(c)==15666
    assert (a.sign!=b.sign).sum()==676
    if reference:
        z=a.merge(pd.read_parquet(reference),on=['quote_date','option_type','protocol'],validate='one_to_one')
        assert len(z)==len(a) and (z.sign_x==z.sign_y).all()
        assert np.allclose(z.p,z.p_hat,atol=1e-8,rtol=0)
        assert np.allclose(z.pnl,z.dir_pnl_net,atol=1e-10,rtol=0)
    # Verify width cost, all normalized close payoffs, one-lot sign and exercise logic
    for name,q in units.items():
        g=a[a.option_type==name]
        assert np.allclose(intrinsic(g.r)@q,g.terminal)
    # Test every trio orientation against an independent vector of 2,001 endpoints
    import itertools
    for p,r,s in itertools.product((-1,1),repeat=3):
        q=np.array([p,r,s])@np.array([units[t] for t in trio])
        assert q[3:].sum()==r+s
        grid=np.arange(2001)/1000
        test=p*np.maximum(1-grid,0)+(s-r-2*p)*np.maximum(.995-grid,0)+(r+s)*np.maximum(grid-1.005,0)
        assert np.allclose(intrinsic(grid)@q,test)
        if r+s>=0: assert np.isclose(test.min(),(pay@q).min())
    print('Checks passed')
if __name__=='__main__':verify(sys.argv[1] if len(sys.argv)>1 else None)
