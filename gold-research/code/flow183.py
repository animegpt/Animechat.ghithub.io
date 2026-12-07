"""#183 pressure & absorption with Binance taker flow (prereg PREREGISTRATION_183_pressure_absorption.md). DEV < 2024."""
import os, sys, json, glob, zipfile
import numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lab, lablog, features149 as F, ideas170 as I

END = pd.Timestamp("2024-01-01")
P = {"P1": (pd.Timestamp("2018-01-01"), pd.Timestamp("2021-01-01")), "P2": (pd.Timestamp("2021-01-01"), END)}


def load(c):
    d = f"{lab.RAW}/BTC" if c == "BTC" else f"{lab.RAW}/CRYPTO_ETH"; out = []
    for f in sorted(glob.glob(f"{d}/*.zip")):
        z = zipfile.ZipFile(f); x = pd.read_csv(z.open(z.namelist()[0]), header=None)
        ts = x[0].astype(np.int64); ts = np.where(ts > 1e14, ts // 1000, ts)
        out.append(pd.DataFrame({"o": x[1].values, "h": x[2].values, "l": x[3].values, "c": x[4].values, "v": x[5].values, "tb": x[9].values},
                                index=pd.to_datetime(ts, unit="ms")))
    df = pd.concat(out).sort_index(); df = df[~df.index.duplicated()]
    return df[df.index < END]


def features(df):
    v = df.v.replace(0, np.nan); I_ = (2 * df.tb - v) / v
    Pr = I_ * v / v.shift(1).rolling(720, min_periods=500).mean()
    zP = Pr / Pr.shift(1).rolling(720, min_periods=500).std()
    r = np.log(df.c / df.o); zR = r / r.shift(1).rolling(720, min_periods=500).std()
    return I_.values, zP.values, zR.values


def event_trades(df, sig, h, cst):
    o = df.o.values; N = len(o); rows = []; busy = -1
    for t in np.flatnonzero(sig != 0):
        if t + 1 + h >= N or t + 1 <= busy: continue
        s = sig[t]; ep, xp = o[t + 1], o[t + 1 + h]; g = s * (xp / ep - 1)
        rows.append((df.index[t + 1], g, g - cst, g - 2 * cst)); busy = t + 1 + h
    return pd.DataFrame(rows, columns=["t", "gross", "net", "net2x"])


def rep(T):
    res = {}
    for pn, (a, b) in P.items():
        X = T[(T.t >= a) & (T.t < b)]
        res[pn] = {"net": I.st(X.net), "net2x_bp": round(float(X.net2x.mean() * 1e4), 2)}
        if pn == "P1": res[pn]["p_dir"] = I.rand_dir_p(X.gross.values)
    return res


if __name__ == "__main__":
    out = {}
    for c, sp in (("BTC", 2e-4), ("ETH", 5e-4)):
        df = load(c); cst = sp + 2 * lab.SLIP; I_, zP, zR = features(df)
        sgnI = np.sign(I_); ok = np.isfinite(zP) & np.isfinite(zR)
        absorb = ok & (np.abs(zP) > 2) & (zR * sgnI < 0.25)
        effic = ok & (np.abs(zP) > 2) & (zR * sgnI > 1.5)
        for name, sig, h in ((f"A4_{c}", np.where(absorb, -sgnI, 0), 4), (f"A24_{c}", np.where(absorb, -sgnI, 0), 24), (f"C4_{c}", np.where(effic, sgnI, 0), 4)):
            T = event_trades(df, sig, h, cst); out[name] = rep(T); print(name, out[name], flush=True)
        # W: Williams breakout confirmation as an exit rule
        inst = f"{c}USD"; lab.SPEC[inst] = dict(point=1.0, spread=0.0, swap_long=0.0)
        M = lab.Mkt(df[["o", "h", "l", "c", "v"]], inst); W = F.williams(M); W["t"] = pd.to_datetime(W.t)
        cw = lambda ep, xp: (0.5 * 6.40 / ep + 0.5 * 6.40 / xp if c == "BTC" else sp) + 2 * lab.SLIP
        W["net"] = [g - cw(e, x) for g, e, x in zip(W.gross, W.ep, W.xp)]
        real = (I_[W.j0.values] * W.side.values) > 0
        cj = df.c.values[W.j0.values]
        mod_g = np.where(real, W.gross.values, W.side.values * (cj / W.ep.values - 1))
        mod_net = mod_g - np.array([cw(e, x) for e, x in zip(W.ep.values, np.where(real, W.xp.values, cj))])
        W["mod"] = mod_net; W["impr"] = W["mod"] - W["net"]; W["real"] = real
        res = {}
        for pn, (a, b) in P.items():
            X = W[(W.t >= a) & (W.t < b)]
            res[pn] = {"base_bp": round(float(X.net.mean() * 1e4), 2), "mod": I.st(X["mod"]), "impr": I.st(X.impr),
                       "kept_bp": round(float(X[X.real].net.mean() * 1e4), 2), "dropped_bp": round(float(X[~X.real].net.mean() * 1e4), 2),
                       "frac_real": round(float(X.real.mean()), 2)}
        res["P1"]["net"] = res["P1"]["impr"]; res["P2"]["net"] = res["P2"]["impr"]
        out[f"W_{c}"] = res; print(f"W_{c}", res, flush=True)
    keys = list(out); adj = lab.holm([out[k]["P1"]["net"]["p1"] if out[k]["P1"]["net"]["n"] >= 30 else 1 for k in keys])
    for k, a in zip(keys, adj):
        r = out[k]; r["holm"] = float(a)
        if k.startswith("W_"):
            ok = a < 0.05 and r["P2"]["impr"]["bp"] > 0 and r["P2"]["impr"]["p1"] < 0.05 and all(r[p]["kept_bp"] > r[p]["dropped_bp"] and r[p]["kept_bp"] > 0 for p in P)
        else:
            ok = a < 0.05 and r["P2"]["net"]["bp"] > 0 and r["P2"]["net"]["p1"] < 0.05 and r["P1"]["p_dir"] < 0.05 and r["P1"]["net2x_bp"] > 0 and r["P2"]["net2x_bp"] > 0
        r["PASS"] = bool(ok); print(k, "holm", round(a, 4), "PASS" if ok else "")
    json.dump(out, open(f"{lab.HERE}/results/results_183.json", "w"), indent=1, default=float)
    lablog.log({"id": 183, "what": "pressure & absorption (taker flow)", "trials_added": 8, "passes": [k for k in keys if out[k]["PASS"]]})
