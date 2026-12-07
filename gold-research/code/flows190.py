"""#190 crypto diffusion & forced flows (prereg PREREGISTRATION_190_crypto_forced_flows.md). DEV only (< 2024)."""
import os, sys, json, glob, zipfile
import numpy as np, pandas as pd
from scipy import stats
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lab, lablog, metric149 as MT

END = pd.Timestamp("2024-01-01")
P = {"P1": (pd.Timestamp("2018-01-01"), pd.Timestamp("2021-01-01")), "P2": (pd.Timestamp("2021-01-01"), END)}
COINS = ["BTC", "ETH", "SOL", "XRP", "LTC", "BNB", "DOGE", "ADA", "LINK", "DOT", "AVAX", "BCH", "TRX"]
COST = {c: (2e-4 if c == "BTC" else 5e-4 if c == "ETH" else 8e-4) + 2 * lab.SLIP for c in COINS}


def load(c):
    d = f"{lab.RAW}/BTC" if c == "BTC" else f"{lab.RAW}/CRYPTO_{c}"; out = []
    for f in sorted(glob.glob(f"{d}/*.zip")):
        z = zipfile.ZipFile(f); x = pd.read_csv(z.open(z.namelist()[0]), header=None)
        ts = x[0].astype(np.int64); ts = np.where(ts > 1e14, ts // 1000, ts)
        out.append(pd.DataFrame({"o": x[1].values, "h": x[2].values, "l": x[3].values, "c": x[4].values, "v": x[5].values},
                                index=pd.to_datetime(ts, unit="ms")))
    df = pd.concat(out).sort_index(); df = df[~df.index.duplicated()]
    return df[df.index < END]


def st(x):
    x = np.asarray(x, float); t = lab.tstat(x)
    return {"n": int(len(x)), "bp": round(float(x.mean() * 1e4), 2) if len(x) else None, "t": round(t, 2),
            "p1": float(stats.t.sf(t, max(len(x) - 1, 1)))}


def by_period(s):
    """s: Series indexed by time -> per-period stats"""
    return {pn: st(s[(s.index >= a) & (s.index < b)].values) for pn, (a, b) in P.items()}


# ---------------------------------------------------------------- X1 cross-sectional momentum
def x1(D, L, rng, nsim=2000):
    C = pd.DataFrame({c: d.c for c, d in D.items()})            # hourly closes
    C = C[C.index.hour == 0]                                     # 00:00 UTC bar close ~ 01:00; use bar close of 00:00 hour
    C.index = C.index + pd.Timedelta(hours=1)                    # time at which that close is known
    first = {c: D[c].index[0] for c in D}
    mons = C.index[(C.index.dayofweek == 0) & (C.index.hour == 1)]
    rows = []; wprev = pd.Series(0.0, index=list(D))
    picks = []
    for t0 in mons:
        t1 = t0 + pd.Timedelta(days=7); tb = t0 - pd.Timedelta(days=L)
        if t1 not in C.index or tb not in C.index: continue
        elig = [c for c in D if (t0 - first[c]).days >= 60 and np.isfinite(C.at[t0, c]) and np.isfinite(C.at[tb, c]) and np.isfinite(C.at[t1, c])]
        if len(elig) < 6: continue
        past = C.loc[t0, elig] / C.loc[tb, elig] - 1; fwd = C.loc[t1, elig] / C.loc[t0, elig] - 1
        k = len(elig) // 3; picks.append((t0, elig, past.values, fwd.values, k))
    def run(order_fn, costs=1.0):
        wprev = pd.Series(0.0, index=list(D)); out = []
        for (t0, elig, past, fwd, k) in picks:
            o = order_fn(past); top = [elig[i] for i in o[-k:]]; bot = [elig[i] for i in o[:k]]
            w = pd.Series(0.0, index=list(D)); w[top] = 0.5 / k; w[bot] = -0.5 / k
            g = float((w[elig].values * fwd).sum())
            c = float(sum(abs(w[x] - wprev[x]) * COST[x] / 2 for x in D)) * costs
            out.append((t0, g, g - c)); wprev = w
        return pd.DataFrame(out, columns=["t", "gross", "net"]).set_index("t")
    R = run(np.argsort); R2 = run(np.argsort, 2.0)
    m = R.index >= P["P1"][0]; real = R.gross[m].mean(); sims = []
    for _ in range(nsim):
        Rs = run(lambda p: rng.permutation(len(p)))
        sims.append(Rs.gross[m].mean())
    return R, R2, float((np.sum(np.array(sims) >= real) + 1) / (nsim + 1))


# ---------------------------------------------------------------- X2 liquidation-cascade reversal
def x2(D):
    rows = []
    for c, d in D.items():
        o, cl, v = d.o.values, d.c.values, d.v.values; idx = d.index
        r = np.log(cl / o)
        sd = pd.Series(r).rolling(720, min_periods=500).std().shift(1).values
        mv = pd.Series(v).rolling(720, min_periods=500).median().shift(1).values
        busy = -1
        for h in range(len(d) - 25):
            if h <= busy or not np.isfinite(sd[h]) or sd[h] <= 0: continue
            if abs(r[h]) > 4 * sd[h] and v[h] > 3 * mv[h]:
                if idx[h + 25] - idx[h + 1] != pd.Timedelta(hours=24): continue
                s = -np.sign(r[h]); g = s * (o[h + 25] / o[h + 1] - 1)
                rows.append((idx[h + 1], c, s, g, g - COST[c], g - 2 * COST[c])); busy = h + 24
    return pd.DataFrame(rows, columns=["t", "coin", "side", "gross", "net", "net2"])


# ---------------------------------------------------------------- X3 BTC leads the alts
def first_touch(M, t, side):
    O = M.D.o.values; rng = M.D.h.values - M.D.l.values
    if t < 1 or rng[t - 1] <= 0: return -1, np.nan
    lvl = O[t] + side * 0.6 * rng[t - 1]
    return lab.stop_fill(M.o, M.h, M.l, M.s[t], M.e[t], lvl, side)


def x3(D):
    Ms = {}
    for c, d in D.items():
        inst = f"{c}USD"; lab.SPEC.setdefault(inst, dict(point=1.0, spread=0.0, swap_long=0.0)); Ms[c] = lab.Mkt(d, inst)
    B = Ms["BTC"]; pos = {c: {k: i for i, k in enumerate(M.days)} for c, M in Ms.items()}
    rows = []
    for t in range(1, len(B.days)):
        f = [(first_touch(B, t, s), s) for s in (1, -1)]
        f = [(j, s) for (j, p), s in f if j >= 0]
        if not f: continue
        jmin = min(j for j, s in f); f = [x for x in f if x[0] == jmin]
        if len(f) > 1: continue                                 # both levels in the same BTC hour: direction unknown
        j, s = f[0]; tau = B.idx[j]; key = B.days[t]
        for c, M in Ms.items():
            if c == "BTC" or key not in pos[c]: continue
            u = pos[c][key]; jc, _ = first_touch(M, u, s)
            if jc >= 0 and M.idx[jc] <= tau: continue           # coin already broke on that side
            ent = np.searchsorted(M.idx.values, np.datetime64(tau + pd.Timedelta(hours=1)))
            if ent >= len(M.idx) or M.idx[ent] != tau + pd.Timedelta(hours=1) or ent > M.e[u] - 1: continue
            g = s * (M.c[M.e[u]] / M.o[ent] - 1)
            rows.append((key, c, s, g, g - COST[c], g - 2 * COST[c]))
    return pd.DataFrame(rows, columns=["t", "coin", "side", "gross", "net", "net2"])


def daily_avg(X, col):
    return X.groupby(X.t.dt.floor("D"))[col].mean().sort_index()


def rand_dir(X, rng, nsim=2000):
    m = X.t >= P["P1"][0]; X = X[m]; real = daily_avg(X, "gross").mean(); sims = []
    key = X.t.dt.floor("D").values; ug, inv = np.unique(key, return_inverse=True); cnt = np.bincount(inv)
    for _ in range(nsim):
        s = np.where(rng.random(len(X)) < 0.5, 1.0, -1.0)
        sims.append((np.bincount(inv, s * np.abs(X.gross.values)) / cnt).mean())
    return float((np.sum(np.array(sims) >= real) + 1) / (nsim + 1))


if __name__ == "__main__":
    rng = np.random.default_rng(190)
    D = {c: load(c) for c in COINS}
    print({c: str(d.index[0].date()) for c, d in D.items()}, flush=True)
    res = {}
    for nm, L in (("X1a", 7), ("X1b", 28)):
        R, R2, pr = x1(D, L, rng)
        res[nm] = {**by_period(R.net), "cost_x2": {pn: v["bp"] for pn, v in by_period(R2.net).items()}, "placebo_p": pr,
                   "gross_bp": {pn: v["bp"] for pn, v in by_period(R.gross).items()}}
        print(nm, res[nm], flush=True)
    for nm, fn in (("X2", x2), ("X3", x3)):
        X = fn(D); X["t"] = pd.to_datetime(X.t)
        r = {**by_period(daily_avg(X, "net")), "cost_x2": {pn: v["bp"] for pn, v in by_period(daily_avg(X, "net2")).items()},
             "placebo_p": rand_dir(X, rng), "gross_bp": {pn: v["bp"] for pn, v in by_period(daily_avg(X, "gross")).items()}}
        Xd = X[X.t >= P["P1"][0]]
        r["n_trades"] = int(len(Xd)); r["per_coin_bp"] = {c: round(float(g.net.mean() * 1e4), 1) for c, g in Xd.groupby("coin")}
        r["long_bp"] = round(float(Xd[Xd.side > 0].net.mean() * 1e4), 1); r["short_bp"] = round(float(Xd[Xd.side < 0].net.mean() * 1e4), 1)
        res[nm] = r; print(nm, r, flush=True)
    names = list(res); adj = MT.holm([res[k]["P1"]["p1"] for k in names])
    for k, h in zip(names, adj):
        r = res[k]; r["holm_P1"] = float(h)
        r["gates"] = {"g1": bool(h < 0.05), "g2": bool(r["P2"]["bp"] > 0 and r["P2"]["p1"] < 0.05), "g3": bool(r["placebo_p"] < 0.05),
                      "g4": bool(min(r["cost_x2"].values()) > 0)}
        r["PASS_dev"] = bool(all(r["gates"].values()))
    print(json.dumps({k: (round(res[k]["holm_P1"], 4), res[k]["gates"]) for k in names}, indent=1))
    json.dump(res, open(f"{lab.HERE}/results/results_190.json", "w"), indent=1, default=float)
    lablog.log({"id": 190, "what": "crypto X1 xs-momentum / X2 liquidation reversal / X3 BTC leads alts", "trials_added": 4,
                "cum_trials": 350455, "passes": [k for k in names if res[k]["PASS_dev"]],
                "summary": {k: {"P1": res[k]["P1"], "P2": res[k]["P2"], "holm": res[k]["holm_P1"], "placebo_p": res[k]["placebo_p"]} for k in names}})
