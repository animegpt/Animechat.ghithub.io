"""#181 pre-FOMC drift (prereg PREREGISTRATION_181_pre_fomc.md). DEV < 2024."""
import os, sys, json
import numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lab, lablog, ideas170 as I

F = [pd.Timestamp(x) for x in open("/home/user/lab/raw/FOMC/fomc_dates.txt").read().split()]
P = {"P1": (pd.Timestamp("2012-01-01"), pd.Timestamp("2018-01-01")), "P2": (pd.Timestamp("2018-01-01"), pd.Timestamp("2024-01-01"))}


def bar13(M):
    """map NY date -> index of the 13:00-14:00 NY bar"""
    m = M.nyh == 13
    return pd.Series(np.flatnonzero(m), index=M.ny[m].normalize())


def trade(M, B, d, sp, kind):
    a = B.get(d - pd.offsets.BDay(1)); b = B.get(d)
    if a is None or b is None or isinstance(a, pd.Series) or isinstance(b, pd.Series): return None
    ep, xp = M.c[a], M.c[b]; g = xp / ep - 1; c = I.cost(sp, kind, ep, xp)
    return (d, g, g - c, g - 2 * c)


out = {}; rng = np.random.default_rng(5)
for mk in ("US500", "NASDAQ", "XAU"):
    M, sp, kind = I.market(mk); B = bar13(M); B = B[~B.index.duplicated()]
    rows = [r for d in F if (r := trade(M, B, d, sp, kind)) is not None]
    T = pd.DataFrame(rows, columns=["t", "gross", "net", "net2x"])
    fset = set(F) | {d - pd.offsets.BDay(1) for d in F}
    pool = [d for d in B.index if d.dayofweek <= 4 and d not in fset]
    res = {}
    for pn, (a, b) in P.items():
        X = T[(T.t >= a) & (T.t < b)]
        res[pn] = {"net": I.st(X.net), "net2x_bp": round(float(X.net2x.mean() * 1e4), 2), "gross_bp": round(float(X.gross.mean() * 1e4), 2)}
        if pn == "P1":
            pl = [d for d in pool if a <= d < b]; sims = []
            for _ in range(2000):
                ds = rng.choice(len(pl), len(X), replace=False); gs = []
                for i in ds:
                    r = trade(M, B, pl[i], sp, kind)
                    if r: gs.append(r[1])
                sims.append(np.mean(gs))
            res[pn]["p_time"] = float((np.sum(np.array(sims) >= X.gross.mean()) + 1) / 2001)
    out[mk] = res; print(mk, res, flush=True)
keys = list(out); adj = lab.holm([out[k]["P1"]["net"]["p1"] for k in keys])
for k, a in zip(keys, adj):
    r = out[k]; r["holm"] = float(a)
    r["PASS"] = bool(a < 0.05 and r["P2"]["net"]["bp"] > 0 and r["P2"]["net"]["p1"] < 0.05 and r["P1"]["p_time"] < 0.05 and r["P1"]["net2x_bp"] > 0 and r["P2"]["net2x_bp"] > 0)
    print(k, "holm", round(a, 4), "PASS" if r["PASS"] else "")
json.dump(out, open(f"{lab.HERE}/results/results_181.json", "w"), indent=1, default=float)
lablog.log({"id": 181, "what": "pre-FOMC drift", "trials_added": 3, "passes": [k for k in keys if out[k]["PASS"]]})
