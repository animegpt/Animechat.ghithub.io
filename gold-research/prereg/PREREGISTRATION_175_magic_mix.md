# Pre-registration #175 — "Magic mix": combine weak, partly independent Williams-family edges; ONE vault look
Written 2026-12-07 BEFORE computing anything below. The user asked for an invented "magic mix". Principle: several
weak edges with low correlation make a stronger portfolio. Gold vault 2024-01..2026-10 has NEVER been opened by any
study -> it is the clean test. Components are frozen from earlier studies (no new tuning).
Cumulative trials before: 350,379.

## Sleeves (frozen)
- S1 Gold Williams #112 (17:00 NY window), sized by real yields (#173 RY3 as SIZE, keeps every trade): size 1.5 if
  side == −sign(20-business-day DFII10 change, lagged 2 business days), 0.5 if opposite, 1.0 if unknown.
- S2 Gold Williams with the window starting 01:00 NY (#171), size 1.
- Costs both: 0.24 $ at 4000 + 2 × 0.1 bp, no swap (swap-free account).
- (Information only, NOT the primary test, data already seen in #165/#166: S3 BTC Williams (6.40 $), S4 ETH Williams (5 bp).)
## Weights (fixed on DEV before the vault is opened)
Monthly net returns 2004-2023; weight ∝ 1 / sd(monthly) (inverse-vol), normalised to sum 1. Gold mix = S1 + S2.
## The test (vault 2024-01 .. 2026-10, opened once)
Baseline = plain #112 (size 1, same costs) = what runs live.
Gate A: gold-mix monthly mean > 0 with t ≥ 2.0 (one-sided p ≤ 0.025).
Gate B: Sharpe(gold mix) > Sharpe(baseline) (reported with JKM t; t ≥ 1 needed to call it an improvement).
Verdict: A and B -> "mix validated" (forward demo next, then live with the user's approval). A only -> "Williams family
works out of sample, mix not better than plain". Neither -> fail. Also reported: DEV numbers (biased, components were
picked on DEV) and the 4-sleeve mix with crypto (information). Trials added: 1.
