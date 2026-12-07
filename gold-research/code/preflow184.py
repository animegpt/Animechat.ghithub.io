"""#184 pre-breakout taker flow filter on Williams (prereg PREREGISTRATION_184_preflow_williams.md). DEV < 2024."""
import os, sys, json
import numpy as np, pandas as pd
from scipy import stats
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lab, lablog, features149 as F
from flow183 import load, P

out = {}
for c, sp in (("BTC", 2e-4), ("ETH", 5e-4)):
    df = load(c); d = (2 * df.tb - df.v).values; v = df.v.values
    cd = np.concatenate([[0], np.cumsum(d)]); cv = np.concatenate([[0], np.cumsum(v)])
    inst = f"{c}USD"; lab.SPEC[inst] = dict(point=1.0, spread=0.0, swap_long=0.0)
    M = lab.Mkt(df[["o", "h", "l", "c", "v"]], inst); W = F.williams(M); W["t"] = pd.to_datetime(W.t)
    cw = lambda e, x: (0.5 * 6.40 / e + 0.5 * 6.40 / x if c == "BTC" else sp) + 2 * lab.SLIP
    cs = np.array([cw(e, x) for e, x in zip(W.ep, W.xp)]); W["net"] = W.gross - cs; W["net2"] = W.gross - 2 * cs
    j0 = W.j0.values.astype(int); S = np.asarray(M.s); ds = S[np.searchsorted(S, j0, "right") - 1]
    for wn, a in (("D", ds), ("K3", np.maximum(ds * 0, j0 - 3))):
        num = cd[j0] - cd[a]; den = cv[j0] - cv[a]
        Fv = np.where(den > 0, num / np.where(den > 0, den, 1), 0.0)
        keep = (Fv * W.side.values > 0) | (den <= 0)
        res = {}
        for pn, (x0, x1) in P.items():
            m = ((W.t >= x0) & (W.t < x1)).values
            k, dr = W.net.values[m & keep], W.net.values[m & ~keep]
            tt = stats.ttest_ind(k, dr, equal_var=False)
            p1 = float(tt.pvalue / 2 if tt.statistic > 0 else 1 - tt.pvalue / 2)
            res[pn] = {"n": int(m.sum()), "frac": round(float(keep[m].mean()), 2), "base_bp": round(float(W.net.values[m].mean() * 1e4), 2),
                       "kept_bp": round(float(k.mean() * 1e4), 2), "dropped_bp": round(float(dr.mean() * 1e4), 2),
                       "kept2x_bp": round(float(W.net2.values[m & keep].mean() * 1e4), 2), "t": round(float(tt.statistic), 2), "p1": p1}
        out[f"{wn}_{c}"] = res; print(wn, c, res, flush=True)
keys = list(out); adj = lab.holm([out[k]["P1"]["p1"] for k in keys])
for k, a in zip(keys, adj):
    r = out[k]; r["holm"] = float(a)
    r["PASS"] = bool(a < 0.05 and r["P2"]["p1"] < 0.05 and all(r[p]["kept_bp"] > max(0, r[p]["base_bp"]) and r[p]["frac"] >= 0.4 and r[p]["kept2x_bp"] > 0 for p in P))
    print(k, "holm", round(a, 4), "PASS" if r["PASS"] else "")
json.dump(out, open(f"{lab.HERE}/results/results_184.json", "w"), indent=1, default=float)
lablog.log({"id": 184, "what": "pre-breakout flow filter on Williams", "trials_added": 4, "passes": [k for k in keys if out[k]["PASS"]]})
