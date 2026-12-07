"""#178 funding rates (prereg PREREGISTRATION_178_funding.md). DEV only (< 2024)."""
import os, sys, json, glob, zipfile
import numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lab, lablog, ideas170 as I

END = pd.Timestamp("2024-01-01"); P = {"P1": (pd.Timestamp("2020-01-01"), pd.Timestamp("2022-01-01")), "P2": (pd.Timestamp("2022-01-01"), END)}


def funding(c):
    out = []
    for f in sorted(glob.glob(f"/home/user/lab/raw/FUND/{c}USDT-fundingRate-*.zip")):
        z = zipfile.ZipFile(f); out.append(pd.read_csv(z.open(z.namelist()[0])))
    d = pd.concat(out); d.index = pd.to_datetime(d.calc_time, unit="ms").dt.round("min")
    return d.last_funding_rate.sort_index()


def daily(c, sp):
    px = lab.load_btc() if c == "BTC" else I.load_eth()
    px = px[px.index < END]
    o = px.o; days = pd.date_range("2020-01-01", END - pd.Timedelta(days=1), freq="D")
    op = o.reindex(days)                                        # open of the 00:00 UTC bar
    fr = funding(c)
    f = pd.Series([fr[(fr.index > d - pd.Timedelta(hours=24)) & (fr.index <= d)].mean() for d in days], index=days)
    mu = f.shift(1).rolling(90, min_periods=60).mean(); sd = f.shift(1).rolling(90, min_periods=60).std()
    z = (f - mu) / sd
    r = (op.shift(-1) / op - 1)                                  # 00:00 d -> 00:00 d+1
    df = pd.DataFrame({"z": z, "r": r}).dropna()
    return df, sp + 2 * lab.SLIP


def rep(T, idea):
    res = {}
    for pn, (a, b) in P.items():
        X = T[(T.t >= a) & (T.t < b)]
        res[pn] = {"net": I.st(X.net), "net2x_bp": round(float(X.net2x.mean() * 1e4), 2)}
        if pn == "P1":
            res[pn]["p_dir"] = I.tsm_placebo_p(X) if idea == "F2" else I.rand_dir_p(X.gross.values)
    return res


if __name__ == "__main__":
    out = {}
    for c, sp in (("BTC", 2e-4), ("ETH", 5e-4)):
        df, cst = daily(c, sp)
        s1 = np.where(df.z > 2, -1, np.where(df.z < -2, 1, 0)); g = s1 * df.r.values; m = s1 != 0
        T1 = pd.DataFrame({"t": df.index[m], "gross": g[m], "net": g[m] - cst, "net2x": g[m] - 2 * cst})
        s2 = -np.sign(df.z.values); fl = np.r_[0, np.abs(np.diff(s2)) > 0]; g2 = s2 * df.r.values
        T2 = pd.DataFrame({"t": df.index, "gross": g2, "net": g2 - fl * cst, "net2x": g2 - 2 * fl * cst, "side": s2, "r": df.r.values, "cpf": cst})
        for idea, T in (("F1", T1), ("F2", T2)):
            out[f"{idea}_{c}"] = rep(T, idea); print(f"{idea}_{c}", out[f"{idea}_{c}"], flush=True)
    keys = list(out); adj = lab.holm([out[k]["P1"]["net"]["p1"] if out[k]["P1"]["net"]["n"] >= 30 else 1 for k in keys])
    for k, a in zip(keys, adj):
        r = out[k]; r["holm"] = float(a)
        r["PASS"] = bool(a < 0.05 and r["P2"]["net"]["bp"] > 0 and r["P2"]["net"]["p1"] < 0.05 and r["P1"]["p_dir"] < 0.05 and r["P1"]["net2x_bp"] > 0 and r["P2"]["net2x_bp"] > 0)
        print(k, "holm", round(a, 4), "PASS" if r["PASS"] else "")
    json.dump(out, open(f"{lab.HERE}/results/results_178.json", "w"), indent=1, default=float)
    lablog.log({"id": 178, "what": "funding rates F1/F2 BTC ETH", "trials_added": 4, "passes": [k for k in keys if out[k]["PASS"]]})
