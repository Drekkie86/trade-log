"""Offline synthetic AC-01 regression checks. No market data or network."""
import unittest
from datetime import date, timedelta
from pathlib import Path
import tempfile
import json
import ch15_stock_ac as ac


def quote(t,leg,e,k,b=3.0,a=3.1,s="AAPL"):
    return dict(symbol=s,expiration=e,right=leg,strike=k,bid=b,ask=a,bid_size=1,ask_size=1,
                volume=10,created=t,last_trade=t)


class Screen(unittest.TestCase):
    def test_ac(self):
        self.assertAlmostEqual(ac.ac([1,-1,1,-1]),-.75)
        self.assertIsNone(ac.ac([1]*252))

    def test_exits(self):
        r=quote("d","CALL","e",100)
        self.assertEqual(ac.close_leg(r,"d"),(297,"valid"))
        self.assertEqual(ac.close_leg(r,"f"),(0,"invalid"))
        self.assertEqual(ac.close_leg(dict(r,bid=0),"d"),(0,"zero"))
        self.assertEqual(ac.close_leg(dict(r,bid=.2),"d"),(0,"wide"))
        self.assertEqual(ac.close_leg(None,"d"),(0,"missing"))
        self.assertFalse(ac.valid(dict(r,bid=4),"d",100,100,"CALL"))

    def test_selection(self):
        q={(e,k,l):quote("d",l,e,k) for k in (99,101)
           for e in ("2025-02-01","2025-02-03") for l in ac.LEGS}
        self.assertEqual(ac.choose(q,"d","2025-01-03",100),("2025-02-01",99))
        q["2025-02-01",99,"PUT"]["volume"]=0
        self.assertEqual(ac.choose(q,"d","2025-01-03",100),("2025-02-01",101))

    def test_break(self):
        db=type("DB",(),{})()
        db.prices={"X":[100+(i%7)/8 for i in range(253)]}
        db.jumps={"X":{}}
        ref=ac.features(db,"X",252)
        db.prices["X"][:120]=[x*10 for x in db.prices["X"][:120]]
        db.jumps["X"][120]=10
        self.assertEqual(ref,ac.features(db,"X",252))
        db.jumps["X"][120]=None
        self.assertIsNone(ac.features(db,"X",252))

    def test_replay(self):
        db=type("DB",(),{})()
        t=date(2023,1,1)
        db.days=[str(t+timedelta(days=i)) for i in range(450) if (t+timedelta(days=i)).weekday()<5]
        db.index={d:i for i,d in enumerate(db.days)}
        db.prices={s:[100+(i%(j+2))/100 for i in range(len(db.days))] for j,s in enumerate(ac.STOCKS)}
        db.jumps={s:{} for s in ac.STOCKS}
        db.broken=lambda *args:False
        db.inv={s:ac.Counter() for s in ac.STOCKS}
        data={}
        for i in ac.cycles(db.days):
            en=i+1
            j=en+20
            e=db.days[j]
            for k in (i,en,j-1):
                data[k]={(e,100,l):quote(db.days[k],l,e,100) for l in ac.LEGS}
            first=en
        db.chain=lambda s,k:{} if s=="AAPL" and k==first else data[k]
        log=ac.replay(db)
        self.assertEqual(sum(r["status"]=="entry_reject" for r in log),1)
        fill=[z for z in log if z["status"]=="filled"][0]
        self.assertEqual(fill["cost"],626)
        self.assertEqual(fill["net"],-32)
        self.assertEqual(next(z["ret"] for z in log if z["status"]=="entry_reject"),0)
        self.assertEqual(set(z["q"] for z in log),set(range(1,6)))
        result=ac.analyze(log,"q")
        self.assertIn("insufficient",result["decision"])
        self.assertIn("reject",result["decision"])
        self.assertEqual(ac.analyze(log,"q"),result)

    def test_split_without_jump(self):
        db=object.__new__(ac.Cache)
        db.days=["2025-11-14","2025-11-17","2025-11-18"]
        db.prices={"NFLX":[100,101,102]}
        db.jumps={"NFLX":{}}
        self.assertTrue(db.broken("NFLX",0,1))
        self.assertFalse(db.broken("NFLX",1,2))

    def test_inventory(self):
        with tempfile.TemporaryDirectory() as temp:
            root=Path(temp)
            d=root/"option_eod"/"SPY"
            d.mkdir(parents=True)
            t=date(2023,6,12)
            for i in range(855): (d/(str(t+timedelta(days=i))+".json")).touch()
            (d/"2026-11-06.json").touch()
            db=ac.Cache(root)
            stocks=root/"stock_eod"
            stocks.mkdir()
            for j in (1,2):
                (stocks/("AAPL_"+str(j)+".json")).write_text(json.dumps([[db.days[0],j],[db.days[1],5]]))
            db.inventory()
            self.assertEqual(len(db.inv),47)
            self.assertEqual(db.inv["AAPL"]["conflicts"],1)
            self.assertEqual(db.inv["AAPL"]["closes"],1)
            self.assertEqual(db.inv["QQQ"]["absent"],856)


if __name__=="__main__":
    unittest.main()
