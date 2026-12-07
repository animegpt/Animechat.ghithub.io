# Pre-registration #185 — "Trapped aggressors": the breakout is strongest when the crowd was pushing the other way
Written 2026-12-07 BEFORE running. ORIGIN (honest): post-hoc observation from #184 on BTC/ETH DEV. The pre-flow
filter went the WRONG way: breakouts where taker flow since the day start OPPOSED the breakout were better
(D window, dropped vs kept: BTC P2 +67 vs +15bp, ETH P2 +68 vs +9bp, ETH P1 +65 vs +44bp). Mechanism guess:
aggressors who sold into the range get trapped when the level breaks and must cover, fuelling the move (squeeze).
Because it was seen on BTC/ETH, BTC/ETH CANNOT confirm it. The confirmation is on 11 OTHER coins never used for flow:
BNB DOGE ADA LINK DOT AVAX BCH TRX LTC SOL XRP, DEV period < 2024 only (2024+ stays a vault for this idea).
Cumulative trials before: 350,420.

## Rule
Frozen #112 Williams trades per coin (features149.williams), cost 8 bp + 2 × 0.1 bp (as #177).
F = sum(takerbuy − takersell)/sum(vol) over closed hours before the entry hour j0.
TRAPPED: F · side < 0 (crowd pushed against the coming breakout). ALIGNED: F · side ≥ 0. Empty window → ALIGNED.
Windows: D (day start → j0−1) is PRIMARY; K3 (j0−3 → j0−1) secondary. Tests: 2.

## Gates (all on the 11-coin pooled DEV sample)
1. Welch one-sided TRAPPED > ALIGNED, Holm over 2, < 0.05.
2. ≥ 9 of 11 coins with TRAPPED − ALIGNED > 0 (binomial p 0.033).
3. TRAPPED net mean > 0 and at cost × 2 > 0 (pooled); and TRAPPED > ALIGNED in both halves (< 2021 and 2021-2023).
If it passes: independent audit, then ask the user before ANY vault look (BTC/ETH/coins 2024-2026).
Trials added: 2.
