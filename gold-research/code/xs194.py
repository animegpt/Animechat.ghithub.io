"""#194 crypto crowd behaviour, cross-sectional (prereg PREREGISTRATION_194_crypto_crowd_behaviour.md). DEV only.
usage: python xs194.py [vault]   (vault only after DEV pass + audit + the user's explicit OK)"""
import os, sys, json, glob, zipfile
import numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lab, lablog, metric149 as MT, ideas170 as I

VAULT = len(sys.argv) > 1 and sys.argv[1] == "vault"
END = pd.Timestamp("2026-11-01") if VAULT else pd.Timestamp("2024-01-01")
P = ({"V": (pd.Timestamp("2024-01-01"), END)} if VAULT else
     {"P1": (pd.Timestamp("2018-01-01"), pd.Timestamp("2021-01-01")), "P2": (pd.Timestamp("2021-01-01"), END)})
COINS = ["BTC", "ETH", "SOL", "XRP", "LTC", "BNB", "DOGE", "ADA", "LINK", "DOT", "AVAX", "BCH", "TRX"]
COST = {c: (2e-4 if c == "BTC" else 5e-4 if c == "ETH" else 8e-4) + 2 * lab.SLIP for c in COINS}


def load(c):
    d = f"{lab.RAW}/BTC" if c == "BTC" else f"{lab.RAW}/CRYPTO_{c}"; out = []
    for f in sorted(glob.glob(f"{d}/*.zip")):
        z = zipfile.ZipFile(f); x = pd.read_csv(z.open(z.namelist()[0]), header=None)
        ts = x[0].astype(np.int64); ts = np.where(ts > 1e14, ts // 1000, ts)
        out.append(pd.DataFrame({"c": x[4].values, "qv": x[7].values}, index=pd.to_datetime(ts, unit="ms")))
    df = pd.concat(out).sort_index(); df = df[~df.index.duplicated()]
    return df[df.index < END]


def panel():
    C, Q = {}, {}
    for c in COINS:
        df = load(c)
        h23 = df[df.index.hour == 23].c; h23.index = h23.index.floor("D") + pd.Timedelta(days=1)   # known at 00:00 UTC
        q = df.qv.groupby(df.index.floor("D")).sum(); q.index = q.index + pd.Timedelta(days=1)
        C[c] = h23; Q[c] = q
    C = pd.DataFrame(C).sort_index(); Q = pd.DataFrame(Q).reindex(C.index)
    first = {c: C[c].first_valid_index() for c in COINS}
    return C, Q, first


def prep(C, times, signal, hold, universe, first, good_high):
    """precompute per rebalance: eligible coins, signal, forward return (all info at t0 except fwd)."""
    picks = []
    for t0 in times:
        t1 = t0 + pd.Timedelta(days=hold)
        if t1 not in C.index: continue
        s = signal(t0)
        el = [c for c in universe if (t0 - first[c]).days >= 90 and np.isfinite(s.get(c, np.nan))
              and np.isfinite(C.at[t0, c]) and np.isfinite(C.at[t1, c])]
        if len(el) < 6: continue
        picks.append((t0, np.array([COINS.index(c) for c in el]), s[el].values.astype(float),
                      (C.loc[t1, el] / C.loc[t0, el] - 1).values.astype(float)))
    return picks


CST = np.array([COST[c] for c in COINS])


def run(picks, good_high, rng=None, costmult=1.0):
    wprev = np.zeros(len(COINS)); out = []
    for (t0, ix, v, fwd) in picks:
        n = len(ix); k = n // 3
        o = rng.permutation(n) if rng is not None else np.argsort(v, kind="stable")
        lo, hi = o[:k], o[-k:]
        lng, sht = (hi, lo) if good_high else (lo, hi)
        w = np.zeros(len(COINS)); w[ix[lng]] = 0.5 / k; w[ix[sht]] = -0.5 / k
        g = float((w[ix] * fwd).sum()); cst = costmult * float((np.abs(w - wprev) * CST / 2).sum())
        out.append((t0, g, g - cst)); wprev = w
    return pd.DataFrame(out, columns=["t", "gross", "net"]).set_index("t")


def ideas(C, Q, first):
    R = C.pct_change(fill_method=None); alts = [c for c in COINS if c != "BTC"]
    cov = R[alts].rolling(60, min_periods=50).cov(R["BTC"]); var = R["BTC"].rolling(60, min_periods=50).var()
    beta = cov.div(var, axis=0); resid = R[alts] - beta.mul(R["BTC"], axis=0)
    days = C.index[C.index >= pd.Timestamp("2017-12-01")]
    mons = days[days.dayofweek == 0]
    v7 = Q.rolling(7, min_periods=7).sum(); v90 = Q.shift(7).rolling(90, min_periods=80).mean() * 7
    ratio = v7 / v90; mx = R.rolling(28, min_periods=28).max()
    return {"A": dict(times=days, signal=lambda t: resid.loc[t], hold=1, universe=alts, good_high=False),
            "B": dict(times=mons, signal=lambda t: ratio.loc[t], hold=7, universe=COINS, good_high=True),
            "C": dict(times=mons, signal=lambda t: mx.loc[t], hold=7, universe=COINS, good_high=False)}


def pstats(S):
    return {pn: I.st(S[(S.index >= a) & (S.index < b)].values) for pn, (a, b) in P.items()}


if __name__ == "__main__":
    rng = np.random.default_rng(194)
    C, Q, first = panel(); ID = ideas(C, Q, first); res = {}
    for nm, kw in ID.items():
        gh = kw.pop("good_high"); pk = prep(C, first=first, good_high=gh, **kw)
        R1 = run(pk, gh); R2 = run(pk, gh, costmult=2.0)
        r = {**pstats(R1.net), "gross_bp": {pn: v["bp"] for pn, v in pstats(R1.gross).items()},
             "cost_x2": {pn: v["bp"] for pn, v in pstats(R2.net).items()}}
        p0 = list(P.values())[0][0]; m = R1.index >= p0; real = R1.gross[m].mean(); sims = []
        for _ in range(2000):
            Rs = run(pk, gh, rng=rng); sims.append(Rs.gross[Rs.index >= p0].mean())
        r["placebo_p"] = float((np.sum(np.array(sims) >= real) + 1) / 2001); r["n_periods"] = int(m.sum())
        r["sharpe_ann"] = round(float(R1.net[m].mean() / R1.net[m].std() * np.sqrt(365 / kw["hold"])), 2)
        res[nm] = r; print(nm, json.dumps(r), flush=True)
        R1.to_csv(f"{lab.HERE}/results/series_194_{nm}{'_vault' if VAULT else ''}.csv")
    if not VAULT:
        names = list(res); adj = MT.holm([res[k]["P1"]["p1"] for k in names])
        for k, h in zip(names, adj):
            r = res[k]; r["holm_P1"] = float(h)
            r["gates"] = {"g1": bool(h < 0.05), "g2": bool(r["P2"]["bp"] > 0 and r["P2"]["p1"] < 0.05), "g3": bool(r["placebo_p"] < 0.05),
                          "g4": bool(min(r["cost_x2"].values()) > 0)}
            r["PASS_dev"] = bool(all(r["gates"].values()))
        print(json.dumps({k: (round(res[k]["holm_P1"], 4), res[k]["gates"]) for k in names}))
        json.dump(res, open(f"{lab.HERE}/results/results_194.json", "w"), indent=1, default=float)
        lablog.log({"id": 194, "what": "crypto cross-sectional A residual reversal / B attention volume / C MAX lottery", "trials_added": 3,
                    "cum_trials": 350461, "passes": [k for k in names if res[k]["PASS_dev"]],
                    "summary": {k: {"P1": res[k]["P1"], "P2": res[k]["P2"], "holm": res[k]["holm_P1"], "placebo_p": res[k]["placebo_p"]} for k in names}})
