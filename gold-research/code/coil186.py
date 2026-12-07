"""#186 compression (NR7 / inside day) filter on Williams (prereg PREREGISTRATION_186_compression_williams.md). DEV < 2024."""
import os, sys, json
import numpy as np, pandas as pd
from scipy import stats
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lab, lablog, features149 as F, ideas170 as I


def welch(a, b):
    tt = stats.ttest_ind(a, b, equal_var=False); return round(float(tt.statistic), 2), float(tt.pvalue / 2 if tt.statistic > 0 else 1 - tt.pvalue / 2)


out = {}
for mk in ("XAU", "US500", "NASDAQ", "WTI", "BTC", "ETH"):
    M, sp, kind = I.market(mk); W = F.williams(M); W["t"] = pd.to_datetime(W.t)
    H, L = M.D.h.values, M.D.l.values; R = H - L
    nr7 = np.zeros(len(R), bool); ins = np.zeros(len(R), bool)
    for d in range(8, len(R)):
        nr7[d] = R[d - 1] <= R[d - 7:d].min(); ins[d] = H[d - 1] <= H[d - 2] and L[d - 1] >= L[d - 2]
    coil = nr7 | ins
    S = np.asarray(M.s); day = np.searchsorted(S, W.j0.values.astype(int), "right") - 1
    c = np.array([I.cost(sp, kind, e, x) for e, x in zip(W.ep, W.xp)])
    W["net"] = W.gross - c; W["net2"] = W.gross - 2 * c; W["coil"] = coil[day]; W = W[day >= 8]
    res = {}
    for pn, (a, b) in I.periods(mk, M).items():
        X = W[(W.t >= a) & (W.t < b)]; k, r = X[X.coil].net.values, X[~X.coil].net.values; t, p = welch(k, r)
        res[pn] = {"n": len(X), "frac": round(float(X.coil.mean()), 2), "coil": I.st(k), "rest_bp": round(float(r.mean() * 1e4), 2),
                   "coil2x_bp": round(float(X[X.coil].net2.mean() * 1e4), 2), "t": t, "p1": p}
    out[mk] = res; print(mk, res, flush=True)
keys = list(out); adj = lab.holm([out[k]["P1"]["p1"] for k in keys])
for k, a in zip(keys, adj):
    r = out[k]; r["holm"] = float(a)
    r["PASS"] = bool(a < 0.05 and r["P2"]["p1"] < 0.05 and all(r[p]["coil"]["bp"] > 0 and r[p]["coil2x_bp"] > 0 for p in ("P1", "P2")))
    print(k, "holm", round(a, 4), "PASS" if r["PASS"] else "")
json.dump(out, open(f"{lab.HERE}/results/results_186.json", "w"), indent=1, default=float)
lablog.log({"id": 186, "what": "compression filter on Williams", "trials_added": 6, "passes": [k for k in keys if out[k]["PASS"]]})
