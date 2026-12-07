# Pre-registration #188 — Six new strategy ideas, one batch (existing data only, no downloads)
Written 2026-12-07 BEFORE running. DEV < 2024 only. Cumulative trials before: 350,429. Trials added: 20.
All trades: entry at the OPEN of bar ei, exit at the CLOSE of bar xe (hourly Dukascopy/Binance bars, NY hours, 17:00-NY days
from lab.Mkt). Costs: ideas170.cost per market. Periods: ideas170.periods (XAU: DISC/CONF; others 2012-2018 / 2019-2023).

A. FAILED BREAKOUT TRAP (6 tests: XAU US500 NASDAQ WTI BTC ETH). Frozen #112 Williams touch in bar j0 at level ep, side s.
   If the close of bar j0+1 is back inside the level (s·(c[j0+1] − ep) < 0), trade −s from the open of j0+2 to the day's last bar.
B. NY FIRST-HOUR LEAD (1 test, XAU). US500 NY-09 bar return, z vs the previous 60 days' NY-09 returns. If |z| > 1.5,
   trade gold in the SAME direction from the open of NY-10 to the close of NY-14 the same day.
C. ASIA RANGE BREAK AT LONDON (2 tests: XAU, EURUSD). Asia range = high/low of NY hours 19..02 of the day. The first of NY bars
   03, 04, 05 that CLOSES outside the range → trade that way from the next bar's open to the close of NY-10.
D. PRE-NFP DRIFT (2 tests: XAU, US500, long only). NFP proxy = first Friday of each month (approximation). Long from the open of
   NY-15 on the Thursday before to the close of NY-07 on that Friday (before the 08:30 release).
E. DAY AFTER A SHOCK (6 tests: XAU US500 NASDAQ WTI BTC ETH). Daily close-to-close return beyond 2 sd (previous 60 days) →
   next day, trade in the shock's direction from the day's first bar open to the last bar close.
F. TURN OF THE MONTH (3 tests: US500, NASDAQ, XAU, long only). Long from the open of the month's last trading day to the
   close of the 3rd trading day of the next month.
## Gates (as #170)
1. Holm over 20 on P1 one-sided t of net, < 0.05.
2. P2 net > 0 with p < 0.05.
3. Random-time placebo p < 0.05 in P1: same side, same hold length, random entries at the same NY entry hour (2000 sims).
4. Cost × 2 net > 0 in both periods. Need ≥ 30 trades in P1.
Pass → independent audit → ask the user before any vault look.
