"""#172 Williams at 4H / weekly windows (prereg PREREGISTRATION_172_williams_horizons.md)."""
import os, sys, json
import numpy as np, pandas as pd
from scipy import stats
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lab, lablog, snr168 as S, ideas170 as I


def wtrades(M, tf, cost_fn):
    B = S.tf_bars(M, tf); rows = []
    for w in range(1, B["n"]):
        r1 = B["h"][w - 1] - B["l"][w - 1]
        if r1 <= 0: continue
        s, e = B["s"][w], B["e"][w]
        if (M.dayof[s:e + 1] < 0).any(): continue                 # window must be made of valid bars only
        O = B["o"][w]
        r = lab.oco_stop_trade(M, s, e, [(1, O + 0.6 * r1, None, None), (-1, O - 0.6 * r1, None, None)], lambda j, e=e: e)
        if r is None: continue
        c = cost_fn(r["ep"], r["xp"]); r["net"] = r["gross"] - c; r["net2x"] = r["gross"] - 2 * c
        rows.append(r)
    T = pd.DataFrame(rows); T["t"] = pd.to_datetime(T.t); return T


if __name__ == "__main__":
    out = {}; tests = [("W4H", "XAU"), ("W4H", "BTC"), ("W4H", "ETH"), ("WW", "XAU")]
    for kind, mk in tests:
        M, sp, k = I.market(mk); P = I.periods(mk, M)
        cf = (lambda ep, xp: 0.24 / 4000 + 2 * lab.SLIP) if mk == "XAU" else (lambda ep, xp, sp=sp, k=k: I.cost(sp, k, ep, xp))
        T = wtrades(M, "4H" if kind == "W4H" else "W", cf); r = {}
        for pn, (a, b) in P.items():
            X = T[(T.t >= a) & (T.t < b)]
            r[pn] = {"net": I.st(X.net), "gross_bp": round(float(X.gross.mean() * 1e4), 2), "net2x_bp": round(float(X.net2x.mean() * 1e4), 2)}
            if pn == "P1": r[pn]["p_dir"] = I.rand_dir_p(X.gross.values)
        out[f"{kind}_{mk}"] = r
        print(kind, mk, "P1", r["P1"]["net"], "gross", r["P1"]["gross_bp"], "x2", r["P1"]["net2x_bp"], "pdir", round(r["P1"]["p_dir"], 3),
              "| P2", r["P2"]["net"], "x2", r["P2"]["net2x_bp"], flush=True)
    keys = list(out); adj = lab.holm([out[k]["P1"]["net"]["p1"] for k in keys])
    for k, a in zip(keys, adj):
        r = out[k]; r["holm"] = float(a)
        r["PASS"] = bool(a < 0.05 and r["P2"]["net"]["bp"] > 0 and r["P2"]["net"]["p1"] < 0.05 and r["P1"]["p_dir"] < 0.05 and r["P1"]["net2x_bp"] > 0 and r["P2"]["net2x_bp"] > 0)
        print(k, "holm", round(a, 4), "PASS" if r["PASS"] else "")
    json.dump(out, open(f"{lab.HERE}/results/results_172.json", "w"), indent=1, default=float)
    lablog.log({"id": 172, "what": "Williams 4H/weekly windows", "trials_added": 4, "file": "results/results_172.json", "passes": [k for k in keys if out[k]["PASS"]]})
