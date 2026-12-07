"""#192 Williams day-2 hold (prereg PREREGISTRATION_192_williams_day2.md). DEV only."""
import os, sys, json
import numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lab, lablog, features149 as F, metric149 as MT, ideas170 as I

END = pd.Timestamp("2024-01-01")
PER = {"XAU": {"P1": lab.DISC, "P2": lab.CONF},
       "BTC": {"P1": (pd.Timestamp("2018-01-01"), pd.Timestamp("2021-01-01")), "P2": (pd.Timestamp("2021-01-01"), END)}}
PER["ETH"] = PER["BTC"]


def build(mk):
    if mk == "XAU":
        M = lab.Mkt(lab.load_hourly("XAUUSD", vault=False), "XAUUSD"); T = F.williams(M); T["cost"] = 0.24 / 4000 + 2 * lab.SLIP
    else:
        inst = "BTCUSD" if mk == "BTC" else "ETHUSD"; lab.SPEC.setdefault(inst, dict(point=1.0, spread=0.0, swap_long=0.0))
        df = lab.load_btc() if mk == "BTC" else I.load_eth(); df = df[df.index < END]
        M = lab.Mkt(df, inst); T = F.williams(M)
        sp, kind = (6.40, "abs") if mk == "BTC" else (5e-4, "frac")
        T["cost"] = [I.cost(sp, kind, e, x) for e, x in zip(T.ep, T.xp)]
    T["net"] = T.gross - T.cost
    d = M.dayof[T.jx.values]; ok = d + 1 < len(M.days)
    T = T[ok].copy(); d = d[ok]
    assert (T.jx.values == M.e[d]).all()                    # Williams exits at the day close
    T["inc"] = T.side.values * (M.c[M.e[d + 1]] / M.c[M.e[d]] - 1)
    T["t"] = pd.to_datetime(T.t)
    return T


if __name__ == "__main__":
    rng = np.random.default_rng(192); res = {}
    for mk in ("XAU", "BTC", "ETH"):
        T = build(mk)
        for v in ("all", "win"):
            X = T if v == "all" else T[T.net > 0]
            r = {}
            for pn, (a, b) in PER[mk].items():
                m = (X.t >= a) & (X.t < b)
                r[pn] = I.st(X.inc[m].values); r[pn + "_costed_bp"] = round(float((X.inc[m] - X.cost[m]).mean() * 1e4), 2)
            m = X.t >= PER[mk]["P1"][0]
            r["rand_p"] = I.rand_dir_p(X.inc[m].values, seed=int(rng.integers(1e9)))
            res[f"D2_{v}_{mk}"] = r; print(mk, v, r, flush=True)
    names = list(res); adj = MT.holm([res[k]["P1"]["p1"] for k in names])
    for k, h in zip(names, adj):
        r = res[k]; r["holm_P1"] = float(h)
        r["gates"] = {"g1": bool(h < 0.05), "g2": bool(r["P2"]["bp"] > 0 and r["P2"]["p1"] < 0.05), "g3": bool(r["rand_p"] < 0.05),
                      "g4": bool(min(r["P1_costed_bp"], r["P2_costed_bp"]) > 0)}
        r["PASS_dev"] = bool(all(r["gates"].values()))
    print(json.dumps({k: (round(res[k]["holm_P1"], 4), res[k]["gates"]) for k in names}))
    json.dump(res, open(f"{lab.HERE}/results/results_192.json", "w"), indent=1, default=float)
    lablog.log({"id": 192, "what": "Williams day-2 hold increment (XAU, BTC, ETH; all / winners)", "trials_added": 6, "cum_trials": 350465,
                "passes": [k for k in names if res[k]["PASS_dev"]],
                "summary": {k: {"P1": res[k]["P1"], "P2": res[k]["P2"], "holm": res[k]["holm_P1"], "rand_p": res[k]["rand_p"]} for k in names}})
