"""#169 SNR premise (fresh level vs placebo) + chapter-6 continuation. prereg PREREGISTRATION_169_snr_premise_continuation.md
usage: python snr169.py dev|silver . net1 := net_c (swap-free)."""
import os, sys, json
import numpy as np, pandas as pd
from scipy import stats
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lab, lablog, snr168 as S


def placebo_levels(B):
    o, h, l, c = B["o"], B["h"], B["l"], B["c"]
    i = np.arange(B["n"] - 1); lv = 0.5 * (h[:-1] + l[:-1])
    role = np.where(c[1:] > lv, 1, -1)
    return i, lv, role


def touches(M, B, I, LV, RO):
    """first touch (one flip allowed, same rule as #168) -> list of (jt hourly, side, lvl)."""
    h, l, c = B["h"], B["l"], B["c"]; bmax = S.blocks(h, np.max); bmin = S.blocks(l, np.min); out = []
    for i, lvl, role in zip(I, LV, RO):
        start = i + 2; flips = 0
        while start < B["n"]:
            up = role == -1
            m = S.first_reach(h, l, bmax, bmin, start, lvl, up)
            if m < 0: break
            a, b = B["s"][m], B["e"][m]
            jt = a + int(np.argmax(M.l[a:b + 1] <= lvl)) if role == 1 else a + int(np.argmax(M.h[a:b + 1] >= lvl))
            out.append((int(jt), int(role), float(lvl)))
            beyond = (c[m] > lvl) if up else (c[m] < lvl)
            if not beyond or flips == 1: break
            flips = 1; role = -role; start = m + 1
    return out


def premise_trades(M, ev, hz):
    rows = []; sp = M.spec["spread"]; N = len(M.c)
    for jt, side, lvl in ev:
        jx = jt + hz
        if jx >= N or M.dayof[jt] < 0 or M.dayof[jx] < 0: continue
        ep = min(lvl, M.o[jt]) if side == 1 else max(lvl, M.o[jt])
        r = lab.trade_row(M, side, jt, ep, jx, M.c[jx])
        r["net2"] = r["net1"]; r["net1"] = r["gross"] - (0.5 * sp / ep + 0.5 * sp / M.c[jx] + 2 * lab.SLIP)
        rows.append(r)
    return pd.DataFrame(rows)


def welch(a, b):
    t, p = stats.ttest_ind(a, b, equal_var=False)
    return float(t), float(p / 2 if t > 0 else 1 - p / 2)


def continuation(M, BO, ev, Ttab, stop_pct):
    """BO: P3 breakouts (sorted by jb). ev: touches on TF C sorted by jt."""
    rows = []; busy = -1; sp = M.spec["spread"]
    jbs = BO.jb.values; sides = BO.side.values
    ev = sorted(ev)
    for jt, role, lvl in ev:
        k = np.searchsorted(jbs, jt, side="left") - 1          # latest P3 breakout strictly before the touch
        if k < 0 or jt <= busy: continue
        d0 = M.dayof[jbs[k]]
        if d0 < 0 or M.dayof[jt] < 0 or M.dayof[jt] > d0 + 5: continue
        side = sides[k]
        if role != side: continue                               # support in a bull storyline / resistance in a bear one
        endd = min(d0 + 5, len(M.e) - 1)
        if k + 1 < len(jbs) and sides[k + 1] != side: jend = min(M.e[endd], jbs[k + 1])
        else: jend = M.e[endd]
        jend = max(jend, jt)                                    # AUDIT: never skip on same-hour future info
        ep = min(lvl, M.o[jt]) if side == 1 else max(lvl, M.o[jt])
        st = ep * (1 - side * stop_pct); tg = S.nearest_target(Ttab, jt, ep, side)
        xj, xp, how = lab.run_exit(M.o, M.h, M.l, M.c, jt, side, float(st), float(tg), int(jend), True)
        if M.dayof[xj] < 0: continue
        r = lab.trade_row(M, side, jt, ep, xj, xp, how=how)
        r["net2"] = r["net1"]; r["net1"] = r["gross"] - (0.5 * sp / ep + 0.5 * sp / xp + 2 * lab.SLIP)
        rows.append(r); busy = xj
    return pd.DataFrame(rows)


if __name__ == "__main__":
    which = sys.argv[1]; out = {}
    if which == "dev":
        M = lab.Mkt(lab.load_hourly("XAUUSD")); P = {"disc": lab.DISC, "conf": lab.CONF}
    else:
        M = lab.Mkt(lab.load_hourly("XAGUSD", vault=True), "XAGUSD"); P = {"silver_2017_2023": lab.CONF}
    B = {tf: S.tf_bars(M, tf) for tf in ("1H", "4H", "D", "W")}
    EV = {}
    for tf in B:
        I, LV, RO, _ = S.levels(B[tf]); EV[tf] = touches(M, B[tf], I, LV, RO)
        Ip, LVp, ROp = placebo_levels(B[tf]); EVp = touches(M, B[tf], Ip, LVp, ROp)
        for hz in (4, 24):
            Tf = premise_trades(M, EV[tf], hz); Tp = premise_trades(M, EVp, hz); name = f"prem_{tf}_h{hz}"; out[name] = {}
            for pn, per in P.items():
                a = lab.period(Tf, per).net1.values; b = lab.period(Tp, per).net1.values
                t, p = welch(a, b)
                out[name][pn] = {"n_fresh": len(a), "fresh_bp": round(a.mean() * 1e4, 2), "fresh_t": round(lab.tstat(a), 2),
                                 "gross_fresh_bp": round(lab.period(Tf, per).gross.mean() * 1e4, 2),
                                 "n_plac": len(b), "plac_bp": round(b.mean() * 1e4, 2), "diff_bp": round((a.mean() - b.mean()) * 1e4, 2),
                                 "diff_t": round(t, 2), "p1": p}
                print(name, pn, out[name][pn], flush=True)
    BO, BL = S.breakouts(M, "P3"); Tt = S.targets_table(M, BL)
    for tf in ("4H", "1H"):
        for xn, xs in (("X1", 0.00125), ("X2", 0.005)):
            T = continuation(M, BO, EV[tf], Tt, xs); name = f"cont_{tf}_{xn}"; out[name] = {}
            for pn, per in P.items():
                sm = lab.summ(M, T, per, two_sided=True, nsim=2000); out[name][pn] = sm
                if sm.get("n", 0) >= 10:
                    print(name, pn, "n", sm["n"], "netc", sm["net1"]["bp"], "t", sm["net1"]["t"], "win", sm["win"], "prand", round(sm["p_rand"], 3), "ptime", round(sm["p_time"], 3), flush=True)
    if which == "dev":
        pn_ = [k for k in out if k.startswith("prem_")]; adj = lab.holm([out[k]["disc"]["p1"] for k in pn_])
        for k, a in zip(pn_, adj): out[k]["holm_disc"] = float(a); print(k, "holm", round(a, 4))
        cn_ = [k for k in out if k.startswith("cont_")]; adj = lab.holm([out[k]["disc"]["net1"]["p1"] if out[k]["disc"].get("n", 0) >= 30 else 1 for k in cn_])
        for k, a in zip(cn_, adj): out[k]["holm_disc"] = float(a); print(k, "holm", round(a, 4))
    json.dump(out, open(f"{lab.HERE}/results/results_169_{which}.json", "w"), indent=1, default=float)
    lablog.log({"id": 169, "what": f"SNR premise + continuation {which}", "trials_added": 12 if which == "dev" else 0,
                "file": f"results/results_169_{which}.json"})
