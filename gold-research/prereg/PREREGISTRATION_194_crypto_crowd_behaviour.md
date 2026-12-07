# Pre-registration #194 — Crypto crowd behaviour: three cross-sectional ideas never tested in the lab, DEV only
Written 2026-12-07 BEFORE computing anything below. Cumulative trials before: 350,458.
User asked for a completely new strategy idea. Lab ideas so far were time-series rules on one market; these are
CROSS-SECTIONAL (which coin, not when): relative bets across 13 coins, market direction hedged out.
Data: Binance spot 1h klines (already used): BTC ETH SOL XRP LTC BNB DOGE ADA LINK DOT AVAX BCH TRX. Daily close =
close of the 23:00 UTC bar (known at 00:00 UTC). Volume = quote volume (USDT). Coin eligible after 90 days of history.
Costs per rebalance: Σ|Δweight| × half the coin's round trip (BTC 2 bp, ETH 5 bp, alts 8 bp, + 0.1 bp slip per side).
Portfolio: long the "good" third, short the "bad" third, 0.5 gross each side, equal weights. Swap-free CFDs.
P1 = 2018-01..2020-12, P2 = 2021-01..2023-12. Vault 2024-01..2026-10 never used for these signals.

## A Residual reversal (daily). Who loses: alt pump chasers / panic sellers in thin coins.
Residual e_i(t) = r_i(t) − β_i r_BTC(t), β_i = OLS beta over the 60 days ending t. Universe 12 alts (BTC excluded).
At 00:00 UTC after day t: long the third with the LOWEST residual, short the HIGHEST; hold 1 day.
## B Attention / high-volume premium (weekly, Gervais-Kaniel-Mingelgrin 2001). Who pays: late attention buyers? No —
the mechanism is that volume shocks raise visibility; with short-selling hard on spot crypto, new attention lifts prices
for weeks. Ratio = quote volume of the last 7 days / (7 × mean daily quote volume of the 90 days before). Monday
00:00 UTC: long the HIGHEST ratio third, short the LOWEST; hold 7 days. Universe 13.
## C Lottery / MAX effect (weekly, Bali-Cakici-Whitelaw 2011). Who loses: lottery-seeking retail who overpay for coins
that just had a huge up-day. MAX = largest daily return in the last 28 days. Monday: long the LOWEST MAX third, short
the HIGHEST; hold 7 days. Universe 13. (Survivorship bias works AGAINST this test: dead coins would have helped shorts.)

## Gates (as #170, never loosened). Unit = one portfolio return per rebalance period (net).
1. P1 mean > 0, one-sided t, Holm over 3 < 0.05. 2. P2 mean > 0 with p < 0.05. 3. Random ranks placebo p < 0.05
(P1+P2, 2000 sims, gross). 4. Costs × 2: mean > 0 in P1 and P2. 5. Independent audit (signals use data ≤ rebalance
time; returns start at the next close) -> then ask the user to open the 2024-26 vault ONCE.
Trials added: 3 (cumulative after: 350,461).
