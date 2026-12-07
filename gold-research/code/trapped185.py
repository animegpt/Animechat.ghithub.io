"""#185 trapped aggressors on 11 other coins (prereg PREREGISTRATION_185_trapped_aggressors.md). DEV < 2024."""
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
        out.append(pd.DataFrame({"o": x[1].values, "h": x[2].values, "l": x[3].values, "c": x[4].values, "v": x[5].values, "tb": x[9].values},
                                index=pd.to_datetime(ts, unit="ms")))
    df = pd.concat(out).sort_index(); df = df[~df.index.duplicated()]; return df[df.index < END]


rows = []
for c in COINS:
    df = load(c); d = (2 * df.tb - df.v).values; v = df.v.values
    cd = np.concatenate([[0], np.cumsum(d)]); cv = np.concatenate([[0], np.cumsum(v)])
    inst = f"{c}USD"; lab.SPEC[inst] = dict(point=1.0, spread=0.0, swap_long=0.0)
    M = lab.Mkt(df[["o", "h", "l", "c", "v"]], inst); W = F.williams(M); W["t"] = pd.to_datetime(W.t)
    j0 = W.j0.values.astype(int); S = np.asarray(M.s); ds = S[np.searchsorted(S, j0, "right") - 1]
    for wn, a in (("D", ds), ("K3", np.maximum(ds, j0 - 3))):
        den = cv[j0] - cv[a]; Fv = np.where(den > 0, (cd[j0] - cd[a]) / np.where(den > 0, den, 1), 0.0)
        trapped = (Fv * W.side.values < 0) & (den > 0)
        for t, g, tr in zip(W.t, W.gross.values, trapped): rows.append((c, wn, t, g - SP - 2 * lab.SLIP, g - 2 * SP - 2 * lab.SLIP, tr))
    print(c, len(W), flush=True)
R = pd.DataFrame(rows, columns=["coin", "w", "t", "net", "net2", "tr"])
out = {}
for wn in ("D", "K3"):
    X = R[R.w == wn]; a, b = X[X.tr].net, X[~X.tr].net; tt = stats.ttest_ind(a, b, equal_var=False)
    p1 = float(tt.pvalue / 2 if tt.statistic > 0 else 1 - tt.pvalue / 2)
    per = {c: round(float((X[(X.coin == c) & X.tr].net.mean() - X[(X.coin == c) & ~X.tr].net.mean()) * 1e4), 1) for c in COINS}
    halves = {h: round(float((Y[Y.tr].net.mean() - Y[~Y.tr].net.mean()) * 1e4), 1) for h, Y in (("h1", X[X.t < MID]), ("h2", X[X.t >= MID]))}
    out[wn] = {"n": len(X), "frac_tr": round(float(X.tr.mean()), 2), "trapped_bp": round(float(a.mean() * 1e4), 2), "aligned_bp": round(float(b.mean() * 1e4), 2),
               "trapped2x_bp": round(float(X[X.tr].net2.mean() * 1e4), 2), "t": round(float(tt.statistic), 2), "p1": p1,
               "coins_pos": sum(v > 0 for v in per.values()), "per_coin_diff_bp": per, "halves_diff_bp": halves}
    print(wn, out[wn], flush=True)
adj = lab.holm([out[w]["p1"] for w in out])
for w, h in zip(list(out), adj):
    r = out[w]; r["holm"] = float(h)
    r["PASS"] = bool(h < 0.05 and r["coins_pos"] >= 9 and r["trapped_bp"] > 0 and r["trapped2x_bp"] > 0 and all(v > 0 for v in r["halves_diff_bp"].values()))
    print(w, "holm", round(h, 4), "PASS" if r["PASS"] else "")
json.dump(out, open(f"{lab.HERE}/results/results_185.json", "w"), indent=1, default=float)
lablog.log({"id": 185, "what": "trapped aggressors, 11 other coins", "trials_added": 2, "passes": [w for w in out if out[w]["PASS"]]})
