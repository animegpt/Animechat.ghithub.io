"""#179 weekend BTC -> Monday (prereg PREREGISTRATION_179_weekend_btc.md). DEV < 2024."""
import os, sys, json
import numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lab, lablog, ideas170 as I

END = pd.Timestamp("2024-01-01"); P = {"P1": (pd.Timestamp("2018-01-01"), pd.Timestamp("2021-01-01")), "P2": (pd.Timestamp("2021-01-01"), END)}
btc = lab.load_btc(); bo = btc.o
ny = btc.index.tz_localize("UTC").tz_convert("America/New_York").tz_localize(None)
bo_ny = pd.Series(bo.values, index=ny); bo_ny = bo_ny[~bo_ny.index.duplicated()]
out = {}
for mk, sgn in (("US500", 1), ("NASDAQ", 1), ("XAU", -1)):
    M, sp, kind = I.market(mk); rows = []
    for t in range(len(M.days)):
        if M.days[t].dayofweek != 0: continue
        sun = M.days[t] - pd.Timedelta(days=1) + pd.Timedelta(hours=17); fri = sun - pd.Timedelta(days=2)
        a = bo_ny.asof(fri); b = bo_ny.asof(sun)
        if not (np.isfinite(a) and np.isfinite(b)): continue
        w = b / a - 1
        if abs(w) <= 0.01: continue
        j0 = M.s[t]; jx = M.e[t]
        if jx <= j0: continue
        side = sgn * np.sign(w); ep = M.c[j0]; xp = M.c[jx]
        g = side * (xp / ep - 1); c = I.cost(sp, kind, ep, xp); rows.append((M.days[t], g, g - c, g - 2 * c))
    T = pd.DataFrame(rows, columns=["t", "gross", "net", "net2x"]); res = {}
    for pn, (x0, x1) in P.items():
        X = T[(T.t >= x0) & (T.t < x1)]
        res[pn] = {"net": I.st(X.net), "net2x_bp": round(float(X.net2x.mean() * 1e4), 2)}
        if pn == "P1": res[pn]["p_dir"] = I.rand_dir_p(X.gross.values)
    out[mk] = res; print(mk, res, flush=True)
keys = list(out); adj = lab.holm([out[k]["P1"]["net"]["p1"] for k in keys])
for k, a in zip(keys, adj):
    r = out[k]; r["holm"] = float(a)
    r["PASS"] = bool(a < 0.05 and r["P2"]["net"]["bp"] > 0 and r["P2"]["net"]["p1"] < 0.05 and r["P1"]["p_dir"] < 0.05 and r["P1"]["net2x_bp"] > 0 and r["P2"]["net2x_bp"] > 0)
    print(k, "holm", round(a, 4), "PASS" if r["PASS"] else "")
json.dump(out, open(f"{lab.HERE}/results/results_179.json", "w"), indent=1, default=float)
lablog.log({"id": 179, "what": "weekend BTC -> Monday", "trials_added": 3, "passes": [k for k in keys if out[k]["PASS"]]})
