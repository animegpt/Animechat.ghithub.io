# Pre-registration #173 — US real yields as NEW information for gold (2026-12-07, BEFORE running)
#170-#172: price-only ideas fail. New data: FRED DFII10 (10y TIPS real yield, daily from 2003). Economic link: gold is a
zero-coupon real asset, its price moves inversely with real yields (Erb & Harvey 2013; Barsky & Summers 1988).
No look-ahead: an observation dated D (published by FRED/H.15 the next business day) is used only for trading day keys
that start at/after 17:00 NY on D+1 business day, i.e. for day key K we use the last DFII10 dated ≤ (K − 2 calendar
business days). Cumulative trials before: 350,373.

## Tests (3), gold only, DISC 2004-2016 / CONF 2017-2023 (vault closed)
- RY1 Fair-value reversion: rolling 250-day OLS of log gold daily close on DFII10 (same lagged alignment); residual z
  (residual / rolling sd of residuals). z > 1.5 -> short gold, z < −1.5 -> long; exit when |z| < 0.5 or after 20 day
  keys. Daily close-to-close P&L; cost 0.24 $ at 4000 + slip per entry and per exit.
- RY2 Real-yield momentum: position for day key K = −sign(DFII10 change over the last 20 business days, lagged); held
  close-to-close; cost on sign changes.
- RY3 Williams filter: #112 trades kept only when side == −sign(20-day DFII10 change) (gold bought when real yields fall).
  Gate on the kept trades AND kept − dropped mean > 0 in both periods.
## Gates (as #170): Holm over 3 on DISC < 0.05; CONF > 0 with p < 0.05; random-direction / placebo p < 0.05 (RY2:
circular-shift placebo of the position series); cost × 2 > 0 both periods. Pass -> audit -> vault. Trials added: 3.
