"""#189 Williams multi-market portfolio (prereg PREREGISTRATION_189_williams_portfolio.md). DEV only (< 2024)."""
import os, sys, json
import numpy as np, pandas as pd
from scipy import stats
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lab, lablog, features149 as F, metric149 as MT, ideas170 as I

END = pd.Timestamp("2024-01-01")
P = {"P1": (pd.Timestamp("2018-01-01"), pd.Timestamp("2021-01-01")), "P2": (pd.Timestamp("2021-01-01"), END)}
CAL = pd.bdate_range("2017-01-02", "2023-12-29")


def sleeves():
    out = {}
    M = lab.Mkt(lab.load_hourly("XAUUSD", vault=False), "XAUUSD"); T = F.williams(M)
    T["cost"] = 0.24 / 4000 + 2 * lab.SLIP; out["G"] = T
    for mk, sp, kind in (("B", 6.40, "abs"), ("E", 5e-4, "frac")):
        inst = "BTCUSD" if mk == "B" else "ETHUSD"; lab.SPEC.setdefault(inst, dict(point=1.0, spread=0.0, swap_long=0.0))
        df = lab.load_btc() if mk == "B" else I.load_eth(); df = df[df.index < END]
        M = lab.Mkt(df, inst); T = F.williams(M)
        T["cost"] = [I.cost(sp, kind, e, x) for e, x in zip(T.ep, T.xp)]; out[mk] = T
    for k, T in out.items():
        T["t"] = pd.to_datetime(T.t); T["net"] = T.gross - T.cost
    return out


def daily(T, col):
    s = T.groupby("t")[col].sum()
    return s.reindex(CAL).fillna(0.0)


def portfolio(R):
    """R: DataFrame (CAL x sleeves) daily net. inverse-vol weights from the previous 250 days (>= 120), lagged 1 day."""
    sd = R.rolling(250, min_periods=120).std().shift(1)
    inv = 1.0 / sd.replace(0, np.nan)
    w = inv.div(inv.sum(1), axis=0)
    ok = w.notna().all(1)
    return (w * R).sum(1).where(ok), w.where(ok.values[:, None].repeat(R.shape[1], 1))


def sh(x): x = np.asarray(x); return float(x.mean() / x.std(ddof=1) * np.sqrt(252))


def compare(port, g, a, b):
    m = (port.index >= a) & (port.index < b) & port.notna()
    p = port[m].values; gg = g[m].values
    _, t = MT.jkm(gg, p)
    return {"days": int(m.sum()), "sharpe_port": round(sh(p), 3), "sharpe_gold": round(sh(gg), 3), "D": round(sh(p) - sh(gg), 3),
            "jkm_t": round(float(t), 2), "p1": float(stats.norm.sf(t)), "corr_port_gold": round(float(np.corrcoef(p, gg)[0, 1]), 3)}


def maxdd(x):
    eq = np.cumsum(x); return float((eq - np.maximum.accumulate(np.r_[0, eq])[1:]).min())


if __name__ == "__main__":
    S = sleeves()
    R = pd.DataFrame({k: daily(T, "net") for k, T in S.items()})
    R2 = pd.DataFrame({k: daily(T.assign(n2=T.gross - 2 * T.cost), "n2") for k, T in S.items()})
    res = {"sleeves": {}, "tests": {}}
    for k in R:
        res["sleeves"][k] = {pn: {"sharpe": round(sh(R[k][(R.index >= a) & (R.index < b)]), 3),
                                  "n_trades": int(((S[k].t >= a) & (S[k].t < b)).sum())} for pn, (a, b) in P.items()}
    m_all = (R.index >= P["P1"][0]) & (R.index < END)
    res["corr"] = R[m_all].corr().round(3).to_dict()
    tests = {"T1": ["G", "B", "E"], "T2": ["G", "B"]}
    rng = np.random.default_rng(189)
    for tn, ks in tests.items():
        port, w = portfolio(R[ks]); port2, _ = portfolio(R2[ks])
        r = {pn: compare(port, R["G"], a, b) for pn, (a, b) in P.items()}
        r["cost_x2"] = {pn: compare(port2, R2["G"], a, b)["D"] for pn, (a, b) in P.items()}
        r["mean_weights"] = w[m_all].mean().round(3).to_dict()
        mm = m_all & port.notna().values
        r["maxdd_port_over_sd"] = round(maxdd(port[mm].values) / port[mm].std(), 1)
        r["maxdd_gold_over_sd"] = round(maxdd(R["G"][mm].values) / R["G"][mm].std(), 1)
        # placebo: random direction on crypto sleeves (costs kept), whole P1+P2
        real = sh(port[mm]) - sh(R["G"][mm]); gains = []
        for _ in range(2000):
            Rp = R[ks].copy()
            for k in ks:
                if k == "G": continue
                T = S[k]; s = np.where(rng.random(len(T)) < 0.5, 1.0, -1.0)
                Rp[k] = daily(T.assign(pn=s * T.gross - T.cost), "pn")
            pp, _ = portfolio(Rp); gains.append(sh(pp[mm]) - sh(R["G"][mm]))
        r["placebo"] = {"real_gain": round(real, 3), "placebo_mean_gain": round(float(np.mean(gains)), 3),
                        "p": float((np.sum(np.array(gains) >= real) + 1) / 2001)}
        res["tests"][tn] = r
    adj = MT.holm([res["tests"][t]["P1"]["p1"] for t in tests])
    for tn, h in zip(tests, adj):
        r = res["tests"][tn]; r["holm_P1"] = float(h)
        r["gates"] = {"g1_holm": bool(h < 0.05), "g2_P2": bool(r["P2"]["D"] > 0 and r["P2"]["p1"] < 0.05),
                      "g3_placebo": bool(r["placebo"]["p"] < 0.05), "g4_cost2": bool(min(r["cost_x2"].values()) > 0)}
        r["PASS_dev"] = bool(all(r["gates"].values()))
    print(json.dumps(res, indent=1, default=float))
    json.dump(res, open(f"{lab.HERE}/results/results_189.json", "w"), indent=1, default=float)
    lablog.log({"id": 189, "what": "Williams multi-market portfolio G+B+E / G+B (inverse-vol walk-forward)", "trials_added": 2,
                "cum_trials": 350451, "passes": [t for t in tests if res["tests"][t]["PASS_dev"]],
                "summary": {t: {"P1": res["tests"][t]["P1"], "P2": res["tests"][t]["P2"], "placebo_p": res["tests"][t]["placebo"]["p"],
                                "holm": res["tests"][t]["holm_P1"]} for t in tests}})
