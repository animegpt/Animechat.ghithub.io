# Pre-registration #196 — ONE vault look for crypto 28-day cross-sectional momentum (#190 X1b), if the user approves
Written 2026-12-07, BEFORE any 2024+ computation of this signal. Cumulative trials before: 350,463.
## Status of the evidence (honest)
- X1b was pre-registered in #190 and FAILED gate 1 by a small margin (P1 p 0.018, Holm over 4 = 0.072 > 0.05).
  Gates 2-4 passed (P2 +68bp/week p 0.035; placebo p 0.004; cost×2 +89/+65bp). By the lab rules it is NOT a candidate;
  this vault look is the user's decision only.
- Supporting but POST-HOC (seen on DEV, cannot count): #194 A and C failed in the opposite direction, i.e. the crypto
  cross-section continues (residual momentum, high-MAX coins keep winning) at 1-28 days.
- Audit: independent re-implementation reproduces X1b gross exactly (P1 +94.21bp t2.18, P2 +70.11bp t1.90, gross).
  Signal uses closes known at Monday 01:00 UTC; entry at that close; exit 7 days later. Eligibility needs a price at
  t+7 (missing-data weeks only; no delistings among the 13 coins). Main risk: SURVIVORSHIP (coins chosen in 2024+).
## The test (frozen = #190 X1b exactly: 13 coins, L = 28 days, weekly Monday, top third long / bottom third short,
0.5 gross per side, costs BTC 2 / ETH 5 / alts 8 bp round trip + slippage, turnover-based)
Vault = 2024-01-01 .. 2026-10-31 (~147 weeks), run ONCE: `python flows190.py`-equivalent restricted to X1b with
END = 2026-11-01, reporting only weeks with t0 >= 2024-01-01.
PASS if: mean net > 0 with one-sided p < 0.05, AND costs × 2 mean > 0. Also reported: Sharpe, max drawdown, long and
short legs separately, correlation with Williams gold/BTC daily P&L (weekly sums).
PASS -> forward demo proposal (small size, user decides). FAIL -> crypto momentum closed. Trials added: 1.
