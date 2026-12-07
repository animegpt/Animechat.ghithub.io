# Pre-registration #183 — "Pressure & Absorption": who wins the fight between aggressive and passive traders
Written 2026-12-07 BEFORE running. The user's idea: "when they press, when one side beats the other, an analyser of
pressure and absorption". Data never used by the lab: Binance 1h klines carry the TAKER BUY volume (aggressive buyers);
taker sell = volume − taker buy. BTC and ETH (traded live on Exness). Cumulative trials before: 350,408.

## Definitions (per closed hour t; all inputs known at the close of t)
- Imbalance I_t = (2·takerbuy − vol) / vol ∈ [−1, 1]. Pressure P_t = I_t · vol_t / mean(vol over the previous 720 h).
- zP = P_t / sd(P over the previous 720 h). Price response zR = r_t / sd(r over the previous 720 h), r = log close/open.
- ABSORPTION (passive side wins): |zP| > 2 AND zR · sign(I_t) < 0.25 (heavy aggression, price did not follow).
  Trade AGAINST the aggressors (with the absorber).
- EFFICIENT PRESSURE (aggressors win): |zP| > 2 AND zR · sign(I_t) > 1.5. Trade WITH the aggressors.
- Entry at the open of hour t+1, exit at the open of t+1+h. One position at a time per test.
## Tests (8)
A4/A24 absorption h = 4 and 24 h (BTC, ETH) = 4. C4 efficient pressure h = 4 (BTC, ETH) = 2.
W Williams breakout confirmation (BTC, ETH) = 2: frozen #165/#166 Williams trades; "real breakout" if the entry
hour's I · side > 0 (flow pushed through the level), "absorbed breakout" otherwise; keep real only. Gate: kept net > 0
AND kept − dropped > 0 in both periods. NOTE: the entry hour's flow is only known at its close -> for W the decision
is applied as an EXIT rule: absorbed breakouts are closed at the close of the entry hour (no look-ahead).
## Costs, periods, gates
BTC 2 bp, ETH 5 bp round trip + 2 × 0.1 bp. P1 2018-2020, P2 2021-2023, vault 2024-01..2026-10 (taker-flow info
never used). Gates as #170: Holm over 8 on P1 < 0.05; P2 > 0 with p < 0.05; random-direction p < 0.05 (W: kept −
dropped > 0 both periods instead); cost × 2 > 0. Trials added: 8.
