# Pre-registration #189 — Williams multi-market portfolio (gold + BTC + ETH), clean DEV test
Written 2026-12-07 BEFORE computing anything below. Cumulative trials before: 350,449.

## Why
Williams #112 on gold is the only edge that passed a clean vault (2024-26 Sharpe 1.83). BTC (#165) and ETH (#166) run the
same frozen rule with positive net. #175 showed, as INFORMATION on already-seen data, a 4-sleeve mix Sharpe 2.02 vs 1.83
(JKM t 0.32). Question: does adding crypto Williams sleeves improve the gold Williams Sharpe, tested on DEV (< 2024) with
a weighting rule fixed in advance and computed walk-forward (no fitted weights)?

## Honest limits stated before the run
- BTC 2017-2026 and ETH 2017-2026 Williams results were already seen (#165, #166, #175). The DEV test is therefore NOT
  independent for the crypto sleeves' own edge; it tests the PORTFOLIO construction (weights, correlation, gain).
- There is NO clean vault left for gold/BTC/ETH (gold vault spent in #175; crypto 2024-26 seen in #165/#166/#175).
  A pass here can only lead to a forward test (demo / small live), never to a "vault confirmation".

## Sleeves (frozen, no new parameters)
- G: gold Williams #112 (features149.williams, 17:00 NY day, ±0.6 × previous range, first touch, exit at day close).
  Cost 0.24 $ / 4000 + 2 × 0.1 bp (fixed fraction, as #171/#175), swap-free.
- B: BTC Williams (Binance BTCUSDT 1h, same rule, weekend keys dropped as #165). Cost 6.40 $ spread (0.5·sp/entry +
  0.5·sp/exit) + 2 × 0.1 bp.
- E: ETH Williams (Binance ETHUSDT 1h, same rule). Cost 5 bp + 2 × 0.1 bp.
Daily series: net return of the trade whose day key is d (17:00 NY trading day, weekdays), 0 if no trade.

## Portfolio rule (fixed now)
Inverse-volatility: weight_k(d) ∝ 1 / sd_k, sd_k = standard deviation of sleeve k's daily net over the previous 250
trading days ending at d−1 (needs ≥ 120 days, else the portfolio is not formed that day). Weights sum to 1.
Portfolio daily return = Σ weight_k(d) · r_k(d). Baseline = G alone. Sharpe = mean/sd × √252 on daily series.

## Tests (2 trials)
- T1: G + B + E. - T2: G + B (≈ what runs live, without sizing).
Periods: P1 = 2018-01-01 .. 2020-12-31, P2 = 2021-01-01 .. 2023-12-31 (crypto data starts 2017-08).

## Gates (as #170, adapted to a Sharpe-improvement test; never loosened)
1. P1: JKM-Memmel t for Sharpe(portfolio) − Sharpe(G) on daily series, one-sided p, Holm over 2 < 0.05.
2. P2: Sharpe difference > 0 and one-sided JKM p < 0.05.
3. Placebo: crypto sleeves with random trade direction (sign flipped at random per trade, costs kept), 2000 sims over
   P1+P2: p = share of placebo Sharpe gains ≥ the real gain, < 0.05.
4. Cost × 2 (all sleeves): Sharpe gain > 0 in P1 and in P2.
5. Look-ahead audit: weights only use data to d−1; trades of day d are fully decided inside day d.
Also reported (descriptive): sleeve Sharpes, correlations, max drawdown, monthly Sharpe, average weights.

## Verdict
All gates -> "portfolio gain confirmed on DEV" -> next step: forward demo of the ETH sleeve and agreed live weights (user
decision); 2024-26 numbers can be shown only as information on seen data, with the user's OK.
Otherwise -> "no proven portfolio gain"; keep live as is. Trials added: 2 (cumulative after: 350,451).
