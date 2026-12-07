# Pre-registration #178 — perpetual funding rates as NEW information for BTC/ETH (2026-12-07, BEFORE downloading)
Funding (Binance USDT-M perps, every 8h) measures how crowded leveraged longs/shorts are. Hypothesis (crowding /
liquidation literature, e.g. He, Manela, Ross & von Wachter 2022 on perpetual futures): extreme funding predicts
reversals. Data: data.binance.vision futures/um monthly fundingRate, BTCUSDT and ETHUSDT. Prices: Binance spot 1h
(already on disk). Cumulative trials before: 350,394.

## Daily trade at 00:00 UTC (funding settled at 00:00 is known), held 24 h (00:00 -> 00:00 UTC, spot 1h close prices)
f = mean of the 3 funding rates settled in the last 24 h (incl. 00:00). z = (f − mean of f over the previous 90 days)
/ sd over the previous 90 days.
- F1 extremes: z > 2 -> short, z < −2 -> long, else flat. Cost per trade (round trip): BTC 2 bp, ETH 5 bp, + 2 × 0.1 bp.
- F2 everyday contrarian: position = −sign(z) every day, cost only when the sign changes.
Tests: F1 and F2 on BTC and ETH = 4.
## Periods: H1 2020-01..2021-12, H2 2022-01..2023-12; VAULT 2024-01..2026-10 (never used for funding) -> user's OK.
Gates (as #170): Holm over 4 on H1 < 0.05; H2 > 0 with p < 0.05; random-direction / circular-shift placebo p < 0.05;
cost × 2 > 0 in both halves; n ≥ 30. Trials added: 4.
