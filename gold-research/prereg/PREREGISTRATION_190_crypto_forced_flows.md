# Pre-registration #190 — Crypto: slow diffusion & forced flows (3 ideas, 4 trials), DEV only
Written 2026-12-07 BEFORE computing anything below. Cumulative trials before: 350,451 (after #189).
Data: Binance spot 1h klines (already used by the lab, re-downloaded unchanged): BTC, ETH, SOL, XRP, LTC, BNB, DOGE,
ADA, LINK, DOT, AVAX, BCH, TRX. DEV < 2024-01-01. P1 = 2018-01-01..2020-12-31, P2 = 2021-01-01..2023-12-31.
Vault 2024-01..2026-10: these SIGNALS were never computed there (only plain Williams was) -> clean for these ideas;
opened only after an audit and the user's explicit OK.
Costs (round trip, Exness-like): BTC 2 bp, ETH 5 bp, alts 8 bp, + 2 × 0.1 bp slippage; also reported with costs × 2.
Short selling allowed (CFD, swap-free account). Survivorship caveat: the 13 coins are today's survivors.

## X1 Cross-sectional momentum (Liu, Tsyvinski & Wu 2022). Who loses: late followers; mechanism: attention/underreaction.
Every Monday 00:00 UTC: coins with ≥ 60 days of history; rank by past L-day return (close-to-close, data up to the
rebalance time). Long the top third, short the bottom third (equal weight, gross exposure 1 per side = 0.5 each side
normalised), hold 7 days. Cost per rebalance = Σ|Δweight| × half the coin's round-trip cost.
X1a: L = 7. X1b: L = 28. Unit of test: weekly portfolio return. Placebo: random ranks (2000 sims).
## X2 Liquidation-cascade reversal. Who is forced: leveraged positions liquidated -> transient price pressure.
Hour h (closed) with |r_h| > 4 × sd(hourly r over the previous 720 h) AND volume_h > 3 × median(volume previous 720 h).
Trade AGAINST the move: enter at the open of h+1, exit at the open of h+25 (24 h). One position per coin at a time.
All 13 coins pooled. Unit of test: daily average net across coins with a trade that day (clusters same-time events).
Placebo: random direction (2000 sims).
## X3 BTC leads the alts (slow diffusion of price discovery).
Each 17:00-NY day d (weekday keys, as #165): when BTC first touches its Williams level (open ± 0.6 × previous range) in
hour j with side s, every other coin (12) that has NOT touched its own Williams level on side s up to and including
hour j enters side s at the open of hour j+1 and exits at that day's close (last bar of day d). Pooled; unit of test =
daily average net across coins traded that day. Placebo: random direction (2000 sims).

## Gates (as #170, never loosened)
1. P1 mean > 0, one-sided t-test p, Holm over the 4 trials < 0.05.
2. P2 mean > 0 with one-sided p < 0.05.
3. Placebo p < 0.05 (P1+P2).
4. Costs × 2: mean > 0 in P1 and P2.
5. Independent audit (look-ahead, fill realism, same-bar information) before any vault request.
Also reported: per-coin sign breadth (X2, X3), long/short split.
Trials added: 4 (cumulative after: 350,455).
