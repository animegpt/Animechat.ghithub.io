"""#170 idea batch (prereg PREREGISTRATION_170_idea_batch.md). usage: python ideas170.py . Dev data only (< 2024)."""
import os, sys, json, glob, zipfile
import numpy as np, pandas as pd
from scipy import stats
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lab, lablog

MK = {"XAU": ("XAUUSD", 0.24, "abs"), "US500": ("USA500IDXUSD", 0.6, "abs"), "NASDAQ": ("USATECHIDXUSD", 2.0, "abs"),
      "WTI": ("LIGHTCMDUSD", 0.04, "abs"), "USDJPY": ("USDJPY", 0.012, "abs"), "EURUSD": ("EURUSD", 0.0001, "abs"),
      "BTC": ("BTCUSD", 6.40, "abs"), "ETH": ("ETHUSD", 5e-4, "frac"), "XAG": ("XAGUSD", 0.025, "abs")}
END = pd.Timestamp("2024-01-01")


def load_eth():
    out = []
    for f in sorted(glob.glob(f"{lab.RAW}/CRYPTO_ETH/*.zip")):
        z = zipfile.ZipFile(f); x = pd.read_csv(z.open(z.namelist()[0]), header=None)
        ts = x[0].astype(np.int64); ts = np.where(ts > 1e14, ts // 1000, ts)
        out.append(pd.DataFrame({"o": x[1].values, "h": x[2].values, "l": x[3].values, "c": x[4].values, "v": x[5].values}, index=pd.to_datetime(ts, unit="ms")))
    df = pd.concat(out).sort_index(); return df[~df.index.duplicated()]


def market(name):
    inst, sp, kind = MK[name]
    if inst not in lab.SPEC: lab.SPEC[inst] = dict(point=1e3, spread=0.0, swap_long=0.0)
    if name == "BTC": df = lab.load_btc()
    elif name == "ETH": df = load_eth()
    else:
        if name == "XAG":
            for f in (f"{lab.CACHE}/XAGUSD_BID_dev.parquet", f"{lab.CACHE}/XAGUSD_BID_vault.parquet"):
                if os.path.exists(f): os.remove(f)
        df = lab.load_hourly(inst, vault=False)
        if name not in ("XAU", "EURUSD", "XAG"): df = df[df.index >= "2012-01-01"]
    df = df[df.index < END]
    return lab.Mkt(df, inst), sp, kind


def periods(name, M):
    if name in ("XAU", "XAG"): return {"P1": lab.DISC, "P2": lab.CONF}
    a = max(M.days[0], pd.Timestamp("2012-01-01"))
    return {"P1": (a, pd.Timestamp("2019-01-01")), "P2": (pd.Timestamp("2019-01-01"), END)}


def cost(sp, kind, ep, xp):
    return (sp if kind == "frac" else 0.5 * sp / ep + 0.5 * sp / xp) + 2 * lab.SLIP


def st(x):
    x = np.asarray(x, float); t = lab.tstat(x)
    return {"n": len(x), "bp": round(float(x.mean() * 1e4), 3) if len(x) else None, "t": round(t, 2), "p1": float(stats.t.sf(t, max(len(x) - 1, 1)))}


def rand_dir_p(g, nsim=4000, seed=1):
    rng = np.random.default_rng(seed); g = np.asarray(g)
    sims = (np.where(rng.random((nsim, len(g))) < 0.5, 1, -1) * np.abs(g)).mean(1)
    return float((np.sum(sims >= g.mean()) + 1) / (nsim + 1))


# --------------------------------------------------------------- ideas -> DataFrame(t, gross, net, net2x)
def im(M, sp, kind):
    rows = []
    for t in range(1, len(M.days)):
        a = M.dh[t - 1, 15]; b = M.dh[t, 9]; j = M.dh[t, 15]
        if a < 0 or b < 0 or j < 0 or not (a < b < j): continue
        s = np.sign(M.c[b] / M.c[a] - 1)
        if s == 0: continue
        g = s * (M.c[j] / M.o[j] - 1); c = cost(sp, kind, M.o[j], M.c[j])
        rows.append((M.days[t], g, g - c, g - 2 * c))
    return pd.DataFrame(rows, columns=["t", "gross", "net", "net2x"])


def tsm(M, sp, kind):
    C = M.D.c.values; days = M.days
    side = np.zeros(len(C))
    side[61:] = np.sign(C[60:-1] / C[:-61] - 1)
    r = np.r_[0, C[1:] / C[:-1] - 1]
    flip = np.r_[0, np.abs(np.diff(side)) > 0].astype(float)
    cpf = np.array([cost(sp, kind, C[i], C[i]) for i in range(len(C))])
    g = side * r; net = g - flip * cpf; net2 = g - 2 * flip * cpf
    m = np.arange(len(C)) >= 62
    return pd.DataFrame({"t": days[m], "gross": g[m], "net": net[m], "net2x": net2[m], "side": side[m], "r": r[m], "cpf": cpf[m]})


def wkg(M, sp, kind):
    rows = []
    for t in range(1, len(M.days)):
        if M.days[t].dayofweek != 0: continue
        s0 = M.s[t]; pe = M.e[t - 1]; jx = s0 + 5
        if jx > M.e[t]: continue
        gap = M.o[s0] / M.c[pe] - 1
        if abs(gap) <= 0.001: continue
        side = -np.sign(gap); g = side * (M.c[jx] / M.o[s0] - 1); c = cost(sp, kind, M.o[s0], M.c[jx])
        rows.append((M.days[t], g, g - c, g - 2 * c))
    return pd.DataFrame(rows, columns=["t", "gross", "net", "net2x"])


def gsr(MG, MS):
    G = MG.D.c; S = MS.D.c; d = G.index.intersection(S.index); G = G.loc[d]; S = S.loc[d]
    lr = np.log(G / S); z = ((lr - lr.rolling(60).mean()) / lr.rolling(60).std()).values
    gR = G.pct_change().values; sR = S.pct_change().values; rows = []; pos = 0; age = 0
    cg = 0.24 / G.values; cs = 0.025 / S.values
    for i in range(61, len(d)):
        if pos != 0:                                    # day i return of a position opened at close i-1 or earlier
            g = pos * 0.5 * (gR[i] - sR[i]); age += 1
            close = (np.sign(z[i]) != np.sign(z[i - age]) if False else False)
            rows.append([d[i], g, g, g]);
            if (pos == -1 and z[i] <= 0) or (pos == 1 and z[i] >= 0) or age >= 20:
                c = 0.5 * (cg[i] + cs[i]) + 2 * lab.SLIP; rows[-1][2] -= c; rows[-1][3] -= 2 * c; pos = 0; age = 0
            continue
        if z[i] > 2: pos = -1
        elif z[i] < -2: pos = 1
        if pos != 0:
            c = 0.5 * (cg[i] + cs[i]) + 2 * lab.SLIP; rows.append([d[i], 0.0, -c, -2 * c]); age = 0
    return pd.DataFrame(rows, columns=["t", "gross", "net", "net2x"])


def tsm_placebo_p(T, nsim=2000, seed=3):
    rng = np.random.default_rng(seed); s = T.side.values; r = T.r.values; cpf = T.cpf.values; n = len(s)
    obs = T.net.mean(); cnt = 0
    for _ in range(nsim):
        k = rng.integers(30, n - 30); ss = np.roll(s, k); fl = np.r_[0, np.abs(np.diff(ss)) > 0]
        cnt += ((ss * r - fl * cpf).mean() >= obs)
    return float((cnt + 1) / (nsim + 1))


if __name__ == "__main__":
    tests = [("IM", m) for m in ("US500", "NASDAQ", "XAU", "WTI", "BTC", "ETH")] + \
            [("TSM", m) for m in ("XAU", "US500", "NASDAQ", "WTI", "USDJPY", "EURUSD", "BTC", "ETH")] + \
            [("GSR", "XAU")] + [("WKG", m) for m in ("XAU", "US500", "NASDAQ", "WTI")]
    cache = {}; out = {}
    for idea, mk in tests:
        if mk not in cache: cache[mk] = market(mk)
        M, sp, kind = cache[mk]; P = periods(mk, M)
        if idea == "IM": T = im(M, sp, kind)
        elif idea == "TSM": T = tsm(M, sp, kind)
        elif idea == "WKG": T = wkg(M, sp, kind)
        else:
            try:
                MS, _, _ = market("XAG")
                if MS.days[0] > pd.Timestamp("2009-01-01"): raise RuntimeError(f"silver starts {MS.days[0]}")
                T = gsr(M, MS)
            except Exception as e:
                out["GSR_XAU"] = {"not_run": str(e)}; print("GSR not run:", e); continue
        r = {}
        for pn, (a, b) in P.items():
            X = T[(T.t >= a) & (T.t < b)]
            r[pn] = {"net": st(X.net), "gross_bp": round(float(X.gross.mean() * 1e4), 3), "net2x_bp": round(float(X.net2x.mean() * 1e4), 3)}
            if pn == "P1":
                r[pn]["p_dir"] = tsm_placebo_p(X) if idea == "TSM" else rand_dir_p(X.gross.values)
        key = f"{idea}_{mk}"; out[key] = r
        print(key, "P1", r["P1"]["net"], "x2", r["P1"]["net2x_bp"], "pdir", round(r["P1"]["p_dir"], 3), "| P2", r["P2"]["net"], "x2", r["P2"]["net2x_bp"], flush=True)
    keys = [k for k in out if "not_run" not in out[k]]
    pv = [out[k]["P1"]["net"]["p1"] if out[k]["P1"]["net"]["n"] >= 30 else 1.0 for k in keys]
    adj = lab.holm(pv + [1.0] * (19 - len(keys)))[:len(keys)]          # not-run tests count as p = 1 (Holm stays m = 19)
    for k, a in zip(keys, adj):
        r = out[k]; r["holm_P1"] = float(a)
        r["PASS"] = bool(a < 0.05 and r["P2"]["net"]["bp"] > 0 and r["P2"]["net"]["p1"] < 0.05 and r["P1"]["p_dir"] < 0.05
                         and r["P1"]["net2x_bp"] > 0 and r["P2"]["net2x_bp"] > 0)
        print(k, "holm", round(a, 4), "PASS" if r["PASS"] else "")
    json.dump(out, open(f"{lab.HERE}/results/results_170.json", "w"), indent=1, default=float)
    lablog.log({"id": 170, "what": "idea batch IM/TSM/GSR/WKG", "trials_added": 19, "file": "results/results_170.json",
                "passes": [k for k in keys if out[k]["PASS"]]})
