"""#180 BTC DVOL sizing for BTC Williams (prereg PREREGISTRATION_180_btc_dvol.md). DEV only."""
import os, sys, json
import numpy as np, pandas as pd
from scipy import stats
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lab, lablog, features149 as F, metric149 as MT

END = pd.Timestamp("2024-01-01")
dv = json.load(open("/home/user/lab/raw/DVOL/btc_dvol_1d.json"))
dv = pd.Series([x[4] for x in dv], index=pd.to_datetime([x[0] for x in dv], unit="ms")).sort_index()
dv = dv[~dv.index.duplicated()]
lab.SPEC["BTCUSD"] = dict(point=1.0, spread=6.40, swap_long=0.0)
df = lab.load_btc(); df = df[df.index < END]
M = lab.Mkt(df, "BTCUSD"); T = F.williams(M); T["t"] = pd.to_datetime(T.t)
T["net"] = T.gross - (0.5 * 6.40 / T.ep + 0.5 * 6.40 / T.xp + 2 * lab.SLIP)
# daily closes (UTC) for RV30, known before day key K
dc = df.c.resample("1D").last().dropna(); rv = dc.pct_change().rolling(30).std() * np.sqrt(365) * 100
K = T.t.dt.normalize()
prev = K - pd.Timedelta(days=1)                                    # last completed UTC day before key K (key starts 17:00 NY of K-1)
prev = prev - pd.Timedelta(days=1)                                 # conservative: K-2 00:00 UTC stamp (= day K-2 completed)
dvK = dv.reindex(prev.values, method="ffill").values
rvK = rv.reindex(prev.values, method="ffill").values
ratio = pd.Series(dvK / rvK, index=K.values)
dvs = dv.copy(); ratio_d = (dvs / rv.reindex(dvs.index, method="ffill"))
med = ratio_d.shift(1).rolling(180, min_periods=120).median().reindex(prev.values, method="ffill").values
dv10 = dv.shift(10).reindex(prev.values, method="ffill").values
T["V1"] = np.where(np.isnan(med) | np.isnan(dvK / rvK), np.nan, np.where(dvK / rvK > med, 1.5, 0.5))
T["V2"] = np.where(np.isnan(dv10) | np.isnan(dvK), np.nan, np.where(dvK > dv10, 1.5, 0.5))
X = T[(T.t >= pd.Timestamp("2021-04-01")) & (T.t < END)].dropna(subset=["V1", "V2"]).copy()
mon = pd.period_range("2021-04", "2023-12", freq="M"); out = {"n_trades": len(X)}


def mser(x, w):
    return (x.net * w).groupby(x.t.dt.to_period("M")).sum().reindex(mon).fillna(0).values


pv = []
for v in ("V1", "V2"):
    base = mser(X, 1.0); sz = mser(X, X[v]); D, t = MT.jkm(base, sz)
    halves = {}
    for nm, (a, b) in (("h2122", ("2021-04", "2022-12")), ("h23", ("2023-01", "2023-12"))):
        m = (mon >= pd.Period(a, "M")) & (mon <= pd.Period(b, "M")); d_, _ = MT.jkm(base[m], sz[m]); halves[nm] = round(float(d_), 3)
    out[v] = {"D": round(float(D), 3), "t": round(float(t), 2), "halves_D": halves, "mean_size": round(float(X[v].mean()), 3),
              "sharpe_base": round(float(base.mean() / base.std() * np.sqrt(12)), 2), "sharpe_sized": round(float(sz.mean() / sz.std() * np.sqrt(12)), 2)}
    pv.append(float(stats.norm.sf(t))); print(v, out[v], flush=True)
adj = lab.holm(pv)
for v, a in zip(("V1", "V2"), adj):
    out[v]["holm"] = float(a); out[v]["PASS_dev"] = bool(out[v]["t"] >= 2 and a < 0.05 and all(x > 0 for x in out[v]["halves_D"].values()))
    print(v, "holm", round(a, 4), "PASS" if out[v]["PASS_dev"] else "")
json.dump(out, open(f"{lab.HERE}/results/results_180.json", "w"), indent=1, default=float)
lablog.log({"id": 180, "what": "BTC DVOL sizing for BTC Williams", "trials_added": 2, "res": out})
