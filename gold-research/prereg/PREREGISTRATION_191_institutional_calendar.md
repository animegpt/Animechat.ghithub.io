# Pre-registration #191 — Institutional calendar: forced rebalancing & option-expiry hedging (US500, NASDAQ), DEV only
Written 2026-12-07 BEFORE computing anything below. Cumulative trials before: 350,455.
Data: Dukascopy H1 USA500IDXUSD, USATECHIDXUSD (used before by the lab, re-downloaded), 2012-01..2023-12; FRED DFII10
(used before in #173). Vault 2024-01..2026-10 of these indices: never used for these signals -> clean.
"Close of day d" = close of the 15:00-16:00 NY bar of day key d. Entry = open of the 16:00 NY bar of the entry day (the
close that defines the signal is known then). Exit = close of the 15:00 NY bar of the exit day. Days without those bars
are skipped. Costs: spread 0.6 (US500) / 2.0 (NASDAQ) index points, half at entry + half at exit, + 2 × 0.1 bp; swap-free.

## R1 Pension month-end rebalancing (Harvey, Mazzoleni & Melone 2025). Who is forced: balanced funds with fixed weights.
Each month: L = last trading day, e = 4th-to-last trading day. R_eq = close(e) / close(last trading day of previous
month) − 1. Bond proxy R_bd = −7 × (DFII10 change over the same dates, each value taken 1 business day earlier) / 100.
Side = −sign(R_eq − R_bd) (equities outperformed -> funds sell equities -> short). Hold from entry on e to exit on L.
## R2 Option-expiry hedging cycle (Stivers & Sun 2013). Who moves price: dealers re-hedging into monthly expiry.
Long from the last trading day before the Monday of the 3rd-Friday week to the expiry day (3rd Friday, or the last
trading day before it); then short from the expiry day to the last trading day of the following week. One monthly
return = sum of both legs (net).
## Tests (4): R1_US500, R1_NASDAQ, R2_US500, R2_NASDAQ. Unit = one net return per month.
P1 = 2012-01..2017-12, P2 = 2018-01..2023-12.
## Gates (as #170, never loosened)
1. P1 mean > 0, one-sided t-test, Holm over 4 < 0.05. 2. P2 mean > 0, one-sided p < 0.05.
3. Random direction (per leg) p < 0.05 over P1+P2 (2000 sims). 4. Costs × 2: mean > 0 in P1 and P2.
5. Independent audit before any vault request (user's explicit OK required).
Trials added: 4 (cumulative after: 350,459).
