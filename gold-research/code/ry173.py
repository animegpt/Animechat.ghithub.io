"""#173 real yields (prereg PREREGISTRATION_173_real_yields.md)."""
import os, sys, json
import numpy as np, pandas as pd
from scipy import stats
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lab, lablog, features149 as F, ideas170 as I
from pandas.tseries.offsets import BDay

M = lab.Mkt(lab.load_hourly("XAUUSD")); D = M.D.copy()
ry = pd.read_csv("/home/user/lab/raw/FRED/DFII10.csv", parse_dates=["observation_date"], na_values=".").dropna()
ry = ry.set_index("observation_date").DFII10.astype(float)
# day key K (starts 17:00 NY on K-1): use last observation dated <= K - 2 business days
avail = ry.copy(); avail.index = avail.index + 2 * BDay()
lag = avail.reindex(D.index, method="ffill")
ry_chg = ry - ry.shift(20); ch = ry_chg.copy(); ch.index = ch.index + 2 * BDay(); chg = ch.reindex(D.index, method="ffill")
C = D.c.values; r = np.r_[0, C[1:] / C[:-1] - 1]; cst = 0.24 / 4000 + 2 * lab.SLIP
P = {"P1": lab.DISC, "P2": lab.CONF}; out = {}


def rep(name, T, pdir):
    res = {}
    for pn, (a, b) in P.items():
        X = T[(T.t >= a) & (T.t < b)]
        res[pn] = {"net": I.st(X.net), "net2x_bp": round(float(X.net2x.mean() * 1e4), 3)}
    res["P1"]["p_dir"] = pdir(T[(T.t >= P["P1"][0]) & (T.t < P["P1"][1])])
    out[name] = res; print(name, res, flush=True)


# RY1 fair value reversion (daily positions)
lg = np.log(C); x = lag.values; n = len(C); pos = np.zeros(n); z = np.full(n, np.nan)
for i in range(260, n):
    xs, ys = x[i - 250:i + 1], lg[i - 250:i + 1]          # known at day i close (x lagged already)
    if np.isnan(xs).any(): continue
    b = np.polyfit(xs, ys, 1); res = ys - np.polyval(b, xs); z[i] = res[-1] / res.std()
age = 0; cur = 0; flips = np.zeros(n)
for i in range(261, n):
    pos[i] = cur                                           # position held over day i (decided at i-1 close)
    if cur == 0:
        if z[i] > 1.5: cur = -1; age = 0; flips[i] += 1
        elif z[i] < -1.5: cur = 1; age = 0; flips[i] += 1
    else:
        age += 1
        if abs(z[i]) < 0.5 or age >= 20: cur = 0; flips[i] += 1
g = pos * r; T1 = pd.DataFrame({"t": D.index, "gross": g, "net": g - flips * cst, "net2x": g - 2 * flips * cst, "side": pos, "r": r, "cpf": cst})
T1 = T1[pos != 0].reset_index(drop=True) if False else T1.iloc[262:].reset_index(drop=True)
rep("RY1", T1, lambda X: I.tsm_placebo_p(X))
# RY2 momentum
s2 = -np.sign(chg.values); s2 = np.nan_to_num(s2); fl = np.r_[0, np.abs(np.diff(s2)) > 0]
g2 = s2 * r; T2 = pd.DataFrame({"t": D.index, "gross": g2, "net": g2 - fl * cst, "net2x": g2 - 2 * fl * cst, "side": s2, "r": r, "cpf": cst}).iloc[30:].reset_index(drop=True)
rep("RY2", T2, lambda X: I.tsm_placebo_p(X))
# RY3 Williams filter
W = F.williams(M); W["t"] = pd.to_datetime(W.t); W["net"] = W.gross - cst; W["net2x"] = W.gross - 2 * cst
sg = -np.sign(chg.reindex(W.t).values); keep = W.side.values == sg
K = W[keep]; Dp = W[~keep]
rep("RY3", K, lambda X: I.rand_dir_p(X.gross.values))
for pn, (a, b) in P.items():
    k = K[(K.t >= a) & (K.t < b)].net.mean(); d = Dp[(Dp.t >= a) & (Dp.t < b)].net.mean()
    out["RY3"][pn]["kept_minus_dropped_bp"] = round(float((k - d) * 1e4), 2)
print("RY3 diff", {pn: out["RY3"][pn]["kept_minus_dropped_bp"] for pn in P})
keys = ["RY1", "RY2", "RY3"]; adj = lab.holm([out[k]["P1"]["net"]["p1"] for k in keys])
for k, a in zip(keys, adj):
    rr = out[k]; rr["holm"] = float(a)
    ok = a < 0.05 and rr["P2"]["net"]["bp"] > 0 and rr["P2"]["net"]["p1"] < 0.05 and rr["P1"]["p_dir"] < 0.05 and rr["P1"]["net2x_bp"] > 0 and rr["P2"]["net2x_bp"] > 0
    if k == "RY3": ok = ok and all(rr[pn]["kept_minus_dropped_bp"] > 0 for pn in P)
    rr["PASS"] = bool(ok); print(k, "holm", round(a, 4), "PASS" if ok else "")
json.dump(out, open(f"{lab.HERE}/results/results_173.json", "w"), indent=1, default=float)
lablog.log({"id": 173, "what": "real yields RY1-3", "trials_added": 3, "file": "results/results_173.json", "passes": [k for k in keys if out[k]["PASS"]]})
