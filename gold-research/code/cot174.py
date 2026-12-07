"""#174 COT gold (prereg PREREGISTRATION_174_cot.md)."""
import os, sys, json
import numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lab, lablog, ideas170 as I

d = pd.DataFrame(json.load(open("/home/user/lab/raw/COT/gold_disagg.json")))
d["D"] = pd.to_datetime(d.report_date_as_yyyy_mm_dd)
f = lambda c: pd.to_numeric(d[c], errors="coerce")
d["oi"] = f("open_interest_all"); d["hp"] = (f("prod_merc_positions_long") - f("prod_merc_positions_short")) / d.oi
d["mm"] = f("m_money_positions_long_all") - f("m_money_positions_short_all"); d["mmo"] = d.mm / d.oi
d = d.sort_values("D").drop_duplicates("D").reset_index(drop=True)
d["c1"] = np.where(d.hp < d.hp.shift(1).rolling(156, min_periods=156).median(), 1, -1)
d.loc[d.hp.shift(1).rolling(156, min_periods=156).median().isna(), "c1"] = 0
d["c2"] = -np.sign(d.mm.diff())
z = (d.mmo - d.mmo.shift(1).rolling(156, min_periods=156).mean()) / d.mmo.shift(1).rolling(156, min_periods=156).std()
d["c3"] = np.where(z > 1.5, -1, np.where(z < -1.5, 1, 0))

M = lab.Mkt(lab.load_hourly("XAUUSD")); days = M.days
iso = days.isocalendar(); wk = (iso.year.values * 100 + iso.week.values)
cst = 0.24 / 4000 + 2 * lab.SLIP; out = {}
P = {"P1": (pd.Timestamp("2006-06-01"), lab.CONF[0]), "P2": lab.CONF}
for sig in ("c1", "c2", "c3"):
    rows = []
    for _, r in d.iterrows():
        s = r[sig]
        if s == 0 or np.isnan(s): continue
        rel = r.D + pd.Timedelta(days=3, hours=15, minutes=30)                # Friday 15:30 ET publication
        k0 = np.searchsorted(days, (rel + pd.Timedelta(days=1)).normalize(), side="left")   # first day key after Friday
        if k0 >= len(days): continue
        w = wk[k0]; ks = np.flatnonzero(wk == w); ks = ks[ks >= k0]
        if len(ks) == 0 or days[ks[0]] - rel > pd.Timedelta(days=4): continue
        j0 = M.s[ks[0]]; jx = M.e[ks[-1]]
        g = s * (M.c[jx] / M.o[j0] - 1)
        rows.append((days[ks[0]], g, g - cst, g - 2 * cst))
    T = pd.DataFrame(rows, columns=["t", "gross", "net", "net2x"]); res = {}
    for pn, (a, b) in P.items():
        X = T[(T.t >= a) & (T.t < b)]
        res[pn] = {"net": I.st(X.net), "net2x_bp": round(float(X.net2x.mean() * 1e4), 2)}
        if pn == "P1": res[pn]["p_dir"] = I.rand_dir_p(X.gross.values)
    out[sig] = res; print(sig, res, flush=True)
keys = list(out); adj = lab.holm([out[k]["P1"]["net"]["p1"] for k in keys])
for k, a in zip(keys, adj):
    r = out[k]; r["holm"] = float(a)
    r["PASS"] = bool(a < 0.05 and r["P2"]["net"]["bp"] > 0 and r["P2"]["net"]["p1"] < 0.05 and r["P1"]["p_dir"] < 0.05 and r["P1"]["net2x_bp"] > 0 and r["P2"]["net2x_bp"] > 0)
    print(k, "holm", round(a, 4), "PASS" if r["PASS"] else "")
json.dump(out, open(f"{lab.HERE}/results/results_174.json", "w"), indent=1, default=float)
lablog.log({"id": 174, "what": "COT gold C1-C3", "trials_added": 3, "file": "results/results_174.json", "passes": [k for k in keys if out[k]["PASS"]]})
