"""#187 compression filter on 11 other coins (prereg PREREGISTRATION_187_coil_crypto11.md). DEV < 2024."""
import os, sys, json, glob, zipfile
import numpy as np, pandas as pd
from scipy import stats
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lab, lablog, features149 as F

COINS = ["BNB", "DOGE", "ADA", "LINK", "DOT", "AVAX", "BCH", "TRX", "LTC", "SOL", "XRP"]; SP = 8e-4
END = pd.Timestamp("2024-01-01"); MID = pd.Timestamp("2021-01-01")


def load(c):
    out = []
    for f in sorted(glob.glob(f"{lab.RAW}/CRYPTO_{c}/*.zip")):
        z = zipfile.ZipFile(f); x = pd.read_csv(z.open(z.namelist()[0]), header=None)
        ts = x[0].astype(np.int64); ts = np.where(ts > 1e14, ts // 1000, ts)
        out.append(pd.DataFrame({"o": x[1].values, "h": x[2].values, "l": x[3].values, "c": x[4].values, "v": x[5].values}, index=pd.to_datetime(ts, unit="ms")))
    df = pd.concat(out).sort_index(); df = df[~df.index.duplicated()]; return df[df.index < END]


rows = []
for c in COINS:
    inst = f"{c}USD"; lab.SPEC[inst] = dict(point=1.0, spread=0.0, swap_long=0.0)
    M = lab.Mkt(load(c), inst); W = F.williams(M); W["t"] = pd.to_datetime(W.t)
    H, L = M.D.h.values, M.D.l.values; R = H - L; coil = np.zeros(len(R), bool)
    for d in range(8, len(R)): coil[d] = R[d - 1] <= R[d - 7:d].min() or (H[d - 1] <= H[d - 2] and L[d - 1] >= L[d - 2])
    day = np.searchsorted(np.asarray(M.s), W.j0.values.astype(int), "right") - 1
    for t, g, cl, ok in zip(W.t, W.gross.values, coil[day], day >= 8):
        if ok: rows.append((c, t, g - SP - 2 * lab.SLIP, g - 2 * SP - 2 * lab.SLIP, cl))
    print(c, flush=True)
X = pd.DataFrame(rows, columns=["coin", "t", "net", "net2", "coil"])
a, b = X[X.coil].net, X[~X.coil].net; tt = stats.ttest_ind(a, b, equal_var=False)
p1 = float(tt.pvalue / 2 if tt.statistic > 0 else 1 - tt.pvalue / 2)
per = {c: round(float((X[(X.coin == c) & X.coil].net.mean() - X[(X.coin == c) & ~X.coil].net.mean()) * 1e4), 1) for c in COINS}
halves = {h: round(float((Y[Y.coil].net.mean() - Y[~Y.coil].net.mean()) * 1e4), 1) for h, Y in (("h1", X[X.t < MID]), ("h2", X[X.t >= MID]))}
r = {"n": len(X), "frac": round(float(X.coil.mean()), 2), "coil_bp": round(float(a.mean() * 1e4), 2), "rest_bp": round(float(b.mean() * 1e4), 2),
     "coil2x_bp": round(float(X[X.coil].net2.mean() * 1e4), 2), "t": round(float(tt.statistic), 2), "p1": p1,
     "coins_pos": sum(v > 0 for v in per.values()), "per_coin": per, "halves": halves}
r["PASS"] = bool(p1 < 0.05 and r["coins_pos"] >= 9 and r["coil_bp"] > 0 and r["coil2x_bp"] > 0 and all(v > 0 for v in halves.values()))
print(r)
json.dump(r, open(f"{lab.HERE}/results/results_187.json", "w"), indent=1, default=float)
lablog.log({"id": 187, "what": "compression filter, 11 other coins", "trials_added": 1, "passes": ["coil11"] if r["PASS"] else []})
