"""#177 frozen Williams on 8 new coins (prereg PREREGISTRATION_177_crypto_williams_clean.md)"""
import os, sys, json, glob, zipfile
import numpy as np, pandas as pd
from scipy import stats
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lab, features149 as F, lablog

COINS = ["BNB", "DOGE", "ADA", "LINK", "DOT", "AVAX", "BCH", "TRX"]; SP = 8e-4


def load(c):
    out = []
    for f in sorted(glob.glob(f"{lab.RAW}/CRYPTO_{c}/*.zip")):
        z = zipfile.ZipFile(f); x = pd.read_csv(z.open(z.namelist()[0]), header=None)
        ts = x[0].astype(np.int64); ts = np.where(ts > 1e14, ts // 1000, ts)
        out.append(pd.DataFrame({"o": x[1].values, "h": x[2].values, "l": x[3].values, "c": x[4].values, "v": x[5].values}, index=pd.to_datetime(ts, unit="ms")))
    df = pd.concat(out).sort_index(); return df[~df.index.duplicated()]


def williams_net(c, sp):
    df = load(c) if c not in ("BTC", "ETH") else (lab.load_btc() if c == "BTC" else load("ETH"))
    inst = f"{c}USD"; lab.SPEC[inst] = dict(point=1.0, spread=0.0, swap_long=0.0)
    M = lab.Mkt(df, inst); T = F.williams(M); T["t"] = pd.to_datetime(T.t)
    T["net"] = T.gross - sp - 2 * lab.SLIP; T["net2x"] = T.gross - 2 * sp - 2 * lab.SLIP
    return T


if __name__ == "__main__":
    res = {}; pv = []; allT = {}
    for c in COINS:
        T = williams_net(c, SP); allT[c] = T
        a, b = T.t.min(), T.t.max(); mid = a + (b - a) / 2; r = {"from": str(a.date())}
        for pn, m in (("all", np.ones(len(T), bool)), ("half1", (T.t < mid).values), ("half2", (T.t >= mid).values)):
            x = T.net.values[m]; t = lab.tstat(x)
            r[pn] = {"n": int(m.sum()), "gross_bp": round(float(T.gross.values[m].mean() * 1e4), 2), "net_bp": round(float(x.mean() * 1e4), 2),
                     "t": round(t, 2), "p1": float(stats.t.sf(t, len(x) - 1)), "net2x_bp": round(float(T.net2x.values[m].mean() * 1e4), 2)}
        res[c] = r; pv.append(r["all"]["p1"])
        print(c, r["from"], r["all"], "| h1", r["half1"]["net_bp"], "h2", r["half2"]["net_bp"], flush=True)
    adj = lab.holm(pv); n_ok = 0
    for (c, r), h in zip(res.items(), adj):
        r["holm"] = float(h); r["confirms"] = bool(h < 0.05 and r["half1"]["net_bp"] > 0 and r["half2"]["net_bp"] > 0); n_ok += r["confirms"]
    verdict = "crypto Williams is real" if n_ok >= 3 else ("weak" if n_ok else "BTC/ETH only")
    print({c: (round(r["holm"], 4), r["confirms"]) for c, r in res.items()}, "->", verdict)
    # information: equal-weight basket of 10 coins (BTC 6.40$ ~ 2bp -> use 2bp, ETH 5bp)
    allT["BTC"] = williams_net("BTC", 2e-4); allT["ETH"] = williams_net("ETH", 5e-4)
    mon = pd.DataFrame({c: T.groupby(T.t.dt.to_period("M")).net.sum() for c, T in allT.items()})
    mon = mon[mon.index >= pd.Period("2018-01", "M")]
    bk = mon.mean(axis=1, skipna=True)
    res["basket10"] = {"months": len(bk), "sharpe": round(float(bk.mean() / bk.std() * np.sqrt(12)), 2), "t": round(lab.tstat(bk.values), 2),
                       "sharpe_2024plus": round(float(bk[bk.index >= pd.Period("2024-01", "M")].mean() / bk[bk.index >= pd.Period("2024-01", "M")].std() * np.sqrt(12)), 2)}
    print("basket10", res["basket10"])
    json.dump({"coins": res, "n_confirm": n_ok, "verdict": verdict}, open(f"{lab.HERE}/results/results_177_crypto.json", "w"), indent=1, default=float)
    lablog.log({"id": 177, "what": "Williams on 8 new coins", "trials_added": 8, "verdict": verdict, "n_confirm": n_ok, "basket10": res["basket10"]})
