"""#171 staggered Williams (prereg PREREGISTRATION_171_staggered_williams.md). usage: python stagger171.py [inst] [vault]
Shifting the UTC index by (17 - H0) h makes Mkt's 17:00-NY window start at real NY hour H0."""
import os, sys, json
import numpy as np, pandas as pd
from scipy import stats
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lab, lablog, features149 as F, metric149 as MT

H0S = [17, 21, 1, 5, 9, 13]


def sleeve(df, h0, inst="XAUUSD"):
    sh = pd.Timedelta(hours=(17 - h0) % 24)
    d2 = df.copy(); d2.index = d2.index + sh
    M = lab.Mkt(d2, inst); T = F.williams(M)
    T["net"] = T.gross - (M.spec["spread"] / 4000.0 + 2 * lab.SLIP)        # net2 without swap
    T["t"] = pd.to_datetime(T.t) - sh                                        # back to real time for period assignment
    return T


def monthly(T, P):
    X = T[(T.t >= P[0]) & (T.t < P[1])]
    m = pd.period_range(P[0], P[1] - pd.Timedelta(days=1), freq="M")
    return X.groupby(X.t.dt.to_period("M")).net.sum().reindex(m).fillna(0).values


if __name__ == "__main__":
    vault = len(sys.argv) > 2 and sys.argv[2] == "vault"
    df = lab.load_hourly("XAUUSD", vault=vault)
    P = {"disc": lab.DISC, "conf": lab.CONF} if not vault else {"vault": lab.VAULT}
    S = {h: sleeve(df, h) for h in H0S}; out = {}
    for h, T in S.items():
        out[h] = {}
        for pn, (a, b) in P.items():
            x = T[(T.t >= a) & (T.t < b)].net.values; t = lab.tstat(x)
            out[h][pn] = {"n": len(x), "bp": round(float(x.mean() * 1e4), 2), "t": round(t, 2), "p1": float(stats.t.sf(t, len(x) - 1))}
        print(h, out[h], flush=True)
    if not vault:
        new = [h for h in H0S if h != 17]; adj = lab.holm([out[h]["disc"]["p1"] for h in new])
        passing = []
        for h, a in zip(new, adj):
            out[h]["holm"] = float(a); ok = a < 0.05 and out[h]["conf"]["bp"] > 0 and out[h]["conf"]["p1"] < 0.05
            out[h]["pass12"] = bool(ok); passing += [h] if ok else []
            print(h, "holm", round(a, 4), "PASS 1-2" if ok else "")
        # correlations of daily P&L between sleeves (information)
        dd = pd.DataFrame({h: S[h].groupby(S[h].t.dt.normalize()).net.sum() for h in H0S}).fillna(0)
        out["corr_daily"] = dd.corr().round(2).to_dict(); print(dd.corr().round(2))
        for pn, per in P.items():
            base = monthly(S[17], per)
            for nm, hs in (("passing", [17] + passing), ("all6", H0S)):
                port = np.mean([monthly(S[h], per) for h in hs], axis=0)
                D, t = MT.jkm(base, port)
                out[f"port_{nm}_{pn}"] = {"sleeves": hs, "sharpe_base": round(float(base.mean() / base.std() * np.sqrt(12)), 2),
                                           "sharpe_port": round(float(port.mean() / port.std() * np.sqrt(12)), 2), "D": round(float(D), 3), "t_jkm": round(float(t), 2)}
                print("portfolio", nm, pn, out[f"port_{nm}_{pn}"])
    json.dump(out, open(f"{lab.HERE}/results/results_171{'_vault' if vault else ''}.json", "w"), indent=1, default=float)
    lablog.log({"id": 171, "what": f"staggered Williams {'VAULT' if vault else 'dev'}", "trials_added": 0 if vault else 5,
                "file": f"results/results_171{'_vault' if vault else ''}.json"})
