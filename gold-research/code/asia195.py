"""#195 gold Asian dip buyers (prereg PREREGISTRATION_195_asian_dip_buyers.md). DEV only."""
import os, sys, json
import numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lab, lablog, metric149 as MT, ideas170 as I

SP = 0.24
M = lab.Mkt(lab.load_hourly("XAUUSD", vault=False), "XAUUSD")
U = np.full(len(M.days), np.nan)
for t in range(len(M.days)):
    a, b = M.dh[t, 8], M.dh[t, 16]
    if a >= 0 and b >= 0 and b > a: U[t] = M.c[b] / M.o[a] - 1
sd = pd.Series(U).rolling(60, min_periods=40).std().shift(1).values


def trades(cond):
    rows = []
    for t in range(len(M.days) - 1):
        if not np.isfinite(U[t]) or not cond(t): continue
        j0, jx = M.dh[t + 1, 18], M.dh[t + 1, 1]
        if j0 < 0 or jx < 0 or jx < j0: continue
        ep, xp = M.o[j0], M.c[jx]; g = xp / ep - 1; c = 0.5 * SP / ep + 0.5 * SP / xp + 2 * lab.SLIP
        rows.append(dict(t=M.days[t + 1], tx=M.days[t + 1], j0=int(j0), jx=int(jx), side=1, ep=ep, xp=xp, gross=g, net1=g - c, net2=g - 2 * c))
    return pd.DataFrame(rows)


tests = {"D0": lambda t: U[t] < 0, "D1": lambda t: np.isfinite(sd[t]) and U[t] < -sd[t]}
base = trades(lambda t: True)
res = {}
for nm, f in tests.items():
    T = trades(f); r = {}
    for pn, P in (("P1", lab.DISC), ("P2", lab.CONF)):
        s = lab.summ(M, T, P, two_sided=False, nsim=2000)
        b = lab.period(base, P)
        r[pn] = {"n": s["n"], "bp": s["net1"]["bp"], "t": s["net1"]["t"], "p1": s["net1"]["p1"], "cost_x2_bp": s["net2"]["bp"],
                 "p_time": s["p_time"], "uncond_bp": round(float(b.net1.mean() * 1e4), 2)}
    res[nm] = r; print(nm, json.dumps(r), flush=True)
adj = MT.holm([res[k]["P1"]["p1"] for k in res])
for k, h in zip(list(res), adj):
    r = res[k]; r["holm_P1"] = float(h)
    r["gates"] = {"g1": bool(h < 0.05), "g2": bool(r["P2"]["bp"] > 0 and r["P2"]["p1"] < 0.05),
                  "g3": bool(max(r["P1"]["p_time"], r["P2"]["p_time"]) < 0.05 and all(r[p]["bp"] > r[p]["uncond_bp"] for p in ("P1", "P2"))),
                  "g4": bool(min(r["P1"]["cost_x2_bp"], r["P2"]["cost_x2_bp"]) > 0)}
    r["PASS_dev"] = bool(all(r["gates"].values()))
print(json.dumps({k: (round(res[k]["holm_P1"], 4), res[k]["gates"]) for k in res}))
json.dump(res, open(f"{lab.HERE}/results/results_195.json", "w"), indent=1, default=float)
lablog.log({"id": 195, "what": "gold Asian dip buyers after US-session drop (D0, D1)", "trials_added": 2, "cum_trials": 350463,
            "passes": [k for k in res if res[k]["PASS_dev"]], "summary": res})
