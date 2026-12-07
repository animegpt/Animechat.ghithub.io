"""#168 Malaysian SNR mechanised (prereg PREREGISTRATION_168_malaysian_snr.md). usage: python snr168.py dev|silver
Primary cost column net1 := net_c (spread + slippage, NO swap: the user's account is swap-free); net2 := lab net1 (with swap)."""
import os, sys, json
import numpy as np, pandas as pd
from numba import njit
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lab, lablog

BLK = 256
TS = {"M": 3, "W": 10, "D": 10, "4H": 10}            # time stop in L bars
PAIRS = {"P1": ("M", "D"), "P2": ("W", "4H"), "P3": ("D", "1H"), "P4": ("4H", "1H")}
HIGHER = {"P1": "P1", "P2": "P1", "P3": "P2", "P4": "P3"}


# ------------------------------------------------------------------ bars
def tf_bars(M, tf):
    """returns dict o,h,l,c,s,e (s/e = first/last hourly index) for closed TF bars built from the hourly bars of valid days."""
    j = np.flatnonzero(M.dayof >= 0); d = M.dayof[j]; key = M.days[d]
    if tf == "1H": g = j
    elif tf == "4H": g = d * 6 + ((M.nyh[j] - 17) % 24) // 4
    elif tf == "D": g = d
    elif tf == "W":
        iso = key.isocalendar(); g = (iso.year.values.astype(np.int64) * 100 + iso.week.values.astype(np.int64))
    elif tf == "M": g = key.year.values * 100 + key.month.values
    g = np.asarray(g)
    brk = np.r_[True, g[1:] != g[:-1]]; st = np.flatnonzero(brk); en = np.r_[st[1:] - 1, len(j) - 1]
    s = j[st]; e = j[en]
    o = M.o[s]; c = M.c[e]
    h = np.maximum.reduceat(M.h[j], st); l = np.minimum.reduceat(M.l[j], st)
    return dict(o=o, h=h, l=l, c=c, s=s, e=e, n=len(s))


@njit(cache=True)
def first_reach(h, l, bmax, bmin, start, lvl, up):
    """first index >= start with h>=lvl (up) or l<=lvl (down); -1 if none. block skipping."""
    n = len(h); k = start
    while k < n:
        if k % 256 == 0 and k + 256 <= n:
            b = k // 256
            if (up and bmax[b] < lvl) or ((not up) and bmin[b] > lvl):
                k += 256; continue
        if (up and h[k] >= lvl) or ((not up) and l[k] <= lvl): return k
        k += 1
    return -1


def blocks(a, f):
    n = len(a) // BLK
    return f(a[:n * BLK].reshape(n, BLK), axis=1) if n else np.zeros(0)


def levels(B):
    """all A/V/gap levels of a TF: arrays i (bar), lvl, role (+1 support, -1 resistance), kind."""
    o, c = B["o"], B["c"]; up = c > o; dn = c < o
    i = np.arange(B["n"] - 1)
    a_ = up[:-1] & dn[1:]; v_ = dn[:-1] & up[1:]; gu = up[:-1] & up[1:]; gd = dn[:-1] & dn[1:]
    role = np.where(a_ | gd, -1, np.where(v_ | gu, 1, 0))
    kind = np.where(a_, "A", np.where(v_, "V", np.where(gu, "GU", np.where(gd, "GD", ""))))
    m = role != 0
    return i[m], c[:-1][m], role[m], kind[m]


def events(B):
    """first wick touch of fresh levels (with one flip allowed). returns list of (bar m, side(+1 bull at support/-1), lvl)."""
    h, l, c = B["h"], B["l"], B["c"]
    bmax = blocks(h, np.max); bmin = blocks(l, np.min)
    I, LV, RO, _ = levels(B); out = []
    for i, lvl, role in zip(I, LV, RO):
        start = i + 2; flips = 0
        while start < B["n"]:
            up = role == -1                       # resistance: reached from below
            m = first_reach(h, l, bmax, bmin, start, lvl, up)
            if m < 0: break
            beyond = (c[m] > lvl) if up else (c[m] < lvl)
            # AUDIT FIX: the touch is an event whatever bar m closes at (its close is unknown while it is forming);
            # breakouts() cancels it if an L bar (m included) CLOSES beyond the level before the breakout close.
            out.append((m, int(role), float(lvl)))
            if not beyond or flips == 1: break
            flips = 1; role = -role; start = m + 1
    return out


def shapes(Bb):
    """B-TF A shapes (level, known-at bar q+1) and V shapes."""
    o, c = Bb["o"], Bb["c"]; up = c > o; dn = c < o
    A = np.flatnonzero(up[:-1] & dn[1:]); V = np.flatnonzero(dn[:-1] & up[1:])
    return A, V


def breakouts(M, pair):
    """QM breakouts for a pair. returns DataFrame: side, lvl (touched L level), H (broken shape level), apex, jb (hourly idx of
    breakout close), Lbar (L bar of breakout), Lend (hourly end of the window for E0)."""
    Ltf, Btf = PAIRS[pair]; BL = tf_bars(M, Ltf); BB = tf_bars(M, Btf)
    A, V = shapes(BB); ev = events(BL); rows = []
    Lbar_of = np.searchsorted(BL["s"], np.arange(len(M.c)), side="right") - 1
    Bbar_of = np.searchsorted(BB["s"], np.arange(len(M.c)), side="right") - 1
    hB, lB, cB = BB["h"], BB["l"], BB["c"]
    for (m, side, lvl) in ev:
        a, b = BL["s"][m], BL["e"][m]
        if side == 1: jt = a + int(np.argmax(M.l[a:b + 1] <= lvl))
        else: jt = a + int(np.argmax(M.h[a:b + 1] >= lvl))
        kb = Bbar_of[jt]
        if side == 1: Q, W = A, V
        else: Q, W = V, A
        qi = np.searchsorted(Q + 1, kb, side="right") - 1      # last shape with q+1 <= kb
        if qi < 0: continue
        q = Q[qi]; H = BB["c"][q]
        wi = np.searchsorted(W + 1, q, side="right") - 1        # last opposite shape before H
        if wi < 0: continue
        Lv = BB["c"][W[wi]]
        wend_L = min(m + 3, BL["n"] - 1); wend = BL["e"][wend_L]
        kmax = Bbar_of[wend]
        hit = -1
        for k in range(max(kb, q + 2), kmax + 1):
            if BB["e"][k] > wend: break
            # cancel if an L bar fully closed before this B bar's close broke the touched level
            if (side == 1 and cB[k] > H) or (side == -1 and cB[k] < H):
                hit = k; break
        if hit < 0: continue
        jb = BB["e"][hit]
        Lb = Lbar_of[jb]
        closedL = np.arange(m, Lb + 1)
        closedL = closedL[BL["e"][closedL] < jb] if len(closedL) else closedL
        if len(closedL) and ((side == 1 and (BL["c"][closedL] < lvl).any()) or (side == -1 and (BL["c"][closedL] > lvl).any())):
            continue
        seg = slice(BB["s"][q + 1], jb + 1)
        if side == 1:
            apex = M.l[seg].min()
            if not apex < Lv: continue                          # lower low required (QM)
        else:
            apex = M.h[seg].max()
            if not apex > Lv: continue
        rows.append(dict(side=side, lvl=lvl, H=H, apex=apex, jb=int(jb), Lbar=int(Lb), Lend=int(BL["e"][min(Lb + 3, BL["n"] - 1)])))
    X = pd.DataFrame(rows).sort_values("jb").drop_duplicates("jb").reset_index(drop=True)
    return X, BL


def targets_table(M, BL):
    """for target lookup: levels with known-time (hourly idx) and first-reach hourly idx after creation."""
    I, LV, RO, _ = levels(BL)
    known = BL["e"][I + 1]
    h, l = M.h, M.l; bmax = blocks(h, np.max); bmin = blocks(l, np.min)
    # price right after creation is below a level if c[i+1] < lvl
    cnext = BL["c"][I + 1]; above = LV > cnext
    reach = np.array([first_reach(h, l, bmax, bmin, int(k) + 1, float(v), bool(u)) for k, v, u in zip(known, LV, above)])
    reach = np.where(reach < 0, len(h) + 10, reach)
    return known, LV, above, reach


def nearest_target(tt, j0, ep, side):
    known, LV, above, reach = tt
    ok = (known < j0) & (reach > j0)
    if side == 1: c = LV[ok & above & (LV > ep)]; return c.min() if len(c) else np.nan
    c = LV[ok & (~above) & (LV < ep)]; return c.max() if len(c) else np.nan


def run_variant(M, pair, X, BL, tt, entry, stop, align, Xhi):
    rows = []; busy = -1
    sp = M.spec["spread"]; ts = TS[PAIRS[pair][0]]
    hi_j = Xhi.jb.values if Xhi is not None else None
    for r in X.itertuples():
        side = r.side
        if align == "A1":
            k = np.searchsorted(hi_j, r.jb, side="left") - 1     # latest higher-pair breakout strictly before
            if k < 0 or Xhi.side.values[k] != side: continue
        if entry == "E1":
            j0 = r.jb + 1
            if j0 >= len(M.c) or j0 <= busy: continue
            ep = M.o[j0]
        else:
            j0 = -1
            for j in range(r.jb + 1, min(r.Lend, len(M.c) - 1) + 1):
                if (side == 1 and M.l[j] <= r.H) or (side == -1 and M.h[j] >= r.H): j0 = j; break
            if j0 < 0 or j0 <= busy: continue
            ep = min(r.H, M.o[j0]) if side == 1 else max(r.H, M.o[j0])
        s1 = ep * (1 - side * 0.00125)
        st = s1 if stop == "S1" else (min(s1, r.apex * (1 - 0.0002)) if side == 1 else max(s1, r.apex * (1 + 0.0002)))
        tg = nearest_target(tt, j0, ep, side)
        Lb = np.searchsorted(BL["s"], j0, side="right") - 1
        jx = BL["e"][min(Lb + ts, BL["n"] - 1)]
        xj, xp, how = lab.run_exit(M.o, M.h, M.l, M.c, j0, side, float(st), float(tg), int(jx), True)
        if M.dayof[j0] < 0 or M.dayof[xj] < 0: continue
        row = lab.trade_row(M, side, j0, ep, xj, xp, how=how)
        cc = 0.5 * sp / ep + 0.5 * sp / xp + 2 * lab.SLIP
        row["net2"] = row["net1"]; row["net1"] = row["gross"] - cc
        row["R"] = side * (xp - ep) / abs(ep - st)
        rows.append(row); busy = xj
    return pd.DataFrame(rows)


VARS = [(p, e, s, a) for p in PAIRS for e in ("E1", "E0") for s in ("S1", "S2") for a in ("A0", "A1")]

if __name__ == "__main__":
    which = sys.argv[1]; out = {}
    if which == "dev":
        M = lab.Mkt(lab.load_hourly("XAUUSD")); P = {"disc": lab.DISC, "conf": lab.CONF}
    else:
        M = lab.Mkt(lab.load_hourly("XAGUSD", vault=True), "XAGUSD"); P = {"silver_2017_2023": lab.CONF}
    BO = {}; BLs = {}; TT = {}
    for p in PAIRS:
        BO[p], BLs[p] = breakouts(M, p); TT[p] = targets_table(M, BLs[p])
        print(p, "breakouts", len(BO[p]), "bull", int((BO[p].side == 1).sum()), flush=True)
    allT = {}
    for v in VARS:
        p, e, s, a = v; name = "_".join(v)
        T = run_variant(M, p, BO[p], BLs[p], TT[p], e, s, a, BO[HIGHER[p]] if p != "P1" else BO["P1"])
        allT[name] = T; out[name] = {}
        for pn, per in P.items():
            sm = lab.summ(M, T, per, two_sided=True, nsim=2000) if len(T) else {"n": 0}
            X = lab.period(T, per) if len(T) else T
            if sm.get("n", 0) >= 10:
                sm["avgR"] = round(float(X.R.mean()), 3); sm["tp_rate"] = round(float((X.how == 2).mean()), 3); sm["sl_rate"] = round(float((X.how == 1).mean()), 3)
            out[name][pn] = sm
            if sm.get("n", 0) >= 10:
                print(name, pn, "n", sm["n"], "netc", sm["net1"]["bp"], "t", sm["net1"]["t"], "win", sm["win"], "R", sm["avgR"],
                      "prand", round(sm["p_rand"], 3), "ptime", round(sm["p_time"], 3), flush=True)
            else: print(name, pn, "n", sm.get("n"), flush=True)
    if which == "dev":
        names = ["_".join(v) for v in VARS]
        p = [out[n]["disc"]["net1"]["p1"] if out[n]["disc"].get("n", 0) >= 30 else 1.0 for n in names]
        adj = lab.holm(p)
        for n, a_ in zip(names, adj): out[n]["holm_disc"] = float(a_)
        for n in names:
            print(n, "holm", round(out[n]["holm_disc"], 4), "conf", out[n]["conf"].get("net1", {}).get("bp"), out[n]["conf"].get("net1", {}).get("p1"))
        for n, T in allT.items():
            if len(T): T.to_parquet(f"/home/user/lab/cache/snr168_{n}.parquet")
    json.dump(out, open(f"{lab.HERE}/results/results_168_{which}.json", "w"), indent=1, default=float)
    lablog.log({"id": 168, "what": f"Malaysian SNR mechanised {which}", "trials_added": 32 if which == "dev" else 0,
                "file": f"results/results_168_{which}.json"})
