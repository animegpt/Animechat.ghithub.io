"""#188 six new strategy ideas (prereg PREREGISTRATION_188_six_ideas.md). DEV < 2024, existing data only."""
import os, sys, json
import numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lab, lablog, features149 as F, ideas170 as I

rng = np.random.default_rng(188); CACHE = {}; out = {}


def mkt(name):
    if name not in CACHE: CACHE[name] = I.market(name)
    return CACHE[name]


def evaluate(key, mk, tr):
    M, sp, kind = mkt(mk); tr = [(a, b, s) for a, b, s in tr if 0 <= a <= b < len(M.c)]
    ei = np.array([a for a, _, _ in tr]); xe = np.array([b for _, b, _ in tr]); sd = np.array([s for _, _, s in tr], float)
    g = sd * (M.c[xe] / M.o[ei] - 1); c = np.array([I.cost(sp, kind, M.o[a], M.c[b]) for a, b in zip(ei, xe)])
    t = M.idx[ei]; res = {}
    for pn, (x0, x1) in I.periods(mk, M).items():
        m = (t >= x0) & (t < x1)
        res[pn] = {"net": I.st(g[m] - c[m]), "net2x_bp": round(float((g[m] - 2 * c[m]).mean() * 1e4), 2) if m.any() else None}
        if pn == "P1" and m.sum() >= 30:
            valid = np.flatnonzero((M.idx >= x0) & (M.idx < x1)); byh = {h: valid[M.nyh[valid] == h] for h in range(24)}
            L = xe[m] - ei[m]; H = M.nyh[ei[m]]; S = sd[m]; N = len(M.c); sims = np.empty(2000)
            for k in range(2000):
                j = np.array([rng.choice(byh[h]) for h in H]); jx = np.minimum(j + L, N - 1)
                sims[k] = np.mean(S * (M.c[jx] / M.o[j] - 1))
            res[pn]["p_time"] = float((np.sum(sims >= g[m].mean()) + 1) / 2001)
    out[key] = res; print(key, res, flush=True)


# A failed breakout trap
for mk in ("XAU", "US500", "NASDAQ", "WTI", "BTC", "ETH"):
    M, _, _ = mkt(mk); W = F.williams(M); tr = []
    for j0, s, ep in zip(W.j0.values.astype(int), W.side.values, W.ep.values):
        d = M.dayof[j0]; e = M.e[d]
        if d >= 0 and j0 + 2 <= e and s * (M.c[j0 + 1] - ep) < 0: tr.append((j0 + 2, e, -s))
    evaluate(f"A_trap_{mk}", mk, tr)
# B NY first hour lead
U, _, _ = mkt("US500"); G, _, _ = mkt("XAU"); gday = {d: t for t, d in enumerate(G.days)}; hist = []; tr = []
for t, d in enumerate(U.days):
    j = U.dh[t, 9]
    if j < 0: continue
    r = U.c[j] / U.o[j] - 1
    if len(hist) >= 60:
        z = r / np.std(hist[-60:]); tg = gday.get(d)
        if abs(z) > 1.5 and tg is not None and G.dh[tg, 10] >= 0 and G.dh[tg, 14] >= G.dh[tg, 10]: tr.append((G.dh[tg, 10], G.dh[tg, 14], np.sign(r)))
    hist.append(r)
evaluate("B_lead_XAU", "XAU", tr)
# C Asia range break at London
for mk in ("XAU", "EURUSD"):
    M, _, _ = mkt(mk); tr = []
    for t in range(len(M.days)):
        a = [M.dh[t, h] for h in (19, 20, 21, 22, 23, 0, 1, 2) if M.dh[t, h] >= 0]; x = M.dh[t, 10]
        if len(a) < 6 or x < 0: continue
        hi, lo = M.h[a].max(), M.l[a].min()
        for h in (3, 4, 5):
            j = M.dh[t, h]
            if j < 0: continue
            s = 1 if M.c[j] > hi else (-1 if M.c[j] < lo else 0)
            if s:
                if j + 1 <= x: tr.append((j + 1, x, s))
                break
    evaluate(f"C_asia_{mk}", mk, tr)
# D pre-NFP
for mk in ("XAU", "US500"):
    M, _, _ = mkt(mk); di = {d: t for t, d in enumerate(M.days)}; tr = []
    for d in M.days:
        if d.dayofweek == 4 and d.day <= 7:
            tt, tf = di.get(d - pd.Timedelta(days=1)), di[d]
            if tt is not None and M.dh[tt, 15] >= 0 and M.dh[tf, 7] > M.dh[tt, 15]: tr.append((M.dh[tt, 15], M.dh[tf, 7], 1))
    evaluate(f"D_nfp_{mk}", mk, tr)
# E day after a shock
for mk in ("XAU", "US500", "NASDAQ", "WTI", "BTC", "ETH"):
    M, _, _ = mkt(mk); C = M.D.c.values; r = C[1:] / C[:-1] - 1; tr = []
    for d in range(61, len(C) - 1):
        x = r[d - 1]; sd = r[d - 61:d - 1].std()
        if abs(x) > 2 * sd: tr.append((M.s[d + 1], M.e[d + 1], np.sign(x)))
    evaluate(f"E_shock_{mk}", mk, tr)
# F turn of month
for mk in ("US500", "NASDAQ", "XAU"):
    M, _, _ = mkt(mk); D = M.days; tr = []
    for L in range(len(D) - 4):
        if D[L].month != D[L + 1].month: tr.append((M.s[L], M.e[L + 3], 1))
    evaluate(f"F_tom_{mk}", mk, tr)

keys = list(out); adj = lab.holm([out[k]["P1"]["net"]["p1"] if out[k]["P1"]["net"]["n"] >= 30 else 1 for k in keys])
for k, a in zip(keys, adj):
    r = out[k]; r["holm"] = float(a)
    r["PASS"] = bool(a < 0.05 and r["P2"]["net"]["bp"] is not None and r["P2"]["net"]["bp"] > 0 and r["P2"]["net"]["p1"] < 0.05
                     and r["P1"].get("p_time", 1) < 0.05 and r["P1"]["net2x_bp"] > 0 and r["P2"]["net2x_bp"] > 0)
    print(f"{k:16s} P1 {r['P1']['net']['bp']} t{r['P1']['net']['t']} | P2 {r['P2']['net']['bp']} t{r['P2']['net']['t']} | ptime {r['P1'].get('p_time')} | holm {a:.3f}", "PASS" if r["PASS"] else "")
json.dump(out, open(f"{lab.HERE}/results/results_188.json", "w"), indent=1, default=float)
lablog.log({"id": 188, "what": "six new strategy ideas batch", "trials_added": 20, "passes": [k for k in keys if out[k]["PASS"]]})
