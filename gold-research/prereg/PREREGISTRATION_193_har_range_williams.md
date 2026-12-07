# Pre-registration #193 — Invented: Williams levels from a forecast range (HAR-style averages), DEV only
Written 2026-12-07 BEFORE computing anything below. Cumulative trials before: 350,455.
#191 and #192 were CANCELLED by the user before any run (0 trials counted, no results computed).

## The math (invented for this lab, no fitted parameters)
Williams puts its levels at open ± 0.6 × R(d−1), yesterday's range. One day's range is a very noisy estimate of
today's volatility (sd of a single range ≈ 25-30 % of its mean). If the level is too close (yesterday was a quiet
day) noise triggers false breakouts; too far (yesterday was a shock) real moves are missed.
Better estimate = average of three horizons (the HAR idea, Corsi 2009, but with EQUAL weights, nothing estimated):
  F(d) = ( R(d−1) + mean R(d−5..d−1) + mean R(d−22..d−1) ) / 3
New levels: open(d) ± 0.6 × F(d). Everything else frozen (#112: first touch, exit at the day close, same costs).
Who loses: breakout traders using raw yesterday ranges (false triggers after quiet days).
## Tests (3): H_XAU, H_BTC, H_ETH. Gold P1 2004-2016, P2 2017-2023; BTC/ETH P1 2018-2020, P2 2021-2023.
Metric = daily net P&L of the new rule minus daily net P&L of plain #112 (paired, same days, 0 if no trade).
## Gates (as #170, never loosened)
1. P1 mean difference > 0, one-sided t, Holm over 3 < 0.05. 2. P2 difference > 0 with p < 0.05.
3. New rule itself: net > 0 with random-direction p < 0.05 (P1+P2). 4. Costs × 2: difference > 0 in P1 and P2.
5. Independent audit (F uses only days ≤ d−1). Gold vault spent -> a gold pass leads to a forward demo only.
## Descriptive only (NOT a test, no trading decision): Williams net by weekday and by month-of-year (the user asked
to "look at the days"). Reported with t-stats and a warning that 5-12 subgroups are data-mining by construction.
Trials added: 3 (cumulative after: 350,458).
