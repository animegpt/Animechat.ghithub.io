# Pre-registration #171 — Staggered Williams: does #112 work from other day boundaries? (2026-12-07, BEFORE running)
#170 batch: 0/19 pass. Idea: #112 (open ± 0.6 × previous range, first touch, exit at window end) uses 24 h windows
starting 17:00 NY. If the edge is "volatility breakout" and not a 17:00 artefact, windows starting at other hours should
work too, and several staggered copies (partly independent trades) would raise the portfolio Sharpe.
Cumulative trials before: 350,364.

## Rule (frozen, only the boundary changes)
Window = 24 h starting at NY hour H0 ∈ {21, 1, 5, 9, 13} (H0 = 17 is #112, the control, not a test). Windows with < 10
H1 bars or starting Saturday/Sunday (except the Sunday-evening open) are dropped exactly like #112's day filter (window
key = date of the NY time + (24 − H0) h, weekday ≤ 4). Previous range = previous valid window's high − low.
OCO stops at open ± 0.6 × range, first touch wins (both in one bar -> worse), exit at the close of the last bar of the window.
Costs: net2 (0.24 $ at price 4000 + 2 × 0.1 bp), as #112's research row; net1 also reported. No swap (swap-free account;
windows crossing 17:00 NY would pay swap on a swap account — reported as information).

## Gates
1. Each new boundary: DISC 2004-2016 net2 > 0, one-sided p, Holm over the 5 boundaries < 0.05.
2. CONF 2017-2023 net2 > 0 with one-sided p < 0.05.
3. Portfolio: equal-weight (each sleeve 1/k) of #112 + all boundaries passing 1-2, monthly returns; Sharpe difference vs
   #112 alone (JKM t ≥ 2 on CONF, > 0 on DISC).
Pass -> independent audit -> vault 2024-2026 for the passing boundaries. Trials added: 5.
