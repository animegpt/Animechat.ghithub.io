"""#182 index night effect (prereg PREREGISTRATION_182_index_overnight.md). DEV < 2024."""
import os, sys, json
import numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lab, lablog, ideas170 as I

P = {"P1": (pd.Timestamp("2012-01-01"), pd.Timestamp("2018-01-01")), "P2": (pd.Timestamp("2018-01-01"), pd.Timestamp("2024-01-01"))}
out = {}; rng = np.random.default_rng(9)
for mk in ("US500", "NASDAQ"):
    M, sp, kind = I.market(mk)
    nyd = M.ny.normalize(); idx = pd.Series(np.arange(len(M.c)), index=[nyd, M.nyh])
    idx = idx[~idx.index.duplicated()]
    dates = sorted(set(nyd[(M.nyh == 15)]))
    rows = []; intra = []; spans = []
    for i, d in enumerate(dates[:-1]):
        if d.dayofweek >= 4: continue                            # skip Fri (weekend) and Sat/Sun
        nd = d + pd.Timedelta(days=1)
        a = idx.get((d, 15)); b = idx.get((nd, 8)); c0 = idx.get((nd, 9)); c1 = idx.get((nd, 15))
        if a is None or b is None or b <= a: continue
        ep, xp = M.c[a], M.c[b]; g = xp / ep - 1; c = I.cost(sp, kind, ep, xp)
        rows.append((d, g, g - c, g - 2 * c)); spans.append(b - a)
        if c0 is not None and c1 is not None and c1 > c0: intra.append((d, M.c[c1] / M.c[c0] - 1))
    T = pd.DataFrame(rows, columns=["t", "gross", "net", "net2x"]); Ti = pd.DataFrame(intra, columns=["t", "g"])
    res = {}
    for pn, (x0, x1) in P.items():
        X = T[(T.t >= x0) & (T.t < x1)]
        res[pn] = {"net": I.st(X.net), "gross_bp": round(float(X.gross.mean() * 1e4), 2), "net2x_bp": round(float(X.net2x.mean() * 1e4), 2),
                   "intraday_gross_bp": round(float(Ti[(Ti.t >= x0) & (Ti.t < x1)].g.mean() * 1e4), 2)}
        if pn == "P1":
            L = int(np.median(spans)); N = len(M.c); valid = np.flatnonzero((M.ny >= x0) & (M.ny < x1))
            sims = []
            for _ in range(2000):
                j = rng.choice(valid, len(X)); jx = np.minimum(j + L, N - 1); sims.append(np.mean(M.c[jx] / M.c[j] - 1))
            res[pn]["p_time"] = float((np.sum(np.array(sims) >= X.gross.mean()) + 1) / 2001)
    out[mk] = res; print(mk, res, flush=True)
keys = list(out); adj = lab.holm([out[k]["P1"]["net"]["p1"] for k in keys])
for k, a in zip(keys, adj):
    r = out[k]; r["holm"] = float(a)
    r["PASS"] = bool(a < 0.05 and r["P2"]["net"]["bp"] > 0 and r["P2"]["net"]["p1"] < 0.05 and r["P1"]["p_time"] < 0.05 and r["P1"]["net2x_bp"] > 0 and r["P2"]["net2x_bp"] > 0)
    print(k, "holm", round(a, 4), "PASS" if r["PASS"] else "")
json.dump(out, open(f"{lab.HERE}/results/results_182.json", "w"), indent=1, default=float)
lablog.log({"id": 182, "what": "index night effect", "trials_added": 2, "passes": [k for k in keys if out[k]["PASS"]]})
