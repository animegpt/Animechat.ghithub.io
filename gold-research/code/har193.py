"""#193 Williams with HAR-style forecast range (prereg PREREGISTRATION_193_har_range_williams.md). DEV only."""
import os, sys, json
import numpy as np, pandas as pd
from scipy import stats
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lab, lablog, metric149 as MT, ideas170 as I

END = pd.Timestamp("2024-01-01")
PER = {"XAU": {"P1": lab.DISC, "P2": lab.CONF},
       "BTC": {"P1": (pd.Timestamp("2018-01-01"), pd.Timestamp("2021-01-01")), "P2": (pd.Timestamp("2021-01-01"), END)}}
PER["ETH"] = PER["BTC"]


def wil(M, width):
    """frozen #112 engine with level distance width[t] (known before day t). returns trades."""
    O = M.D.o.values; rows = []
    for t in range(1, len(M.days)):
        w = width[t]
        if not np.isfinite(w) or w <= 0: continue
        r = lab.oco_stop_trade(M, M.s[t], M.e[t], [(1, O[t] + 0.6 * w, None, None), (-1, O[t] - 0.6 * w, None, None)], lambda j, t=t: M.e[t])
        if r is not None: rows.append(r)
    return pd.DataFrame(rows)


def build(mk):
    if mk == "XAU":
        M = lab.Mkt(lab.load_hourly("XAUUSD", vault=False), "XAUUSD"); cf = lambda T: np.full(len(T), 0.24 / 4000 + 2 * lab.SLIP)
    else:
        inst = "BTCUSD" if mk == "BTC" else "ETHUSD"; lab.SPEC.setdefault(inst, dict(point=1.0, spread=0.0, swap_long=0.0))
        df = lab.load_btc() if mk == "BTC" else I.load_eth(); df = df[df.index < END]; M = lab.Mkt(df, inst)
        sp, kind = (6.40, "abs") if mk == "BTC" else (5e-4, "frac")
        cf = lambda T: np.array([I.cost(sp, kind, e, x) for e, x in zip(T.ep, T.xp)])
    R = pd.Series(M.D.h.values - M.D.l.values)
    base_w = R.shift(1).values                                     # yesterday's range (plain #112)
    har_w = ((R.shift(1) + R.shift(1).rolling(5).mean() + R.shift(1).rolling(22).mean()) / 3).values   # only days <= t-1
    out = {}
    for nm, w in (("base", base_w), ("har", har_w)):
        T = wil(M, w); c = cf(T); T["net"] = T.gross - c; T["net2"] = T.gross - 2 * c; T["t"] = pd.to_datetime(T.t); out[nm] = T
    return M, out


def daily(T, col, days): return T.groupby("t")[col].sum().reindex(days).fillna(0.0)


if __name__ == "__main__":
    mks = sys.argv[1:] or ["XAU", "BTC", "ETH"]; res = {}; desc = {}
    for mk in mks:
        M, S = build(mk); days = pd.DatetimeIndex(M.days)
        r = {}
        for pn, (a, b) in PER[mk].items():
            m = (days >= a) & (days < b)
            d = (daily(S["har"], "net", days) - daily(S["base"], "net", days))[m]
            d2 = (daily(S["har"], "net2", days) - daily(S["base"], "net2", days))[m]
            hb = daily(S["har"], "net", days)[m]; bb = daily(S["base"], "net", days)[m]
            r[pn] = {**I.st(d.values), "cost_x2_bp": round(float(d2.mean() * 1e4), 3),
                     "har_sharpe": round(float(hb.mean() / hb.std() * np.sqrt(252)), 2), "base_sharpe": round(float(bb.mean() / bb.std() * np.sqrt(252)), 2),
                     "n_har": int(((S["har"].t >= a) & (S["har"].t < b)).sum()), "n_base": int(((S["base"].t >= a) & (S["base"].t < b)).sum())}
        H = S["har"]; H = H[H.t >= PER[mk]["P1"][0]]
        r["har_net"] = I.st(H.net.values); r["rand_p"] = I.rand_dir_p(H.gross.values, seed=193)
        res[f"H_{mk}"] = r; print(mk, json.dumps(r), flush=True)
        B = S["base"]; B = B[B.t >= PER[mk]["P1"][0]]
        desc[mk] = {"weekday": {int(k): {"bp": round(float(g.net.mean() * 1e4), 1), "t": round(lab.tstat(g.net.values), 2), "n": len(g)} for k, g in B.groupby(B.t.dt.dayofweek)},
                    "month": {int(k): {"bp": round(float(g.net.mean() * 1e4), 1), "t": round(lab.tstat(g.net.values), 2), "n": len(g)} for k, g in B.groupby(B.t.dt.month)}}
    if len(res) == 3:
        names = list(res); adj = MT.holm([res[k]["P1"]["p1"] for k in names])
        for k, h in zip(names, adj):
            r = res[k]; r["holm_P1"] = float(h)
            r["gates"] = {"g1": bool(h < 0.05), "g2": bool(r["P2"]["bp"] > 0 and r["P2"]["p1"] < 0.05),
                          "g3": bool(r["har_net"]["bp"] > 0 and r["rand_p"] < 0.05), "g4": bool(min(r["P1"]["cost_x2_bp"], r["P2"]["cost_x2_bp"]) > 0)}
            r["PASS_dev"] = bool(all(r["gates"].values()))
        print(json.dumps({k: (round(res[k]["holm_P1"], 4), res[k]["gates"]) for k in names}))
        json.dump({"tests": res, "descriptive_days": desc}, open(f"{lab.HERE}/results/results_193.json", "w"), indent=1, default=float)
        lablog.log({"id": 193, "what": "Williams levels from HAR-style forecast range (XAU, BTC, ETH)", "trials_added": 3, "cum_trials": 350458,
                    "passes": [k for k in names if res[k]["PASS_dev"]],
                    "summary": {k: {"P1": res[k]["P1"], "P2": res[k]["P2"], "holm": res[k]["holm_P1"]} for k in names}})
    else:
        print(json.dumps(desc))
