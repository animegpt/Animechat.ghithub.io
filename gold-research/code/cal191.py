"""#191 institutional calendar (prereg PREREGISTRATION_191_institutional_calendar.md). DEV only."""
import os, sys, json
import numpy as np, pandas as pd
from pandas.tseries.offsets import BDay
from scipy import stats
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lab, lablog, metric149 as MT, ideas170 as I

P = {"P1": (pd.Timestamp("2012-01-01"), pd.Timestamp("2018-01-01")), "P2": (pd.Timestamp("2018-01-01"), pd.Timestamp("2024-01-01"))}


def closes(M):
    """per trading day key: entry price (open of 16:00 NY bar) and close (close of 15:00 NY bar)"""
    rows = []
    for t, d in enumerate(M.days):
        j15 = M.dh[t, 15]; j16 = M.dh[t, 16]
        if j15 < 0: continue
        rows.append((d, M.c[j15], M.o[j16] if j16 >= 0 else np.nan))
    return pd.DataFrame(rows, columns=["d", "close", "entry"]).set_index("d")


def leg(C, a, b, side, sp, mult=1.0):
    ep = C.at[a, "entry"]; xp = C.at[b, "close"]
    if not (np.isfinite(ep) and np.isfinite(xp)) or b <= a: return None
    g = side * (xp / ep - 1); c = mult * (0.5 * sp / ep + 0.5 * sp / xp + 2 * lab.SLIP)
    return g, g - c


def r1(C, ry, sp, mult=1.0):
    out = []; days = C.index; mo = days.to_period("M")
    for m in sorted(set(mo)):
        cur = days[mo == m]; prev = days[mo == m - 1]
        if len(cur) < 8 or len(prev) == 0: continue
        e, L, p0 = cur[-4], cur[-1], prev[-1]
        Req = C.at[e, "close"] / C.at[p0, "close"] - 1
        y1 = ry.asof(e - BDay(1)); y0 = ry.asof(p0 - BDay(1))
        if not (np.isfinite(y1) and np.isfinite(y0)): continue
        z = Req - (-7 * (y1 - y0) / 100)
        s = -np.sign(z)
        if s == 0: continue
        x = leg(C, e, L, s, sp, mult)
        if x: out.append((e, s, x[0], x[1], [(e, L, s)]))
    return out


def third_friday(m):
    d = pd.Timestamp(m.start_time.date()); fr = d + pd.Timedelta(days=(4 - d.dayofweek) % 7)
    return fr + pd.Timedelta(days=14)


def r2(C, sp, mult=1.0):
    out = []; days = C.index
    for m in sorted(set(days.to_period("M"))):
        f = third_friday(m); mon = f - pd.Timedelta(days=4)
        before = days[days < mon]; upto = days[days <= f]; nxt = days[(days > f) & (days <= f + pd.Timedelta(days=7))]
        if len(before) == 0 or len(upto) == 0 or len(nxt) == 0: continue
        a, x, b = before[-1], upto[-1], nxt[-1]
        if x <= a: continue
        l1 = leg(C, a, x, 1, sp, mult); l2 = leg(C, x, b, -1, sp, mult)
        if l1 is None or l2 is None: continue
        out.append((a, 0, l1[0] + l2[0], l1[1] + l2[1], [(a, x, 1), (x, b, -1)]))
    return out


def rand_p(C, rows, rng, nsim=2000):
    """random direction per leg (gross), P1+P2"""
    real = np.mean([r[2] for r in rows]); legs = []
    for r in rows:
        legs.append([C.at[b, "close"] / C.at[a, "entry"] - 1 for (a, b, s) in r[4]])
    sims = np.zeros(nsim)
    for L in legs:
        L = np.array(L); sims += (np.where(rng.random((nsim, len(L))) < 0.5, 1, -1) * L).sum(1)
    sims /= len(legs)
    return float((np.sum(sims >= real) + 1) / (nsim + 1))


if __name__ == "__main__":
    rng = np.random.default_rng(191)
    ry = pd.read_csv("/home/user/lab/raw/FRED/DFII10.csv", parse_dates=["observation_date"], na_values=".").dropna()
    ry = ry.set_index("observation_date").DFII10.astype(float)
    res = {}
    for mk in ("US500", "NASDAQ"):
        M, sp, kind = I.market(mk); C = closes(M)
        print(mk, C.index[0].date(), C.index[-1].date(), len(C), flush=True)
        for nm, fn in (("R1", lambda mult: r1(C, ry, sp, mult)), ("R2", lambda mult: r2(C, sp, mult))):
            rows = fn(1.0); rows2 = fn(2.0)
            S = pd.Series([r[3] for r in rows], index=[r[0] for r in rows]); S2 = pd.Series([r[3] for r in rows2], index=[r[0] for r in rows2])
            G = pd.Series([r[2] for r in rows], index=[r[0] for r in rows])
            r = {pn: I.st(S[(S.index >= a) & (S.index < b)].values) for pn, (a, b) in P.items()}
            r["gross_bp"] = {pn: round(float(G[(G.index >= a) & (G.index < b)].mean() * 1e4), 1) for pn, (a, b) in P.items()}
            r["cost_x2"] = {pn: round(float(S2[(S2.index >= a) & (S2.index < b)].mean() * 1e4), 1) for pn, (a, b) in P.items()}
            r["rand_p"] = rand_p(C, [x for x in rows if x[0] >= P["P1"][0]], rng)
            if nm == "R1": r["short_frac"] = round(float(np.mean([x[1] < 0 for x in rows])), 2)
            res[f"{nm}_{mk}"] = r; print(nm, mk, r, flush=True)
    names = list(res); adj = MT.holm([res[k]["P1"]["p1"] for k in names])
    for k, h in zip(names, adj):
        r = res[k]; r["holm_P1"] = float(h)
        r["gates"] = {"g1": bool(h < 0.05), "g2": bool(r["P2"]["bp"] > 0 and r["P2"]["p1"] < 0.05), "g3": bool(r["rand_p"] < 0.05),
                      "g4": bool(min(r["cost_x2"].values()) > 0)}
        r["PASS_dev"] = bool(all(r["gates"].values()))
    print(json.dumps({k: (round(res[k]["holm_P1"], 4), res[k]["gates"]) for k in names}))
    json.dump(res, open(f"{lab.HERE}/results/results_191.json", "w"), indent=1, default=float)
    lablog.log({"id": 191, "what": "institutional calendar R1 pension month-end / R2 OPEX cycle (US500, NASDAQ)", "trials_added": 4,
                "cum_trials": 350459, "passes": [k for k in names if res[k]["PASS_dev"]],
                "summary": {k: {"P1": res[k]["P1"], "P2": res[k]["P2"], "holm": res[k]["holm_P1"], "rand_p": res[k]["rand_p"]} for k in names}})
