# Pre-registration #186 — Compression before explosion: Williams after a coiled day
Written 2026-12-07 BEFORE running. Idea: energy builds in quiet days; a breakout from a coiled market should travel
further. Not previously tested in the lab as a Williams filter. Cumulative trials before: 350,422.

## Rule
Frozen #112 Williams trades (features149.williams) on 6 markets: XAU, US500, NASDAQ, WTI, BTC, ETH (ideas170.market, its costs).
Day t is COILED if day t−1 is NR7 (its range is the smallest of days t−7..t−1) OR an inside day
(H[t−1] ≤ H[t−2] and L[t−1] ≥ L[t−2]). Known at day open. Compare trades on COILED days vs the rest.
Tests: 6 (one per market).

## Gates (DEV < 2024; periods from ideas170.periods: gold DISC/CONF, others 2012(or start)-2018 / 2019-2023)
1. Holm over 6, P1 one-sided Welch COILED > REST, < 0.05.
2. P2 COILED > REST with p < 0.05.
3. COILED net > 0 in both periods and at cost × 2 > 0.
Pass → audit → ask user before the vault. Trials added: 6.
