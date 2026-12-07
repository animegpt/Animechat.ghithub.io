"""#175 magic mix (prereg PREREGISTRATION_175_magic_mix.md). usage: python mix175.py dev  (fixes weights)  then  python mix175.py vault"""
import os, sys, json
import numpy as np, pandas as pd
from pandas.tseries.offsets import BDay
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lab, lablog, features149 as F, metric149 as MT, stagger171 as SG, ideas170 as I

CST = 0.24 / 4000 + 2 * lab.SLIP
WFILE = f"{lab.HERE}/results/results_175_weights.json"


def ry_change():
    ry = pd.read_csv("/home/user/lab/raw/FRED/DFII10.csv", parse_dates=["observation_date"], na_values=".").dropna()
    ry = ry.set_index("observation_date").DFII10.astype(float); ch = ry - ry.shift(20); ch.index = ch.index + 2 * BDay()
    return ch


def gold_sleeves(vault):
    df = lab.load_hourly("XAUUSD", vault=vault)
    base = SG.sleeve(df, 17); s2 = SG.sleeve(df, 1)
    ch = ry_change(); sg = -np.sign(ch.reindex(base.t.dt.normalize(), method="ffill").values)
    size = np.where(np.isnan(sg) | (sg == 0), 1.0, np.where(base.side.values == sg, 1.5, 0.5))
    s1 = base.copy(); s1["net"] = base.net * size
    return {"base": base, "S1": s1, "S2": s2}


def crypto_sleeves():
    out = {}
    for mk, sp, kind in (("BTC", 6.40, "abs"), ("ETH", 5e-4, "frac")):
        inst = I.MK[mk][0]; lab.SPEC.setdefault(inst, dict(point=1.0, spread=0.0, swap_long=0.0))
        df = lab.load_btc() if mk == "BTC" else I.load_eth()
        M = lab.Mkt(df, inst); T = F.williams(M); T["t"] = pd.to_datetime(T.t)
        T["net"] = [g - I.cost(sp, kind, e, x) for g, e, x in zip(T.gross, T.ep, T.xp)]
        out["S3" if mk == "BTC" else "S4"] = T
    return out


def monthly(T, a, b):
    X = T[(T.t >= a) & (T.t < b)]; m = pd.period_range(a, b - pd.Timedelta(days=1), freq="M")
    return X.groupby(X.t.dt.to_period("M")).net.sum().reindex(m).fillna(0).values


def stats_(x):
    x = np.asarray(x); return {"months": len(x), "mean_bp": round(float(x.mean() * 1e4), 2), "t": round(lab.tstat(x), 2),
                               "sharpe": round(float(x.mean() / x.std(ddof=1) * np.sqrt(12)), 2)}


if __name__ == "__main__":
    stage = sys.argv[1]
    if stage == "dev":
        G = gold_sleeves(False); C = crypto_sleeves()
        a, b = pd.Timestamp("2004-01-01"), pd.Timestamp("2024-01-01")
        sd = {k: float(monthly(G[k], a, b).std(ddof=1)) for k in ("S1", "S2")}
        ac = pd.Timestamp("2017-09-01")
        sdc = {k: float(monthly(C[k], ac, b).std(ddof=1)) for k in ("S3", "S4")}
        sdc.update({k: float(monthly(G[k], ac, b).std(ddof=1)) for k in ("S1", "S2")})
        wg = {k: (1 / v) / sum(1 / x for x in sd.values()) for k, v in sd.items()}
        w4 = {k: (1 / v) / sum(1 / x for x in sdc.values()) for k, v in sdc.items()}
        res = {"w_gold": wg, "w_all4": w4}
        for pn, (x0, x1) in (("disc", lab.DISC), ("conf", lab.CONF)):
            mix = sum(wg[k] * monthly(G[k], x0, x1) for k in wg); bs = monthly(G["base"], x0, x1)
            D, t = MT.jkm(bs, mix); res[pn] = {"base": stats_(bs), "mix": stats_(mix), "jkm_t": round(float(t), 2)}
        print(json.dumps(res, indent=1)); json.dump(res, open(WFILE, "w"), indent=1)
        lablog.log({"id": 175, "what": "magic mix weights fixed on DEV", "trials_added": 1, "weights": res})
    else:
        assert os.path.exists(WFILE), "weights must be fixed on DEV first"
        W = json.load(open(WFILE)); os.environ["OPEN_VAULT"] = "1"
        G = gold_sleeves(True); C = crypto_sleeves(); a, b = lab.VAULT
        bs = monthly(G["base"], a, b); sl = {k: monthly(G[k], a, b) for k in ("S1", "S2")}
        sl.update({k: monthly(C[k], a, b) for k in ("S3", "S4")})
        mix = sum(W["w_gold"][k] * sl[k] for k in W["w_gold"]); mix4 = sum(W["w_all4"][k] * sl[k] for k in W["w_all4"])
        D, t = MT.jkm(bs, mix); D4, t4 = MT.jkm(bs, mix4)
        A = lab.tstat(mix) >= 2.0 and mix.mean() > 0
        B = (stats_(mix)["sharpe"] > stats_(bs)["sharpe"]) and t >= 1
        verdict = "mix validated" if A and B else ("Williams family works OOS, mix not better" if A else "fail")
        res = {"baseline_112": stats_(bs), "gold_mix": stats_(mix), "jkm_t": round(float(t), 2), "sleeves": {k: stats_(v) for k, v in sl.items()},
               "mix4_info": stats_(mix4), "jkm_t_mix4": round(float(t4), 2), "gateA": bool(A), "gateB": bool(B), "verdict": verdict,
               "trades_vault": {k: int(((G[k].t >= a) & (G[k].t < b)).sum()) for k in ("base", "S2")}}
        print(json.dumps(res, indent=1)); json.dump(res, open(f"{lab.HERE}/results/results_175_vault.json", "w"), indent=1)
        lablog.log({"id": 175, "what": "magic mix VAULT (one look)", "trials_added": 0, "result": res})
